import json
import re


def parse_json_response(content: str, llm) -> dict:
    content = re.sub(r'```json\s*', '', content)
    content = re.sub(r'```\s*', '', content)
    content = content.strip()

    def _extract(text):
        start = text.index('{')
        count = 0
        end = start
        for i, char in enumerate(text[start:], start):
            if char == '{':
                count += 1
            elif char == '}':
                count -= 1
            if count == 0:
                end = i
                break
        return json.loads(text[start:end + 1])

    # Niveau 1 : extraction par comptage d'accolades
    try:
        return _extract(content)
    except Exception:
        pass

    # Niveau 2 : self-correction via LLM
    try:
        from core.llm import get_llm
        llm2 = get_llm(temperature=0.1)
        correction = f"Extrais uniquement le JSON valide de ce texte sans rien d'autre :\n{content}"
        response2 = llm2.invoke(correction)
        content2 = re.sub(r'```json\s*|```\s*', '', response2.content).strip()
        return _extract(content2)
    except Exception:
        pass

    # Niveau 3 : fallback
    return {"erreur": "Format de réponse inattendu", "raw": content[:500]}
