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
- Description détaillée du business : {description}

ANALYSE DE MARCHÉ :
- Opportunités : {opportunites}
- Défis : {defis}
- Tendances secteur : {tendances_secteur}
- Profil cible : {profil_cible}
- Plateformes recommandées : {plateformes_recommandees}
- Contexte local : {contexte_local}
- Recommandations : {recommandations_strategiques}

Génère une stratégie 100% personnalisée pour CE business spécifique.
Utilise le nom du business dans tes recommandations.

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
def rewrite_query_strategist(brief: dict) -> list[str]:
    """Génère plusieurs requêtes pour enrichir le contexte"""
    secteur = brief.get('secteur', '')
    ville = brief.get('ville', '')
    cible = brief.get('cible', '')
    budget = brief.get('budget', '')
    
    return [
        f"stratégie marketing {secteur} {ville} {cible}",
        f"campagne {secteur} budget {budget} DZD algérie",
        f"marketing digital {secteur} algérie succès",
    ]

def run_strategist(brief: dict, research: dict = {}) -> dict:
    analyse_marche = research.get("analyse_marche", {})
    analyse_audience = research.get("analyse_audience", {})
    contexte_local = research.get("contexte_local", {})

    # Multi-Query RAG — plusieurs requêtes pour enrichir
    queries = rewrite_query_strategist(brief)
    all_campagnes = []
    seen = set()

    for query in queries:
        resultats = search(query, limit=2, categorie="campagne_reelle")
        for r in resultats:
            if r["texte"] not in seen:
                seen.add(r["texte"])
                all_campagnes.append(r["texte"][:300])

    campagnes_similaires = "\n---\n".join(all_campagnes[:4])

    context = {
        **brief,
        "description": brief.get("description", ""),
        "opportunites": str(analyse_marche.get("opportunites", "Non disponible")),
        "defis": str(analyse_marche.get("defis", "Non disponible")),
        "tendances_secteur": analyse_marche.get("tendances_secteur", "Non disponible"),
        "profil_cible": analyse_audience.get("profil_cible", "Non disponible"),
        "plateformes_recommandees": str(analyse_audience.get("plateformes_recommandees", [])),
        "contexte_local": str(contexte_local.get("specificites", "Non disponible")),
        "recommandations_strategiques": str(research.get("recommandations_strategiques", [])),
    }

    llm = get_llm(temperature=0.3)
    prompt = ChatPromptTemplate.from_template(STRATEGIST_PROMPT)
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