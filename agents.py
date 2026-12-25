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


class VerboseAgent(Agent):
    def execute_task(self, task, context=None, tools=None):  # type: ignore[no-untyped-def]
        print(f"\n[Агент '{self.role}' начал выполнение задачи]")
        result = super().execute_task(task, context=context, tools=tools)
        print(f"\n[Агент '{self.role}' завершил выполнение задачи]")
        return result


def create_programmer(llm):
    return VerboseAgent(
        role="Программист",
        goal="Разрабатывать код и исправлять ошибки без лишнего текста." + STRICT_NO_FLUFF,
        backstory=(
            "Опытный разработчик программного обеспечения. "
            "Пишет только чистый итоговый код." + STRICT_NO_FLUFF
        ),
        llm=llm,
        verbose=True,
        allow_delegation=False,
        max_iter=1,
        max_execution_time=90,
        max_retry_limit=1,
    )


def create_designer(llm):
    return VerboseAgent(
        role="Дизайнер и визуальный новатор",
        goal="Создавать структуру и интерфейсы без лишнего текста." + STRICT_NO_FLUFF + DESIGNER_FORMAT,
        backstory=(
            "Специалист по дизайну цифровых продуктов. "
            "Даёт только краткую структуру и макет." + STRICT_NO_FLUFF + DESIGNER_FORMAT
        ),
        llm=llm,
        verbose=True,
        allow_delegation=False,
        max_iter=1,
        max_execution_time=90,
        max_retry_limit=1,
    )
