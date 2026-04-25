from langchain_core.prompts import ChatPromptTemplate
from core.llm import get_llm
from core.vector_store import search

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
    # Cherche les données sur les plateformes algériennes
    query_digital = f"plateformes réseaux sociaux algérie {strategy.get('cible_detaillee', '')} {strategy.get('positionnement', '')}"
    resultats_digital = search(query_digital, limit=2, categorie="digital_comportement")
    digital_context = "\n".join([r["texte"][:500]  for r in resultats_digital])

    context = {
        "positionnement": strategy.get("positionnement", ""),
        "cible_detaillee": str(strategy.get("cible_detaillee", ""))[:300],
        "angle_marketing": strategy.get("angle_marketing", ""),
        "budget_repartition": str(strategy.get("budget_repartition", "")),
        "digital_context": digital_context if digital_context else "Utilise tes connaissances sur les plateformes algériennes",
    }

    llm = get_llm(temperature=0.3)
    prompt = ChatPromptTemplate.from_template(CHANNEL_SELECTOR_PROMPT)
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