from crewai import Crew, Task, Process
from agents import create_programmer, create_designer

NO_FLUFF_OUTPUT = (
    "Только готовый результат (код или макет). "
    "Без пояснений, разборов и примеров, если это явно не запрошено."
)


def run_team(llm, task_description, department="both"):
    agents = []
    tasks = []
    task_map = {}

    strict_description = (
        f"{task_description}\n\n"
        "Правило: выдавай только итоговый результат без пояснений и лишнего текста."
    )

    programmer_task = None
    if department in ("programmer", "both"):
        programmer = create_programmer(llm)
        agents.append(programmer)
        programmer_task = Task(
            description=strict_description,
            expected_output=NO_FLUFF_OUTPUT,
            agent=programmer,
        )
        tasks.append(programmer_task)
        task_map["programmer"] = programmer_task

    if department in ("designer", "both"):
        designer = create_designer(llm)
        agents.append(designer)
        designer_task = Task(
            description=strict_description,
            expected_output=NO_FLUFF_OUTPUT,
            agent=designer,
            context=[programmer_task] if programmer_task else [],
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
    )

    crew.kickoff()

    results = {}
    for dept, task in task_map.items():
        raw = getattr(task.output, "raw", None)
        results[dept] = (str(raw) if raw is not None else str(task.output)).strip()

    if department == "both":
        parts = []
        if results.get("programmer"):
            parts.append(f"### Программист\n{results['programmer']}")
        if results.get("designer"):
            parts.append(f"### Дизайнер\n{results['designer']}")
        return "\n\n".join(parts).strip()

    return results.get(department, "").strip()
