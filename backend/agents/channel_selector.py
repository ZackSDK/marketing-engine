from langchain_core.prompts import ChatPromptTemplate
from core.llm import get_llm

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
    # On extrait ce dont on a besoin depuis la stratégie
    context = {{
        "positionnement": strategy.get("positionnement", ""),
        "cible_detaillee": str(strategy.get("cible_detaillee", "")),
        "angle_marketing": strategy.get("angle_marketing", ""),
        "budget_repartition": str(strategy.get("budget_repartition", "")),
    }}

    llm = get_llm(temperature=0.3)
    prompt = ChatPromptTemplate.from_template(CHANNEL_SELECTOR_PROMPT)
    chain = prompt | llm

    response = chain.invoke(context)

    import json, re
    content = response.content
    match = re.search(r'\{.*\}', content, re.DOTALL)
    if match:
        return json.loads(match.group())
    return {{"erreur": "Format de réponse inattendu", "raw": content}}