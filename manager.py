import os
import json

import streamlit as st
from google import genai
from google.genai import types

from crew import run_team
from gemini_llm import create_gemini_llm


MAX_HISTORY = 6
TIMEOUT = int(os.getenv("AI_TIMEOUT", "120"))
MAX_RETRIES = int(os.getenv("AI_MAX_RETRIES", "1"))
MAX_TOTAL_ATTACHMENT_BYTES = 18 * 1024 * 1024
MAX_TEXT_FILE_BYTES = 1 * 1024 * 1024

GREETINGS = {
    "привет", "hi", "hello", "йо", "ку",
    "здарова", "добрый день", "добрый вечер"
}

DEPARTMENTS = {"direct", "programmer", "designer", "both"}
ERROR_PREFIXES = ("Ошибка AI Team:", "Ошибка:")

SUPPORTED_MIME_TYPES = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
    ".pdf": "application/pdf",
}


ROUTER_PROMPT = """
Ты — главный менеджер AI Team.

Твоя задача:
1. Понять запрос пользователя.
2. Определить, кто должен его выполнить.
3. Если задача простая и не требует специализированного агента,
   самостоятельно подготовить полноценный ответ.
4. Если приложены файлы, внимательно изучить их содержимое и учитывать
   их при выборе отдела и формулировке задачи.

Доступные отделы:

direct — обычные вопросы, объяснения, обучение, анализ,
составление планов, рекомендации и общие задачи.

programmer — написание, исправление, анализ и объяснение программного кода,
разработка программ и техническая отладка.

designer — проектирование интерфейсов, UI/UX, визуальные концепции,
дизайн и оформление цифровых продуктов.

both — только если для выполнения одной задачи действительно необходимы
и программист, и дизайнер.

Правила:
- Отвечай исключительно на русском языке.
- Учитывай контекст предыдущих сообщений.
- Не отправляй обычные вопросы и просьбы об объяснении программисту.
- Не отправляй запросы на составление обычных планов дизайнерам.
- Не выбирай both без реальной необходимости.
- Не создавай код, если пользователь его не просил.
- Если приложен файл, не делай вид, что изучил его, если содержимое недоступно.
- Формулируй задачу для агента конкретно и понятно.
- Если выбираешь direct, самостоятельно подготовь ответ.

Верни строго JSON без Markdown со следующими полями:

{
  "department": "direct",
  "task": "",
  "answer": "Готовый ответ пользователю"
}

Для programmer, designer и both:
- Заполни task.
- Оставь answer пустым.

Для direct:
- Заполни answer полноценным ответом.
- Оставь task пустым.
"""


DIRECT_PROMPT = (
    "Ты главный менеджер AI Team. "
    "Отвечай исключительно на русском языке. "
    "Пиши понятно, грамотно и по существу. "
    "Объясняй сложные темы простыми словами. "
    "Если просят план — составляй структурированный план. "
    "Если просят анализ — проводи полноценный анализ. "
    "Если просят объяснение — объясняй, а не выдавай только код. "
    "Не добавляй ненужные вступления и заключения. "
)

ATTACHMENT_ANALYSIS_PROMPT = """
Ты — аналитик AI Team. Изучи приложенные пользователем файлы и изображения.
Составь точное, полезное текстовое описание их содержимого для другого AI-агента.
Сохраняй важные детали, названия, значения, ошибки и требования.
Не выдумывай информацию. Если часть содержимого неразборчива, прямо укажи это.
Отвечай исключительно на русском языке.
"""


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
        "timeout", "timed out", "429", "500", "502", "503", "504",
        "connection", "temporarily unavailable", "resource_exhausted",
    )
    return any(marker in text for marker in markers)


def _call_with_retry(fn, retries: int = MAX_RETRIES, base_delay: float = 1.5):
    import time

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
        result.append({"role": role, "content": content[:2000]})
    return result


def _prepare_attachments(attachments):
    """Convert uploaded images/PDFs to Gemini parts and TXT files to text."""
    parts = []
    text_blocks = []
    total_bytes = 0

    for uploaded in attachments or []:
        filename = uploaded.name
        extension = os.path.splitext(filename.lower())[1]
        data = uploaded.getvalue()
        total_bytes += len(data)

        if total_bytes > MAX_TOTAL_ATTACHMENT_BYTES:
            raise ValueError("Общий размер вложений превышает 18 МБ. Отправь файлы меньшего размера.")

        if extension == ".txt":
            if len(data) > MAX_TEXT_FILE_BYTES:
                raise ValueError(f"Текстовый файл {filename} превышает 1 МБ.")
            text = data.decode("utf-8-sig", errors="replace")
            text_blocks.append(f"\n\nСодержимое файла {filename}:\n{text[:30000]}")
            continue

        mime_type = SUPPORTED_MIME_TYPES.get(extension)
        if not mime_type:
            raise ValueError(f"Формат файла {filename} не поддерживается.")

        parts.append(types.Part.from_bytes(data=data, mime_type=mime_type))

    return parts, "".join(text_blocks)


def ask_gemini(
    messages: list[dict],
    system_instruction: str,
    temperature: float = 0.3,
    timeout: int | None = None,
    json_mode: bool = False,
    attachments=None,
) -> str:
    api_key = get_secret("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "Не найден GEMINI_API_KEY. Добавь его в Streamlit Secrets."
        )

    history = _trim_messages(messages)
    conversation = []
    for message in history:
        role = "Пользователь" if message["role"] == "user" else "AI Team"
        conversation.append(f"{role}:\n{message['content']}")

    attachment_parts, text_attachments = _prepare_attachments(attachments)
    prompt = "\n\n".join(conversation)
    if text_attachments:
        prompt += "\n\nПРИЛОЖЕННЫЕ ТЕКСТОВЫЕ ФАЙЛЫ:" + text_attachments
    if not prompt:
        prompt = "Изучи приложенные файлы и выполни запрос пользователя."

    contents = [types.Part.from_text(text=prompt), *attachment_parts]

    def request():
        client = genai.Client(
            api_key=api_key,
            http_options={"timeout": (timeout or TIMEOUT) * 1000},
        )
        config = types.GenerateContentConfig(
            system_instruction=system_instruction,
            temperature=temperature,
            response_mime_type="application/json" if json_mode else "text/plain",
        )
        response = client.models.generate_content(
            model=MODEL,
            contents=contents,
            config=config,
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


def ask_manager(messages: list[dict], attachments=None) -> str:
    if not get_secret("GEMINI_API_KEY"):
        return "Ошибка AI Team: не найден GEMINI_API_KEY в Streamlit Secrets."

    history = _trim_messages(messages)
    if not history and not attachments:
        return "Напиши, какую задачу нужно выполнить, или прикрепи файл."

    last_user = next(
        (message["content"].strip().lower()
         for message in reversed(history) if message.get("role") == "user"),
        "",
    )
    if not attachments and last_user.rstrip("!.,?") in GREETINGS:
        return "Привет. Какую задачу делаем?"

    try:
        raw_plan = ask_gemini(
            history,
            system_instruction=ROUTER_PROMPT,
            temperature=0.2,
            timeout=TIMEOUT,
            json_mode=True,
            attachments=attachments,
        )
        plan = parse_plan(raw_plan)

        if plan is None:
            answer = ask_gemini(
                history,
                system_instruction=DIRECT_PROMPT,
                temperature=0.3,
                timeout=TIMEOUT,
                attachments=attachments,
            )
            return answer or "Ошибка AI Team: пустой ответ от Gemini."

        department = str(plan.get("department", "direct")).strip().lower()
        task = str(plan.get("task", "")).strip()
        direct_answer = str(plan.get("answer", "")).strip()
        if department not in DEPARTMENTS:
            department = "direct"

        if department == "direct":
            if direct_answer:
                return direct_answer
            answer = ask_gemini(
                history,
                system_instruction=DIRECT_PROMPT,
                temperature=0.3,
                timeout=TIMEOUT,
                attachments=attachments,
            )
            return answer or "Ошибка AI Team: пустой ответ от Gemini."

        if not task:
            answer = ask_gemini(
                history,
                system_instruction=DIRECT_PROMPT,
                temperature=0.3,
                timeout=TIMEOUT,
                attachments=attachments,
            )
            return answer or "Ошибка AI Team: не удалось определить задачу."

        # CrewAI получает подробный текстовый контекст файлов,
        # подготовленный Gemini, а не исходные бинарные вложения.
        if attachments:
            attachment_context = ask_gemini(
                [{"role": "user", "content": task}],
                system_instruction=ATTACHMENT_ANALYSIS_PROMPT,
                temperature=0.2,
                timeout=TIMEOUT,
                attachments=attachments,
            )
            if attachment_context:
                task += "\n\nКонтекст из приложенных пользователем файлов:\n" + attachment_context

        llm = create_team_llm()
        team_result = run_team(
            llm=llm,
            task_description=task,
            department=department,
        )
        answer = str(team_result or "").strip()
        if not answer:
            return "Ошибка AI Team: команда вернула пустой ответ."
        return answer

    except Exception as error:
        return f"Ошибка AI Team: {type(error).__name__}: {error}"


def ask_manager_with_meta(messages: list[dict], attachments=None) -> tuple[str, str]:
    answer = ask_manager(messages, attachments=attachments)
    if is_error_message(answer):
        return answer, "direct"
    if "### Программист" in answer and "### Дизайнер" in answer:
        return answer, "both"
    if answer.startswith("### Программист"):
        return answer, "programmer"
    if answer.startswith("### Дизайнер"):
        return answer, "designer"
    return answer, "direct"
