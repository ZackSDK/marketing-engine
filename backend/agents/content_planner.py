from langchain_core.prompts import ChatPromptTemplate
from core.llm import get_llm
from core.vector_store import search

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

DONNÉES RÉELLES SUR LES CONTENUS QUI PERFORMENT EN ALGÉRIE :
{content_context}

Utilise ces données pour recommander les meilleurs formats et types de contenu.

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
    # Cherche les données sur les contenus qui performent
    query_content = f"contenu viral engagement réseaux sociaux algérie {str(channels.get('canaux_principaux', ''))}"
    resultats_content = search(query_content, limit=3, categorie="digital_comportement")
    content_context = "\n".join([r["texte"] for r in resultats_content])

    context = {
        "canaux_principaux": str(channels.get("canaux_principaux", "")),
        "canaux_secondaires": str(channels.get("canaux_secondaires", "")),
        "positionnement": strategy.get("positionnement", ""),
        "idees_contenu": str(strategy.get("idees_contenu", "")),
        "timing": strategy.get("timing", ""),
        "content_context": content_context if content_context else "Utilise les formats populaires en Algérie",
    }

    llm = get_llm(temperature=0.4)
    prompt = ChatPromptTemplate.from_template(CONTENT_PLANNER_PROMPT)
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