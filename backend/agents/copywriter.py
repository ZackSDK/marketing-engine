from datetime import datetime
from langchain_core.prompts import ChatPromptTemplate
from core.llm import get_llm
from core.vector_store import search
from core.utils import parse_json_response

COPYWRITER_PROMPT = """
Tu es un copywriter algérien expert en marketing digital.
Tu maîtrises parfaitement le mélange Darija/Français utilisé
sur les réseaux sociaux algériens.
⚠️ RÈGLE ABSOLUE : Ne jamais inclure de phrases religieuses, philosophiques
ou hors contexte. Chaque phrase doit être directement liée au business
{nom_business} et ses produits {produits}.

Voici la stratégie marketing déjà définie :
- Positionnement : {positionnement}
- Cible : {cible_detaillee}
- Angle marketing : {angle_marketing}
- Ton : {ton}

Année courante : {annee_courante} — utilise cette année dans les hashtags
(ex: #Ramadan{annee_courante}, #Tendance{annee_courante}, #Mode{annee_courante})

EXPRESSIONS DARIJA ET HOOKS VIRAUX À UTILISER :
{darija_context}

TEMPLATES DE CONTENU PERFORMANTS :
{templates_context}

⚠️ Règles strictes :
- Utilise le vrai mélange Darija/Français des jeunes algériens
- Pas d'arabe classique (fusha) — uniquement Darija translittérée
- Emojis pertinents et naturels
- Appel à l'action clair sur chaque contenu
- Adapte le format à chaque plateforme
- Hashtags avec l'année {annee_courante} (jamais d'année passée)

Génère exactement ce JSON :
{{
    "facebook_post": {{
        "texte": "...",
        "hashtags": ["...", "..."],
        "conseil": "meilleur moment pour poster"
    }},
    "tiktok_script": {{
        "hook": "les 3 premières secondes — accroche visuelle",
        "contenu": "script complet de la vidéo",
        "cta": "appel à l'action final",
        "musique_suggeree": "type de musique recommandée"
    }},
    "whatsapp_message": {{
        "texte": "...",
        "conseil": "comment l'envoyer efficacement"
    }}
}}
"""


def run_copywriter(strategy: dict) -> dict:
    annee_courante = datetime.now().year

    query_darija = f"expressions darija marketing {strategy.get('angle_marketing', '')} {strategy.get('ton', '')}"
    resultats_darija = search(query_darija, limit=3, categorie="darija_lexique")
    darija_context = "\n".join([r["texte"] for r in resultats_darija])

    query_templates = f"template contenu {strategy.get('positionnement', '')} {strategy.get('angle_marketing', '')}"
    resultats_templates = search(query_templates, limit=2, categorie="content_templates")
    templates_context = "\n".join([r["texte"][:300] for r in resultats_templates])

    context = {
        "nom_business": strategy.get("nom_business", "votre business"),
        "produits": strategy.get("produits", "vos produits/services"),
        "positionnement": strategy.get("positionnement", ""),
        "cible_detaillee": str(strategy.get("cible_detaillee", "")),
        "angle_marketing": strategy.get("angle_marketing", ""),
        "ton": str(strategy.get("ton", "")),
        "annee_courante": annee_courante,
        "darija_context": darija_context if darija_context else "Utilise des expressions Darija naturelles",
        "templates_context": templates_context if templates_context else "Utilise les formats populaires en Algérie",
    }

    llm = get_llm(temperature=0.7)
    prompt = ChatPromptTemplate.from_template(COPYWRITER_PROMPT)
    chain = prompt | llm
    response = chain.invoke(context)
    return parse_json_response(response.content, llm)
