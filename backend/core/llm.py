from langchain_mistralai import ChatMistralAI
from core.config import MISTRAL_API_KEY

def get_llm(temperature: float = 0.3):
    return ChatMistralAI(
        model="mistral-large-latest",
        api_key=MISTRAL_API_KEY,
        temperature=temperature,
    )