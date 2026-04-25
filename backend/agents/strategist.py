from langchain_mistralai import ChatMistralAI
from langchain_core.prompts import ChatPromptTemplate
from core.llm import get_llm
from core.vector_store import search

STRATEGIST_PROMPT = """
Tu es un expert en marketing digital algérien.
Tu connais parfaitement le marché local, les habitudes de consommation,
le calendrier culturel (Ramadan, Aïd, rentrée...) et la psychologie du consommateur algérien.

Sur la base du brief suivant, génère une stratégie marketing complète et personnalisée.

BRIEF CLIENT :
- Nom du business : {nom_business}
- Secteur : {secteur}
- Type de business : {type_business}
- Produits/Services : {produits}
- Prix moyen : {prix_moyen}
- Ville : {ville}
- Cible : {cible}
- Budget marketing : {budget} DZD
- Objectif : {objectif}
- Situation actuelle : {situation}
- Réseaux sociaux existants : {reseaux_existants}

DONNÉES RÉELLES SUR LE MARCHÉ ALGÉRIEN :
{contexte_macro}

CAMPAGNES SIMILAIRES DÉJÀ RÉALISÉES :
{campagnes_similaires}

Génère une stratégie 100% personnalisée pour CE business spécifique.
Utilise le nom du business dans tes recommandations.
Adapte les conseils au type de business (physique/en ligne/service).
Tiens compte de la situation actuelle (nouveau lancement vs existant).

Réponds en JSON structuré avec exactement ce format :
{{
    "positionnement": "...",
    "cible_detaillee": "...",
    "angle_marketing": "...",
    "canaux": ["...", "..."],
    "timing": "...",
    "ton": "...",
    "idees_contenu": ["...", "...", "..."],
    "budget_repartition": {{
        "facebook_ads": "...",
        "contenu": "...",
        "autre": "..."
    }}
}}
"""

def run_strategist(brief: dict) -> dict:
    # 1. Cherche les données macro économiques
    query_macro = f"marketing algérie {brief.get('secteur', '')} {brief.get('ville', '')}"
    resultats_macro = search(query_macro, limit=2, categorie="macro_economie")
    contexte_macro = "\n".join([r["texte"][:300] for r in resultats_macro])

    # 2. Cherche les campagnes similaires
    query_campagnes = f"{brief.get('secteur', '')} {brief.get('ville', '')} {brief.get('cible', '')} {brief.get('budget', '')} DZD"
    resultats_campagnes = search(query_campagnes, limit=3, categorie="campagne_reelle")
    campagnes_similaires = "\n---\n".join([r["texte"][:500] for r in resultats_campagnes])

    # 3. Prépare le contexte complet
    context = {
        **brief,
        "contexte_macro": contexte_macro if contexte_macro else "Données non disponibles",
        "campagnes_similaires": campagnes_similaires if campagnes_similaires else "Aucune campagne similaire trouvée",
    }

    llm = get_llm(temperature=0.3)
    prompt = ChatPromptTemplate.from_template(STRATEGIST_PROMPT)
    chain = prompt | llm

    response = chain.invoke(context)

    import json, re
    content = response.content
    # Enlève les balises ```json ... ```
    content = re.sub(r'```json\s*', '', content)
    content = re.sub(r'```\s*', '', content)
    content = content.strip()
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        try:
            decoder = json.JSONDecoder()
            idx = content.index('{')
            obj, _ = decoder.raw_decode(content, idx)
            return obj
        except Exception:
            return {"erreur": "Format de réponse inattendu", "raw": content}