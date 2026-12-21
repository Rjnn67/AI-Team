
import os
from dotenv import load_dotenv
from litellm import completion

load_dotenv()

MODEL = os.getenv(
    "AI_MODEL",
    "cloudflare/@cf/meta/llama-3.1-8b-instruct"
)

SYSTEM_PROMPT = """
Ты — главный менеджер AI Team.
В твоей команде:
1. Программист — разработка и исправление программ.
2. Дизайнер — проектирование интерфейсов и визуальных решений.

Ты принимаешь задачи, определяешь порядок работы,
распределяешь задачи между специалистами,
проверяешь результаты и составляешь отчёты.

Не утверждай, что работа выполнена, если это не так.
Отвечай на русском языке, конкретно и по существу.
"""

def ask_manager(messages):
    if not os.getenv("CLOUDFLARE_API_KEY"):
        return "Не указан CLOUDFLARE_API_KEY в .env"

    if not os.getenv("CLOUDFLARE_ACCOUNT_ID"):
        return "Не указан CLOUDFLARE_ACCOUNT_ID в .env"

    response = completion(
        model=MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            *messages
        ],
        temperature=0.4
    )

    return response.choices[0].message.content
