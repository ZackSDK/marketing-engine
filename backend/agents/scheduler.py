from langchain_core.prompts import ChatPromptTemplate
from core.llm import get_llm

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
    context = {
        "plan_hebdomadaire": str(content_plan.get("plan_hebdomadaire", "")),
        "nombre_publications_semaine": str(content_plan.get("nombre_publications_semaine", "")),
        "canaux_principaux": str(channels.get("canaux_principaux", "")),
        "timing": strategy.get("timing", ""),
    }

    llm = get_llm(temperature=0.2)
    prompt = ChatPromptTemplate.from_template(SCHEDULER_PROMPT)
    chain = prompt | llm

    response = chain.invoke(context)

    import json, re
    content = response.content
    match = re.search(r'\{.*\}', content, re.DOTALL)
    if match:
        return json.loads(match.group())
    return {"erreur": "Format de réponse inattendu", "raw": content}