from langchain_core.prompts import ChatPromptTemplate
from core.llm import get_llm

CONTENT_PLANNER_PROMPT = """
Tu es un expert en stratégie de contenu pour les réseaux sociaux algériens.
Tu sais exactement quel type de contenu fonctionne sur chaque plateforme
en Algérie selon la cible et le secteur.

Sur la base des canaux sélectionnés et de la stratégie, crée un plan de contenu détaillé.

INFORMATIONS :
- Canaux principaux : {canaux_principaux}
- Canaux secondaires : {canaux_secondaires}
- Positionnement : {positionnement}
- Idées de contenu : {idees_contenu}
- Timing : {timing}

Réponds en JSON structuré avec exactement ce format :
{{
    "plan_hebdomadaire": {{
        "lundi": ["...", "..."],
        "mercredi": ["...", "..."],
        "vendredi": ["...", "..."],
        "dimanche": ["...", "..."]
    }},
    "types_contenu": {{
        "posts_promotionnels": "...",
        "contenu_viral": "...",
        "contenu_educatif": "...",
        "contenu_conversion": "..."
    }},
    "nombre_publications_semaine": {{
        "facebook": "...",
        "instagram": "...",
        "tiktok": "..."
    }},
    "formats_recommandes": ["...", "..."],
    "themes_contenu": ["...", "...", "..."]
}}
"""

def run_content_planner(strategy: dict, channels: dict) -> dict:
    # On combine les infos de la stratégie et des canaux
    context = {
        "canaux_principaux": str(channels.get("canaux_principaux", "")),
        "canaux_secondaires": str(channels.get("canaux_secondaires", "")),
        "positionnement": strategy.get("positionnement", ""),
        "idees_contenu": str(strategy.get("idees_contenu", "")),
        "timing": strategy.get("timing", ""),
    }

    llm = get_llm(temperature=0.4)
    prompt = ChatPromptTemplate.from_template(CONTENT_PLANNER_PROMPT)
    chain = prompt | llm

    response = chain.invoke(context)

    import json, re
    content = response.content
    match = re.search(r'\{.*\}', content, re.DOTALL)
    if match:
        return json.loads(match.group())
    return {"erreur": "Format de réponse inattendu", "raw": content}