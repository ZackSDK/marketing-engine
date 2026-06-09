from langchain_core.prompts import ChatPromptTemplate
from core.llm import get_llm
from core.vector_store import search
from core.utils import parse_json_response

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

DONNÉES ENGAGEMENT RÉSEAUX SOCIAUX (marché algérien) :
{social_context}

DONNÉES PERFORMANCE PUBLICITAIRE (marché algérien) :
{ads_context}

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

    queries = rewrite_query_strategist(brief)
    all_campagnes = []
    seen = set()

    for query in queries:
        resultats = search(query, limit=2, categorie="campagne_reelle")
        for r in resultats:
            if r["texte"] not in seen:
                seen.add(r["texte"])
                all_campagnes.append(r["texte"][:300])

    query_social = f"engagement {brief.get('secteur', '')} {brief.get('cible', '')} algérie"
    resultats_social = search(query_social, limit=2, categorie="social_engagement")
    social_context = "\n".join([r["texte"][:300] for r in resultats_social])

    query_ads = f"performance publicitaire {brief.get('secteur', '')} algérie"
    resultats_ads = search(query_ads, limit=2, categorie="ads_performance")
    ads_context = "\n".join([r["texte"][:300] for r in resultats_ads])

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
        "social_context": social_context if social_context else "Données engagement non disponibles",
        "ads_context": ads_context if ads_context else "Données performance non disponibles",
    }

    llm = get_llm(temperature=0.3)
    prompt = ChatPromptTemplate.from_template(STRATEGIST_PROMPT)
    chain = prompt | llm
    response = chain.invoke(context)
    return parse_json_response(response.content, llm)
