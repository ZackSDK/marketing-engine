from langchain_core.prompts import ChatPromptTemplate
from core.llm import get_llm
from core.vector_store import search

RESEARCHER_PROMPT = """
Tu es un analyste de marché expert spécialisé dans le marché algérien.
Tu analyses les données économiques, digitales et sectorielles pour fournir
un contexte précis avant l'élaboration d'une stratégie marketing.

BRIEF CLIENT :
- Nom du business : {nom_business}
- Secteur : {secteur}
- Type de business : {type_business}
- Produits/Services : {produits}
- Prix moyen : {prix_moyen}
- Ville : {ville}
- Cible : {cible}
- Budget : {budget} DZD
- Situation : {situation}
- Description détaillée : {description}

DONNÉES MACRO-ÉCONOMIQUES ALGÉRIE :
{contexte_macro}

COMPORTEMENT DIGITAL DES ALGÉRIENS :
{contexte_digital}

CAMPAGNES SIMILAIRES DANS CE SECTEUR :
{campagnes_similaires}

Sur la base de ces données réelles, produis une analyse de marché structurée.

Réponds en JSON avec exactement ce format :
{{
    "analyse_marche": {{
        "opportunites": ["...", "...", "..."],
        "defis": ["...", "...", "..."],
        "tendances_secteur": "...",
        "positionnement_recommande": "..."
    }},
    "analyse_audience": {{
        "profil_cible": "...",
        "comportement_digital": "...",
        "plateformes_recommandees": ["...", "..."],
        "heures_activite": "..."
    }},
    "contexte_local": {{
        "ville": "{ville}",
        "specificites": "...",
        "evenements_importants": ["...", "..."],
        "concurrence": "..."
    }},
    "recommandations_strategiques": ["...", "...", "..."]
}}
"""

def rewrite_query(brief: dict, aspect: str) -> str:
    secteur = brief.get('secteur', '')
    ville = brief.get('ville', '')
    cible = brief.get('cible', '')
    description = brief.get('description', '')
    
    if aspect == "macro":
        return f"économie marché algérie pouvoir achat consommateur {secteur} {ville} inflation chômage"
    elif aspect == "digital":
        return f"comportement digital réseaux sociaux algérie {cible} {secteur} plateformes heures activité"
    elif aspect == "campagnes":
        return f"campagne marketing {secteur} {ville} {cible} stratégie succès budget"
    return f"{secteur} {ville} {cible}"

def run_researcher(brief: dict) -> dict:
    # 1. Query Rewriting — requêtes optimisées
    query_macro = rewrite_query(brief, "macro")
    query_digital = rewrite_query(brief, "digital")
    query_campagnes = rewrite_query(brief, "campagnes")

    # 2. Recherche avec reranking
    resultats_macro = search(query_macro, limit=2, categorie="macro_economie")
    contexte_macro = resultats_macro[0]["texte"][:400] if resultats_macro else "Données non disponibles"

    resultats_digital = search(query_digital, limit=2, categorie="digital_comportement")
    contexte_digital = resultats_digital[0]["texte"][:400] if resultats_digital else "Données non disponibles"

    resultats_campagnes = search(query_campagnes, limit=3, categorie="campagne_reelle")
    campagnes_similaires = "\n---\n".join([r["texte"][:300] for r in resultats_campagnes])

    context = {
        **brief,
        "description": brief.get("description", ""),
        "contexte_macro": contexte_macro,
        "contexte_digital": contexte_digital,
        "campagnes_similaires": campagnes_similaires if campagnes_similaires else "Aucune campagne similaire trouvée",
    }

    llm = get_llm(temperature=0.2)
    prompt = ChatPromptTemplate.from_template(RESEARCHER_PROMPT)
    chain = prompt | llm
    response = chain.invoke(context)

    import json, re
    content = response.content
    content = re.sub(r'```json\s*', '', content)
    content = re.sub(r'```\s*', '', content)
    content = content.strip()
    
    # Tentative 1 — parsing direct
    try:
        start = content.index('{')
        count = 0
        end = start
        for i, char in enumerate(content[start:], start):
            if char == '{': count += 1
            elif char == '}': count -= 1
            if count == 0:
                end = i
                break
        return json.loads(content[start:end+1])
    except Exception:
        pass
    
    # Tentative 2 — Self-correction (retry avec instruction)
    try:
        correction_prompt = f"Le texte suivant contient du JSON mal formaté. Extrais uniquement le JSON valide et retourne-le sans rien d'autre :\n{content}"
        llm2 = get_llm(temperature=0.1)
        response2 = llm2.invoke(correction_prompt)
        content2 = response2.content.strip()
        content2 = re.sub(r'```json\s*', '', content2)
        content2 = re.sub(r'```\s*', '', content2).strip()
        return json.loads(content2)
    except Exception:
        return {"erreur": "Format de réponse inattendu", "raw": content}