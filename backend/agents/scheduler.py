from langchain_core.prompts import ChatPromptTemplate
from core.llm import get_llm
from core.vector_store import search
from core.utils import parse_json_response

SCHEDULER_PROMPT = """
Tu es un expert en scheduling de contenu pour les réseaux sociaux algériens.
Tu connais parfaitement les habitudes digitales des algériens :
heures de connexion, jours actifs, comportement selon les saisons
et événements culturels (Ramadan, Aïd, rentrée scolaire...).

Sur la base du plan de contenu, crée un calendrier de publication optimal.

INFORMATIONS :
- Plan hebdomadaire : {plan_hebdomadaire}
- Nombre de publications : {nombre_publications_semaine}
- Canaux principaux : {canaux_principaux}
- Timing général : {timing}

DONNÉES RÉELLES SUR LES HEURES DE POINTE EN ALGÉRIE :
{peak_hours_context}

TENDANCES DU MARCHÉ ALGÉRIEN :
{tendances_context}

DONNÉES ENGAGEMENT PAR HEURE ET JOUR :
{social_context}

Utilise ces données pour optimiser les horaires de publication.

Réponds en JSON structuré avec exactement ce format :
{{
    "horaires_optimaux": {{
        "facebook": ["...", "..."],
        "instagram": ["...", "..."],
        "tiktok": ["...", "..."]
    }},
    "jours_optimaux": {{
        "facebook": ["...", "..."],
        "instagram": ["...", "..."],
        "tiktok": ["...", "..."]
    }},
    "calendrier_semaine": {{
        "lundi": {{"heure": "...", "plateforme": "...", "type_contenu": "..."}},
        "mercredi": {{"heure": "...", "plateforme": "...", "type_contenu": "..."}},
        "vendredi": {{"heure": "...", "plateforme": "...", "type_contenu": "..."}},
        "dimanche": {{"heure": "...", "plateforme": "...", "type_contenu": "..."}}
    }},
    "conseils_timing": ["...", "...", "..."],
    "evenements_importants": ["...", "...", "..."]
}}
"""


def run_scheduler(content_plan: dict, channels: dict, strategy: dict) -> dict:
    query_peaks = "heures de pointe algériens en ligne réseaux sociaux"
    resultats_peaks = search(query_peaks, limit=2, categorie="digital_comportement")
    peak_hours_context = "\n".join([r["texte"] for r in resultats_peaks])

    query_tendances = f"tendances marché {strategy.get('secteur', '')} {strategy.get('ville', '')}"
    resultats_tendances = search(query_tendances, limit=2, categorie="tendances_marche")
    tendances_context = "\n".join([r["texte"][:300] for r in resultats_tendances])

    query_horaires = f"engagement horaires {str(channels.get('canaux_principaux', ''))} algérie"
    resultats_social = search(query_horaires, limit=3, categorie="social_engagement")
    social_context = "\n".join([r["texte"][:300] for r in resultats_social])

    context = {
        "plan_hebdomadaire": str(content_plan.get("plan_hebdomadaire", "")),
        "nombre_publications_semaine": str(content_plan.get("nombre_publications_semaine", "")),
        "canaux_principaux": str(channels.get("canaux_principaux", "")),
        "timing": strategy.get("timing", ""),
        "peak_hours_context": peak_hours_context if peak_hours_context else "Heures de pointe : 12h-14h et 20h-00h en semaine",
        "tendances_context": tendances_context if tendances_context else "Tendances non disponibles",
        "social_context": social_context if social_context else "Données engagement non disponibles",
    }

    llm = get_llm(temperature=0.2)
    prompt = ChatPromptTemplate.from_template(SCHEDULER_PROMPT)
    chain = prompt | llm
    response = chain.invoke(context)
    return parse_json_response(response.content, llm)
