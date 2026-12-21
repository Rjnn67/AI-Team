from crewai import Agent

STRICT_NO_FLUFF = (
    " Возвращай только готовый результат (код или макет). "
    "Никаких пояснений, разборов, комментариев и примеров использования, "
    "если пользователь прямо не попросил объяснить."
)

DESIGNER_FORMAT = (
    " Формат: краткая структура блоков, раскладка, токены/цвета/типографика "
    "и при необходимости компактный HTML/CSS-каркас."
)


def create_programmer(llm):
    return Agent(
        role="Программист",
        goal="Разрабатывать код и исправлять ошибки без лишнего текста." + STRICT_NO_FLUFF,
        backstory=(
            "Опытный разработчик программного обеспечения. "
            "Пишет только чистый итоговый код." + STRICT_NO_FLUFF
        ),
        llm=llm,
        verbose=False,
        allow_delegation=False,
        max_iter=1,
        max_execution_time=90,
        max_retry_limit=1,
    )


def create_designer(llm):
    return Agent(
        role="Дизайнер и визуальный новатор",
        goal="Создавать структуру и интерфейсы без лишнего текста." + STRICT_NO_FLUFF + DESIGNER_FORMAT,
        backstory=(
            "Специалист по дизайну цифровых продуктов. "
            "Даёт только краткую структуру и макет." + STRICT_NO_FLUFF + DESIGNER_FORMAT
        ),
        llm=llm,
        verbose=False,
        allow_delegation=False,
        max_iter=1,
        max_execution_time=90,
        max_retry_limit=1,
    )
