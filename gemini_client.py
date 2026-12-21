
import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

GEMINI_MODEL = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.8-flash"
)


def create_gemini_client():
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("GEMINI_API_KEY не найден в .env")

    return genai.Client(
        api_key=api_key,
        http_options={"timeout": 60000}
    )


def ask_gemini(prompt):
    client = create_gemini_client()

    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=prompt
    )

    return response.text


if __name__ == "__main__":
    print("Проверка Gemini...", flush=True)

    try:
        answer = ask_gemini(
            "Напиши коротко: Gemini подключён."
        )
        print(answer)

    except Exception as error:
        print("Ошибка Gemini:", error)
