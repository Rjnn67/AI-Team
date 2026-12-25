
from crewai import Crew, Task, Process
from agents import create_programmer, create_designer


def run_team(llm, task_description, department="both"):
    agents = []
    tasks = []
    task_map = {}

    strict_description = (
    f"{task_description}\n\n"
    "Правила ответа:\n"
    "- Отвечай на русском языке.\n"
    "- Пиши кратко, понятно и по существу.\n"
    "- Не растягивай ответ и не добавляй воду.\n"
    "- Если просят код — предоставь код.\n"
    "- Если просят объяснение — объясни простыми словами.\n"
    "- Если просят анализ или план — структурируй ответ.\n"
    "- Не ограничивай объём искусственно: раскрывай задачу "
    "настолько, насколько необходимо.\n"
)

    if department in ("programmer", "both"):
        programmer = create_programmer(llm)
        agents.append(programmer)

        programmer_task = Task(
            description=strict_description,
            expected_output="Готовый результат работы программиста.",
            agent=programmer,
            async_execution=(department == "both"),
        )

        tasks.append(programmer_task)
        task_map["programmer"] = programmer_task

    if department in ("designer", "both"):
        designer = create_designer(llm)
        agents.append(designer)

        designer_task = Task(
            description=strict_description,
            expected_output="Готовый результат работы дизайнера.",
            agent=designer,
            async_execution=(department == "both"),
        )

        tasks.append(designer_task)
        task_map["designer"] = designer_task

    if not agents:
        raise ValueError("Неизвестный отдел команды")

    crew = Crew(
        agents=agents,
        tasks=tasks,
        process=Process.sequential,
        verbose=False,
        memory=False,
    )

    crew.kickoff()

    results = {}

    for dept, task in task_map.items():
        raw = getattr(task.output, "raw", None)
        results[dept] = (
            str(raw) if raw is not None else str(task.output)
        ).strip()

    if department == "both":
        parts = []

        if results.get("programmer"):
            parts.append(
                f"### Программист\n{results['programmer']}"
            )

        if results.get("designer"):
            parts.append(
                f"### Дизайнер\n{results['designer']}"
            )

        return "\n\n".join(parts)

    return results.get(department, "").strip()
