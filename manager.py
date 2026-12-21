import os
import json
import time
from dotenv import load_dotenv
from litellm import completion
from crewai import LLM
from crew import run_team

load_dotenv()

MODEL = os.getenv("AI_MODEL", "cloudflare/@cf/zai-org/glm-4.7-flash")
API_KEY = os.getenv("CLOUDFLARE_API_KEY")
ACCOUNT_ID = os.getenv("CLOUDFLARE_ACCOUNT_ID")

TIMEOUT = int(os.getenv("AI_TIMEOUT", "120"))
MAX_RETRIES = int(os.getenv("AI_MAX_RETRIES", "2"))
MAX_HISTORY = 6

GREETINGS = {"привет", "hi", "hello", "йо", "ку", "здарова", "добрый день", "добрый вечер"}
DEPARTMENTS = {"direct", "programmer", "designer", "both"}
ERROR_PREFIXES = ("Ошибка AI Team:", "Ошибка:")

ROUTER_PROMPT = (
    "Ты роутер AI Team. Выбери отдел: direct, programmer, designer или both. "
    'Верни строго один JSON: {"department":"direct","task":"краткая задача"}'
)

DIRECT_PROMPT = (
    "Ты главный менеджер AI Team. Отвечай на русском коротко, по делу и без воды."
)


def is_error_message(text: str) -> bool:
    cleaned = (text or "").strip()
    return any(cleaned.startswith(prefix) for prefix in ERROR_PREFIXES)


def _base_url() -> str:
    return f"https://api.cloudflare.com/client/v4/accounts/{ACCOUNT_ID}/ai/v1"


def _is_retryable_error(error: Exception) -> bool:
    name = type(error).__name__.lower()
    text = str(error).lower()
    markers = (
        "timeout",
        "timed out",
        "ratelimit",
        "rate limit",
        "429",
        "500",
        "502",
        "503",
        "504",
        "connection",
        "temporarily unavailable",
    )
    return any(m in name or m in text for m in markers)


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
        result.append({"role": role, "content": content[:2000]})
    return result


def ask_ai(messages: list[dict], temperature: float = 0.3, timeout: int | None = None) -> str:
    def _req():
        response = completion(
            model=MODEL,
            messages=messages,
            api_key=API_KEY,
            api_base=_base_url(),
            temperature=temperature,
            timeout=timeout or TIMEOUT,
            num_retries=0,
        )
        choices = getattr(response, "choices", None) or []
        if not choices:
            return ""
        msg = getattr(choices[0], "message", None)
        return (getattr(msg, "content", "") or "").strip()

    return _call_with_retry(_req)


def parse_plan(raw_text: str) -> dict | None:
    start = raw_text.find("{")
    if start == -1:
        return None
    try:
        plan, _ = json.JSONDecoder().raw_decode(raw_text[start:])
        return plan if isinstance(plan, dict) else None
    except json.JSONDecodeError:
        return None


def create_team_llm() -> LLM:
    if not API_KEY or not ACCOUNT_ID:
        raise RuntimeError("Не настроены CLOUDFLARE_API_KEY или CLOUDFLARE_ACCOUNT_ID")

    return LLM(
        model=MODEL.removeprefix("cloudflare/"),
        custom_openai=True,
        base_url=_base_url(),
        api_key=API_KEY,
        temperature=0.3,
        timeout=TIMEOUT,
        max_retries=1,
    )


def ask_manager(messages: list[dict]) -> str:
    if not API_KEY:
        return "Ошибка AI Team: не указан CLOUDFLARE_API_KEY в .env"
    if not ACCOUNT_ID:
        return "Ошибка AI Team: не указан CLOUDFLARE_ACCOUNT_ID в .env"

    history = _trim_messages(messages)
    last_user = next(
        (m["content"].lower() for m in reversed(history) if m.get("role") == "user"),
        "",
    )

    if last_user in GREETINGS:
        return "Привет. Какую задачу делаем?"

    try:
        try:
            raw_plan = ask_ai(
                [{"role": "system", "content": ROUTER_PROMPT}, *history[-2:]],
                temperature=0.0,
                timeout=60,
            )
            plan = parse_plan(raw_plan)
        except Exception:
            plan = None

        if plan is None:
            answer = ask_ai(
                [{"role": "system", "content": DIRECT_PROMPT}, *history],
                temperature=0.3,
                timeout=90,
            )
            return answer or "Ошибка AI Team: пустой ответ от модели"

        department = str(plan.get("department", "direct")).strip().lower()
        task = str(plan.get("task", "")).strip()

        if department not in DEPARTMENTS:
            department = "direct"

        if department == "direct" or not task:
            answer = ask_ai(
                [{"role": "system", "content": DIRECT_PROMPT}, *history],
                temperature=0.3,
                timeout=90,
            )
            return answer or "Ошибка AI Team: пустой ответ от модели"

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
            return "Ошибка AI Team: команда вернула пустой ответ"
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

