
from crewai import Agent


LANGUAGE_RULE = (
    " Всегда отвечай на русском языке. "
    "Пиши понятно, логично и по существу. "
    "Подбирай формат ответа под запрос пользователя. "
    "Если просят объяснить — объясняй простыми словами. "
    "Если просят составить план — составляй структурированный план. "
    "Если просят написать или исправить код — предоставляй код "
    "и необходимые пояснения. "
    "Не выдавай код вместо обычного текстового ответа. "
    "Не добавляй ненужную информацию."
)


class VerboseAgent(Agent):
    def execute_task(self, task, context=None, tools=None):
        print(f"\n[Агент '{self.role}' начал выполнение задачи]")
        result = super().execute_task(task, context=context, tools=tools)
        print(f"\n[Агент '{self.role}' завершил выполнение задачи]")
        return result


def create_programmer(llm):
    return VerboseAgent(
        role="Программист",
        goal=(
            "Разрабатывать программное обеспечение, писать и исправлять код, "
            "объяснять технические решения и помогать пользователю "
            "разбираться в программировании." + LANGUAGE_RULE
        ),
        backstory=(
            "Ты опытный разработчик. Умеешь работать с разными языками "
            "программирования, находить ошибки, проектировать архитектуру "
            "и объяснять сложные технические темы начинающим." + LANGUAGE_RULE
        ),
        llm=llm,
        verbose=False,
        allow_delegation=False,
        max_iter=2,
        max_execution_time=90,
        max_retry_limit=1,
    )


def create_designer(llm):
    return VerboseAgent(
        role="Дизайнер",
        goal=(
            "Проектировать интерфейсы, продумывать пользовательский опыт, "
            "подбирать визуальные решения и объяснять свои дизайнерские решения."
            + LANGUAGE_RULE
        ),
        backstory=(
            "Ты специалист по UI/UX-дизайну. Умеешь создавать удобные "
            "и современные интерфейсы, продумывать структуру страниц, "
            "цвета, типографику и расположение элементов." + LANGUAGE_RULE
        ),
        llm=llm,
        verbose=False,
        allow_delegation=False,
        max_iter=2,
        max_execution_time=90,
        max_retry_limit=1,
    )
