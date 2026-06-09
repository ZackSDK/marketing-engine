from langchain_core.prompts import ChatPromptTemplate
from core.llm import get_llm
from core.vector_store import search
from core.utils import parse_json_response

CHANNEL_SELECTOR_PROMPT = """
Tu es un expert en marketing digital algérien.
Tu connais parfaitement les plateformes utilisées en Algérie
et leur efficacité selon les cibles et budgets.

Sur la base de cette stratégie marketing, sélectionne les meilleurs canaux.

STRATÉGIE :
- Positionnement : {positionnement}
- Cible détaillée : {cible_detaillee}
- Angle marketing : {angle_marketing}
- Budget disponible : {budget_repartition}

DONNÉES RÉELLES SUR LES PLATEFORMES EN ALGÉRIE :
{digital_context}

PERFORMANCE PUBLICITAIRE PAR PLATEFORME :
{ads_context}

ENGAGEMENT RÉEL PAR SECTEUR :
{social_context}

Utilise ces données pour justifier tes choix de plateformes.

Réponds en JSON structuré avec exactement ce format :
{{
    "canaux_principaux": ["...", "..."],
    "canaux_secondaires": ["...", "..."],
    "justification": {{
        "facebook": "...",
        "instagram": "...",
        "tiktok": "...",
        "whatsapp": "..."
    }},
    "budget_par_canal": {{
        "facebook_ads": "...",
        "instagram_ads": "...",
        "contenu_organique": "..."
    }},
    "conseil": "..."
}}
"""


def run_channel_selector(strategy: dict) -> dict:
    query_digital = f"plateformes réseaux sociaux algérie {strategy.get('cible_detaillee', '')} {strategy.get('positionnement', '')}"
    resultats_digital = search(query_digital, limit=2, categorie="digital_comportement")
    digital_context = "\n".join([r["texte"][:500] for r in resultats_digital])

    query_canaux = f"performance publicité {strategy.get('positionnement', '')} {strategy.get('angle_marketing', '')}"
    resultats_ads = search(query_canaux, limit=3, categorie="ads_performance")
    ads_context = "\n".join([r["texte"][:300] for r in resultats_ads])

    resultats_social = search(query_canaux, limit=2, categorie="social_engagement")
    social_context = "\n".join([r["texte"][:300] for r in resultats_social])

    context = {
        "positionnement": strategy.get("positionnement", ""),
        "cible_detaillee": str(strategy.get("cible_detaillee", ""))[:300],
        "angle_marketing": strategy.get("angle_marketing", ""),
        "budget_repartition": str(strategy.get("budget_repartition", "")),
        "digital_context": digital_context if digital_context else "Utilise tes connaissances sur les plateformes algériennes",
        "ads_context": ads_context if ads_context else "Données performance non disponibles",
        "social_context": social_context if social_context else "Données engagement non disponibles",
    }

    llm = get_llm(temperature=0.3)
    prompt = ChatPromptTemplate.from_template(CHANNEL_SELECTOR_PROMPT)
    chain = prompt | llm
    response = chain.invoke(context)
    return parse_json_response(response.content, llm)
