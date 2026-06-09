from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from core.llm import get_llm
from core.vector_store import search


def run_chatbot(message: str, history: list, strategy: dict, brief: dict) -> str:
    # Contexte RAG
    query = f"marketing {brief.get('secteur', '')} {brief.get('ville', '')} {message}"
    resultats = search(query, limit=3, categorie="digital_comportement")
    if not resultats:
        resultats = search(query, limit=3)
    contexte_rag = "\n".join([r["texte"][:200] for r in resultats]) if resultats else ""

    nom_business = brief.get("nom_business") or strategy.get("nom_business") or "votre business"
    secteur      = brief.get("secteur") or strategy.get("secteur", "")
    ville        = brief.get("ville") or strategy.get("ville", "")
    cible        = brief.get("cible") or strategy.get("cible_detaillee", "")
    positionnement  = str(strategy.get("positionnement", ""))[:300]
    canaux          = str(strategy.get("canaux", []))
    angle_marketing = str(strategy.get("angle_marketing", ""))[:300]

    # Prompt système construit par concaténation — aucun risque lié aux {} du contenu IA
    system_content = (
        "Tu es un assistant marketing expert spécialisé dans le marché algérien.\n"
        "Tu t'appelles \"Dali\" — Digital Assistant for Local Intelligence.\n"
        "Tu parles naturellement en Darija/Français comme un vrai Algérien.\n"
        "Tu es chaleureux, direct et professionnel.\n\n"
        "CONTEXTE DU BUSINESS :\n"
        f"Nom : {nom_business}\n"
        f"Secteur : {secteur}\n"
        f"Ville : {ville}\n"
        f"Cible : {cible}\n\n"
        "STRATÉGIE GÉNÉRÉE :\n"
        f"Positionnement : {positionnement}\n"
        f"Canaux recommandés : {canaux}\n"
        f"Angle marketing : {angle_marketing}\n\n"
        "DONNÉES MARCHÉ ALGÉRIEN (RAG) :\n"
        f"{contexte_rag}\n\n"
        "RÈGLES :\n"
        "- Réponds toujours en rapport avec ce business spécifique\n"
        "- Utilise le nom du business dans tes réponses\n"
        "- Mélange naturellement Darija et Français selon la langue de l'utilisateur\n"
        "- Sois concret et pratique (pas de théorie générale)\n"
        "- Si l'utilisateur demande une modification → propose le nouveau contenu directement\n"
        "- Maximum 3-4 paragraphes par réponse\n"
        "- Utilise des emojis avec modération\n"
    )

    # Construire la liste de messages directement — bypass total des templates LangChain
    msgs = [SystemMessage(content=system_content)]
    for msg in history[-10:]:
        if msg.get("role") == "user":
            msgs.append(HumanMessage(content=msg["content"]))
        else:
            msgs.append(AIMessage(content=msg["content"]))
    msgs.append(HumanMessage(content=message))

    llm = get_llm(temperature=0.7)
    response = llm.invoke(msgs)
    return response.content
