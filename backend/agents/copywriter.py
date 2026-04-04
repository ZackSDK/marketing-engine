from langchain_core.prompts import ChatPromptTemplate
from core.llm import get_llm

# 🧠 Concept — temperature élevée ici (0.7) car on veut
# de la créativité pour le contenu, pas de la précision
COPYWRITER_PROMPT = """
Tu es un copywriter algérien expert en marketing digital.
Tu maîtrises parfaitement le mélange Darija/Français utilisé
sur les réseaux sociaux algériens.

Voici la stratégie marketing déjà définie :
- Positionnement : {positionnement}
- Cible : {cible_detaillee}
- Angle marketing : {angle_marketing}
- Ton : {ton}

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
    # 💡 Astuce — on extrait uniquement ce dont le copywriter
    # a besoin, pas toute la stratégie
    context = {
        "positionnement": strategy.get("positionnement", ""),
        "cible_detaillee": str(strategy.get("cible_detaillee", "")),
        "angle_marketing": strategy.get("angle_marketing", ""),
        "ton": str(strategy.get("ton", "")),
    }

    # ⚠️ Important — temperature 0.7 pour plus de créativité
    llm = get_llm(temperature=0.7)
    prompt = ChatPromptTemplate.from_template(COPYWRITER_PROMPT)
    chain = prompt | llm

    response = chain.invoke(context)

    import json, re
    content = response.content
    match = re.search(r'\{.*\}', content, re.DOTALL)
    if match:
        return json.loads(match.group())
    return {"erreur": "Format inattendu", "raw": content}