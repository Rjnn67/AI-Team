
from crewai import Agent


def create_programmer(llm):
    return Agent(
        role="Программист",
        goal=(
            "Разрабатывать программы, писать код, "
            "исправлять ошибки и проверять решения."
        ),
        backstory=(
            "Опытный разработчик программного обеспечения. "
            "Предпочитает простые, надёжные и эффективные решения."
        ),
        llm=llm,
        verbose=False,
        allow_delegation=False,
        max_iter=2,
        max_execution_time=90,
        max_retry_limit=1
    )


def create_designer(llm):
    return Agent(
        role="Дизайнер и визуальный новатор",
        goal=(
            "Создавать оригинальные концепции продуктов, "
            "продумывать структуру и интерфейсы."
        ),
        backstory=(
            "Специалист по дизайну цифровых продуктов "
            "и инновационным решениям."
        ),
        llm=llm,
        verbose=False,
        allow_delegation=False,
        max_iter=2,
        max_execution_time=90,
        max_retry_limit=1
    )
