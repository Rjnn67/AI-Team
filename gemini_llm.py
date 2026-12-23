
import os
import streamlit as st
from crewai import LLM
from dotenv import load_dotenv


def get_gemini_secret(name):
    value = os.getenv(name)

    if value:
        return value

    try:
        value = st.secrets.get(name)
        return str(value) if value else None
    except Exception:
        return None


def create_gemini_llm():
    load_dotenv()

    api_key = get_gemini_secret("GEMINI_API_KEY")

    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY отсутствует в Streamlit Secrets."
        )

    model = str(
        get_gemini_secret("GEMINI_MODEL") or "gemini-3.5-flash-lite"
    )

    if not model.startswith("gemini/"):
        model = f"gemini/{model}"

    return LLM(
        model=model,
        api_key=api_key,
        temperature=0.2,
        timeout=120,
        max_retries=1,
    )
