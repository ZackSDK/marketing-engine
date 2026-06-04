from langchain_core.prompts import ChatPromptTemplate
from core.llm import get_llm
from core.vector_store import search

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
    # Cherche les heures de pointe algériennes
    query_peaks = "heures de pointe algériens en ligne réseaux sociaux"
    resultats_peaks = search(query_peaks, limit=2, categorie="digital_comportement")
    peak_hours_context = "\n".join([r["texte"] for r in resultats_peaks])

    context = {
        "plan_hebdomadaire": str(content_plan.get("plan_hebdomadaire", "")),
        "nombre_publications_semaine": str(content_plan.get("nombre_publications_semaine", "")),
        "canaux_principaux": str(channels.get("canaux_principaux", "")),
        "timing": strategy.get("timing", ""),
        "peak_hours_context": peak_hours_context if peak_hours_context else "Heures de pointe : 12h-14h et 20h-00h en semaine",
    }

    llm = get_llm(temperature=0.2)
    prompt = ChatPromptTemplate.from_template(SCHEDULER_PROMPT)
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