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