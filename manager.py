
import os
import json
import time

import streamlit as st
from google import genai
from google.genai import types

from crew import run_team
from gemini_llm import create_gemini_llm


MAX_HISTORY = 6
TIMEOUT = int(os.getenv("AI_TIMEOUT", "120"))
MAX_RETRIES = int(os.getenv("AI_MAX_RETRIES", "2"))

GREETINGS = {
    "привет", "hi", "hello", "йо", "ку",
    "здарова", "добрый день", "добрый вечер"
}

DEPARTMENTS = {"direct", "programmer", "designer", "both"}
ERROR_PREFIXES = ("Ошибка AI Team:", "Ошибка:")

ROUTER_PROMPT = (
    "Ты роутер AI Team. Определи, какой отдел должен выполнить задачу: "
    "direct, programmer, designer или both. "
    'Верни строго один JSON без Markdown: '
    '{"department":"direct","task":"краткая задача"}'
)


DIRECT_PROMPT = (
    "Ты главный менеджер AI Team. "
    "Отвечай исключительно на русском языке. "
    "Пиши кратко, понятно и по существу. "
    "Не перегружай ответы лишней информацией. "
    "Обычно используй 3-8 предложений, если задача "
    "не требует более подробного ответа. "
    "Объясняй простыми словами. "
    "Используй списки и таблицы, когда это удобно. "
    "Если пользователь просит объяснение, объясняй, "
    "а не выдавай только код. "
    "Если пользователь просит код, предоставляй код. "
    "Не добавляй ненужные вступления и заключения."
)



def get_secret(name: str) -> str | None:
    value = os.getenv(name)

    if value:
        return value

    try:
        value = st.secrets.get(name)
        return str(value) if value else None
    except Exception:
        return None
        
MODEL = str(
    get_secret("GEMINI_MODEL") or "gemini-3.5-flash-lite"
).removeprefix("gemini/")

def is_error_message(text: str) -> bool:
    cleaned = (text or "").strip()
    return any(cleaned.startswith(prefix) for prefix in ERROR_PREFIXES)


def _is_retryable_error(error: Exception) -> bool:
    text = str(error).lower()
    markers = (
        "timeout",
        "timed out",
        "429",
        "500",
        "502",
        "503",
        "504",
        "connection",
        "temporarily unavailable",
        "resource_exhausted",
    )
    return any(marker in text for marker in markers)


def _call_with_retry(fn, retries: int = MAX_RETRIES, base_delay: float = 1.5):
    last_error = None

    for attempt in range(retries + 1):
        try:
            return fn()
        except Exception as error:
            last_error = error

            if attempt >= retries or not _is_retryable_error(error):
                raise

            time.sleep(base_delay * (attempt + 1))

    raise last_error


def _trim_messages(messages: list[dict]) -> list[dict]:
    result = []

    for item in messages[-MAX_HISTORY:]:
        role = item.get("role", "user")
        content = str(item.get("content", "")).strip()

        if not content or is_error_message(content):
            continue

        if role not in ("user", "assistant"):
            continue

        result.append({
            "role": role,
            "content": content[:2000],
        })

    return result


def ask_gemini(
    messages: list[dict],
    system_instruction: str,
    temperature: float = 0.3,
    timeout: int | None = None,
) -> str:
    api_key = get_secret("GEMINI_API_KEY")

    if not api_key:
        raise RuntimeError(
            "Не найден GEMINI_API_KEY. Добавь его в Streamlit Secrets."
        )

    def request():
        client = genai.Client(
            api_key=api_key,
            http_options={
                "timeout": (timeout or TIMEOUT) * 1000
            },
        )

        conversation = []

        for message in messages:
            role = "Пользователь" if message["role"] == "user" else "AI Team"
            conversation.append(
                f"{role}:\n{message['content']}"
            )

        prompt = "\n\n".join(conversation)

        response = client.models.generate_content(
            model=MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                temperature=temperature,
            ),
        )

        return (response.text or "").strip()

    return _call_with_retry(request)


def parse_plan(raw_text: str) -> dict | None:
    start = raw_text.find("{")

    if start == -1:
        return None

    try:
        plan, _ = json.JSONDecoder().raw_decode(raw_text[start:])
        return plan if isinstance(plan, dict) else None
    except json.JSONDecodeError:
        return None


def create_team_llm():
    return create_gemini_llm()


def ask_manager(messages: list[dict]) -> str:
    if not get_secret("GEMINI_API_KEY"):
        return "Ошибка AI Team: не найден GEMINI_API_KEY в Streamlit Secrets."

    history = _trim_messages(messages)

    last_user = next(
        (
            message["content"].lower()
            for message in reversed(history)
            if message.get("role") == "user"
        ),
        "",
    )

    if last_user in GREETINGS:
        return "Привет. Какую задачу делаем?"

    try:
        raw_plan = ask_gemini(
            history[-2:],
            system_instruction=ROUTER_PROMPT,
            temperature=0.0,
            timeout=60,
        )

        plan = parse_plan(raw_plan)

        if plan is None:
            answer = ask_gemini(
                history,
                system_instruction=DIRECT_PROMPT,
                temperature=0.3,
                timeout=90,
            )
            return answer or "Ошибка AI Team: пустой ответ от Gemini."

        department = str(
            plan.get("department", "direct")
        ).strip().lower()

        task = str(plan.get("task", "")).strip()

        if department not in DEPARTMENTS:
            department = "direct"

        if department == "direct" or not task:
            answer = ask_gemini(
                history,
                system_instruction=DIRECT_PROMPT,
                temperature=0.3,
                timeout=90,
            )
            return answer or "Ошибка AI Team: пустой ответ от Gemini."

        llm = create_team_llm()

        team_result = _call_with_retry(
            lambda: run_team(
                llm=llm,
                task_description=task,
                department=department,
            ),
            retries=1,
            base_delay=2.0,
        )

        answer = str(team_result or "").strip()

        if not answer:
            return "Ошибка AI Team: команда вернула пустой ответ."

        return answer

    except Exception as error:
        return f"Ошибка AI Team: {type(error).__name__}: {error}"


def ask_manager_with_meta(messages: list[dict]) -> tuple[str, str]:
    answer = ask_manager(messages)

    if is_error_message(answer):
        return answer, "direct"

    if "### Программист" in answer and "### Дизайнер" in answer:
        return answer, "both"

    if answer.startswith("### Программист"):
        return answer, "programmer"

    if answer.startswith("### Дизайнер"):
        return answer, "designer"

    return answer, "direct"
