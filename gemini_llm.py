import os
from dotenv import load_dotenv
from crewai import LLM

def create_gemini_llm():
    load_dotenv()

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY отсутствует в .env")

    model = os.getenv("GEMINI_MODEL", "gemini/gemini-3.5-flash-lite")

    return LLM(
        model=model,
        api_key=api_key,
        temperature=0.2
    )
