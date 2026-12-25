
from crewai import Crew, Task, Process
from agents import create_programmer, create_designer


def run_team(llm, task_description, department="both"):
    agents = []
    tasks = []
    task_map = {}

    task_description = (
        f"{task_description}\n\n"
        "Правила ответа:\n"
        "- Отвечай на русском языке.\n"
        "- Пиши понятно и по существу.\n"
        "- Соблюдай формат запроса пользователя.\n"
        "- Для объяснений используй обычный текст.\n"
        "- Для планов используй структурированные списки.\n"
        "- Для программирования предоставляй код и пояснения, "
        "если они необходимы.\n"
        "- Не заменяй объяснение кодом или макетом.\n"
        "- Не добавляй информацию, не относящуюся к задаче.\n"
    )

    if department in ("programmer", "both"):
        programmer = create_programmer(llm)
        agents.append(programmer)

        programmer_task = Task(
            description=task_description,
            expected_output=(
                "Полный ответ программиста, соответствующий запросу: "
                "объяснение, план, анализ или программный код."
            ),
            agent=programmer,
        )

        tasks.append(programmer_task)
        task_map["programmer"] = programmer_task

    if department in ("designer", "both"):
        designer = create_designer(llm)
        agents.append(designer)

        designer_task = Task(
            description=task_description,
            expected_output=(
                "Полный ответ дизайнера, соответствующий запросу: "
                "объяснение, анализ, рекомендации или дизайн-решение."
            ),
            agent=designer,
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
            parts.append(f"### Программист\n{results['programmer']}")

        if results.get("designer"):
            parts.append(f"### Дизайнер\n{results['designer']}")

        return "\n\n".join(parts)

    return results.get(department, "").strip()
