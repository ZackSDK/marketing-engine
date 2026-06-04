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