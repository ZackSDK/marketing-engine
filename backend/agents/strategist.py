from langchain_mistralai import ChatMistralAI
from langchain_core.prompts import ChatPromptTemplate
from core.llm import get_llm

# Le prompt — c'est ici que réside l'intelligence du système
STRATEGIST_PROMPT = """
Tu es un expert en marketing digital algérien.
Tu connais parfaitement le marché local, les habitudes de consommation,
le calendrier culturel (Ramadan, Aïd, rentrée...) et la psychologie du consommateur algérien.

Sur la base du brief suivant, génère une stratégie marketing complète et exploitable.

BRIEF CLIENT :
- Secteur : {secteur}
- Ville : {ville}
- Cible : {cible}
- Budget : {budget} DZD
- Objectif : {objectif}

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

def run_strategist(brief: dict) -> dict:
    llm = get_llm(temperature=0.3)
    prompt = ChatPromptTemplate.from_template(STRATEGIST_PROMPT)
    chain = prompt | llm

    response = chain.invoke(brief)

    # Nettoie et parse le JSON
    import json, re
    content = response.content
    # Extrait le JSON si Mistral ajoute du texte autour
    match = re.search(r'\{.*\}', content, re.DOTALL)
    if match:
        return json.loads(match.group())
    return {"erreur": "Format de réponse inattendu", "raw": content}