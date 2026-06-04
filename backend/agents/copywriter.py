from langchain_core.prompts import ChatPromptTemplate
from core.llm import get_llm
from core.vector_store import search

COPYWRITER_PROMPT = """
Tu es un copywriter algérien expert en marketing digital.
Tu maîtrises parfaitement le mélange Darija/Français utilisé
sur les réseaux sociaux algériens.

Voici la stratégie marketing déjà définie :
- Positionnement : {positionnement}
- Cible : {cible_detaillee}
- Angle marketing : {angle_marketing}
- Ton : {ton}

EXPRESSIONS DARIJA ET HOOKS VIRAUX À UTILISER :
{darija_context}

⚠️ Règles strictes :
- Utilise le vrai mélange Darija/Français des jeunes algériens
- Pas d'arabe classique (fusha) — uniquement Darija translittérée
- Emojis pertinents et naturels
- Appel à l'action clair sur chaque contenu
- Adapte le format à chaque plateforme

Génère exactement ce JSON :
{{
    "facebook_post": {{
        "texte": "...",
        "hashtags": ["...", "..."],
        "conseil": "meilleur moment pour poster"
    }},
    "tiktok_script": {{
        "hook": "les 3 premières secondes — accroche visuelle",
        "contenu": "script complet de la vidéo",
        "cta": "appel à l'action final",
        "musique_suggeree": "type de musique recommandée"
    }},
    "whatsapp_message": {{
        "texte": "...",
        "conseil": "comment l'envoyer efficacement"
    }}
}}
"""

def run_copywriter(strategy: dict) -> dict:
    # Cherche les expressions Darija pertinentes
    query_darija = f"expressions darija marketing {strategy.get('angle_marketing', '')} {strategy.get('ton', '')}"
    resultats_darija = search(query_darija, limit=3, categorie="darija_lexique")
    darija_context = "\n".join([r["texte"] for r in resultats_darija])

    context = {
        "positionnement": strategy.get("positionnement", ""),
        "cible_detaillee": str(strategy.get("cible_detaillee", "")),
        "angle_marketing": strategy.get("angle_marketing", ""),
        "ton": str(strategy.get("ton", "")),
        "darija_context": darija_context if darija_context else "Utilise des expressions Darija naturelles",
    }

    llm = get_llm(temperature=0.7)
    prompt = ChatPromptTemplate.from_template(COPYWRITER_PROMPT)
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