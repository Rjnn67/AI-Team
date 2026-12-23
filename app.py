
import importlib
import re
import streamlit as st
from storage import append_message, load_history, save_history

st.set_page_config(
    page_title="AI Team",
    page_icon="🤖",
    layout="wide",
)

AGENTS = [
    {
        "key": "manager",
        "name": "Менеджер",
        "role": "Управление",
        "color": "#A855F7",
        "placeholder": "Напиши менеджеру...",
    },
    {
        "key": "dev",
        "name": "Программист",
        "role": "Разработка",
        "color": "#3B82F6",
        "placeholder": "Поставь задачу программисту...",
    },
    {
        "key": "design",
        "name": "Дизайнер",
        "role": "Визуальные решения",
        "color": "#10B981",
        "placeholder": "Опиши задачу дизайнеру...",
    },
]

KEY_TO_AGENT = {a["key"]: a for a in AGENTS}

DEPT_LABELS = {
    "direct": "Менеджер",
    "programmer": "Программист",
    "designer": "Дизайнер",
    "both": "Команда",
}

if "messages" not in st.session_state:
    st.session_state.messages = load_history()

if "agent_radio" not in st.session_state:
    st.session_state.agent_radio = "manager"

if "active_agents" not in st.session_state:
    st.session_state.active_agents = []


st.markdown("""
<style>

/* ОСНОВА */

.stApp {
    background: #0B1020 !important;
    color: #E2E8F0 !important;
}

html, body, [class*="css"] {
    color: #E2E8F0;
}

header[data-testid="stHeader"] {
    background: #0B1020 !important;
}

.block-container {
    max-width: 1250px;
    padding-top: 2rem;
    padding-bottom: 7rem;
}

/* SIDEBAR */

[data-testid="stSidebar"] {
    background: #10172A !important;
    border-right: 1px solid #293650 !important;
}

[data-testid="stSidebar"] > div {
    background: #10172A !important;
}

[data-testid="stSidebar"] > div:first-child {
    padding: 28px 20px !important;
}

[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #F8FAFC !important;
}

/* ЛОГОТИП */

.brand {
    display: flex;
    align-items: center;
    gap: 10px;
    margin: 0 0 30px 0;
}

.brand-icon {
    width: 32px;
    height: 32px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 20px;
    background: #1B2942;
    border: 1px solid #35425D;
    border-radius: 9px;
}

.brand-title {
    color: #F8FAFC;
    font-size: 19px;
    font-weight: 800;
    letter-spacing: 1px;
}

/* ЗАГОЛОВКИ */

[data-testid="stSidebar"] h3 {
    margin-top: 10px !important;
    margin-bottom: 16px !important;
}

/* КАРТОЧКИ АГЕНТОВ */

[data-testid="stSidebar"] [role="radiogroup"] {
    display: flex !important;
    flex-direction: column !important;
    gap: 13px !important;
}

/* Общая карточка */

[data-testid="stSidebar"] [role="radiogroup"] label {
    position: relative !important;
    display: flex !important;
    align-items: center !important;
    min-height: 65px !important;
    box-sizing: border-box !important;
    padding: 13px 14px 13px 42px !important;
    margin: 0 !important;
    background: #151F35 !important;
    border: 1px solid #35425D !important;
    border-left-width: 3px !important;
    border-radius: 12px !important;
    cursor: pointer !important;
    transition:
        background 0.2s ease,
        border-color 0.2s ease,
        box-shadow 0.2s ease,
        transform 0.2s ease !important;
}

/* Убираем стандартные радио-кружки */

[data-testid="stSidebar"] [role="radiogroup"] label > div:first-child {
    display: none !important;
}

/* Цветные рамки карточек */

[data-testid="stSidebar"] [role="radiogroup"] label:nth-of-type(1) {
    border-color: #A855F7 !important;
    border-left-color: #A855F7 !important;
}

[data-testid="stSidebar"] [role="radiogroup"] label:nth-of-type(2) {
    border-color: #3B82F6 !important;
    border-left-color: #3B82F6 !important;
}

[data-testid="stSidebar"] [role="radiogroup"] label:nth-of-type(3) {
    border-color: #10B981 !important;
    border-left-color: #10B981 !important;
}

/* Светодиодные индикаторы */

[data-testid="stSidebar"] [role="radiogroup"] label::before {
    content: "";
    position: absolute;
    left: 17px;
    top: 50%;
    transform: translateY(-50%);
    width: 9px;
    height: 9px;
    border-radius: 50%;
    background: #64748B;
    box-shadow: 0 0 3px #64748B;
    transition: all 0.2s ease;
}

[data-testid="stSidebar"] [role="radiogroup"] label:nth-of-type(1)::before {
    --agent-color: #A855F7;
}

[data-testid="stSidebar"] [role="radiogroup"] label:nth-of-type(2)::before {
    --agent-color: #3B82F6;
}

[data-testid="stSidebar"] [role="radiogroup"] label:nth-of-type(3)::before {
    --agent-color: #10B981;
}

/* Подсветка выбранного агента */

[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
    background: #1B2942 !important;
    transform: translateY(-1px);
}

[data-testid="stSidebar"] [role="radiogroup"] label:nth-of-type(1):has(input:checked) {
    box-shadow:
        0 0 5px #A855F755,
        0 0 15px #A855F722,
        inset 0 0 12px #A855F710 !important;
}

[data-testid="stSidebar"] [role="radiogroup"] label:nth-of-type(2):has(input:checked) {
    box-shadow:
        0 0 5px #3B82F655,
        0 0 15px #3B82F622,
        inset 0 0 12px #3B82F610 !important;
}

[data-testid="stSidebar"] [role="radiogroup"] label:nth-of-type(3):has(input:checked) {
    box-shadow:
        0 0 5px #10B98155,
        0 0 15px #10B98122,
        inset 0 0 12px #10B98110 !important;
}

/* Свечение выбранной точки */

[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked)::before {
    background: var(--agent-color) !important;
    box-shadow:
        0 0 4px var(--agent-color),
        0 0 9px var(--agent-color),
        0 0 16px var(--agent-color) !important;
}

/* Текст агентов */

[data-testid="stSidebar"] [role="radiogroup"] label p {
    color: #F1F5F9 !important;
    font-size: 14px !important;
    font-weight: 600 !important;
    margin: 0 !important;
}

[data-testid="stSidebar"] [role="radiogroup"] label:hover {
    background: #1B2942 !important;
}

/* СКРЫВАЕМ ПОДПИСЬ RADIO */

[data-testid="stSidebar"] [data-testid="stWidgetLabel"] {
    display: none !important;
}

/* КНОПКИ SIDEBAR */

.stButton > button {
    min-height: 40px !important;
    background: #1B2942 !important;
    color: #E2E8F0 !important;
    border: 1px solid #35425D !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    transition: all 0.2s ease !important;
}

.stButton > button:hover {
    color: #FFFFFF !important;
    filter: brightness(1.2);
}

/* ОЧИСТИТЬ */

[data-testid="stSidebar"] [data-testid="stHorizontalBlock"] > div:first-child button {
    background: #7F1D2D !important;
    border: 1px solid #DC3545 !important;
    color: #FFFFFF !important;
    box-shadow: 0 0 8px #DC354522 !important;
}

[data-testid="stSidebar"] [data-testid="stHorizontalBlock"] > div:first-child button:hover {
    background: #991B2B !important;
    box-shadow: 0 0 12px #DC354555 !important;
}

/* ПЕРЕЗАГРУЗКА */

[data-testid="stSidebar"] [data-testid="stHorizontalBlock"] > div:last-child button {
    background: #1D4ED8 !important;
    border: 1px solid #3B82F6 !important;
    color: #FFFFFF !important;
    box-shadow: 0 0 8px #3B82F622 !important;
}

[data-testid="stSidebar"] [data-testid="stHorizontalBlock"] > div:last-child button:hover {
    background: #1E40AF !important;
    box-shadow: 0 0 12px #3B82F655 !important;
}

/* ПРИВЕТСТВИЕ */

.welcome {
    text-align: center;
    padding: 75px 20px 65px;
}

.welcome h1 {
    font-size: 42px;
    font-weight: 700;
    color: #F8FAFC;
    margin-bottom: 12px;
}

.welcome p {
    font-size: 16px;
    color: #94A3B8;
}

/* СООБЩЕНИЯ */

[data-testid="stChatMessage"] {
    background: #151F35 !important;
    border: 1px solid #293650 !important;
    border-radius: 14px !important;
    padding: 18px !important;
    margin-bottom: 14px !important;
}

[data-testid="stChatMessage"] p {
    color: #E2E8F0 !important;
}

/* КОД */

[data-testid="stCodeBlock"],
[data-testid="stCodeBlock"] > div,
[data-testid="stCodeBlock"] pre,
[data-testid="stCodeBlock"] code,
.stCodeBlock,
.stCodeBlock pre,
.stCodeBlock code {
    background: #080F1D !important;
    color: #E2E8F0 !important;
}

[data-testid="stCodeBlock"] {
    border: 1px solid #35425D !important;
    border-radius: 12px !important;
    overflow: hidden !important;
}

[data-testid="stCodeBlock"] button {
    background: #17243A !important;
    color: #CBD5E1 !important;
    border: 1px solid #35425D !important;
    border-radius: 7px !important;
}

[data-testid="stCodeBlock"] button:hover {
    background: #263653 !important;
    color: #FFFFFF !important;
}

/* НИЖНЯЯ ПАНЕЛЬ */

[data-testid="stBottom"],
[data-testid="stBottom"] > div {
    background: #0B1020 !important;
}

/* ПОЛЕ ВВОДА */

[data-testid="stChatInput"] {
    background: #151F35 !important;
    border: 1px solid #35425D !important;
    border-radius: 14px !important;
    box-shadow: none !important;
}

[data-testid="stChatInput"] > div {
    background: #151F35 !important;
    border-radius: 14px !important;
}

[data-testid="stChatInput"] textarea {
    background: transparent !important;
    color: #F1F5F9 !important;
    caret-color: #10B981 !important;
}

[data-testid="stChatInput"] textarea::placeholder {
    color: #94A3B8 !important;
}

/* КНОПКА ОТПРАВКИ — НЕАКТИВНАЯ */

[data-testid="stChatInput"] button {
    background: #293650 !important;
    color: #94A3B8 !important;
    border: 1px solid #35425D !important;
    border-radius: 9px !important;
    transition: all 0.2s ease !important;
}

/* КНОПКА ОТПРАВКИ — ЕСТЬ ТЕКСТ */

[data-testid="stChatInput"]:has(textarea:not(:placeholder-shown)) button {
    background: #10B981 !important;
    color: #FFFFFF !important;
    border: 1px solid #34D399 !important;
    box-shadow:
        0 0 4px #10B981,
        0 0 10px #10B981,
        0 0 20px #10B98188 !important;
}

[data-testid="stChatInput"]:has(textarea:not(:placeholder-shown)) button:hover {
    background: #059669 !important;
    box-shadow:
        0 0 6px #10B981,
        0 0 14px #10B981,
        0 0 25px #10B981AA !important;
}

/* ФОКУС ПОЛЯ ВВОДА */

[data-testid="stChatInput"]:focus-within {
    border-color: #DC3545 !important;
}

/* УБИРАЕМ РАЗДЕЛИТЕЛИ */

hr,
[data-testid="stSidebar"] hr {
    display: none !important;
}

/* ПОДПИСИ */

.stCaption {
    color: #94A3B8 !important;
}

[data-testid="stMarkdownContainer"] {
    color: #E2E8F0;
}

/* ФОН КОНТЕЙНЕРОВ */

[data-testid="stVerticalBlock"],
[data-testid="stHorizontalBlock"] {
    background-color: transparent;
}

</style>
""", unsafe_allow_html=True)


def display_message(content: str):
    parts = re.split(r"(```[\w+-]*\n.*?```)", content, flags=re.S)

    for part in parts:
        if part.startswith("```") and part.endswith("```"):
            match = re.match(r"```([\w+-]*)\n(.*?)```", part, re.S)

            if match:
                st.code(
                    match.group(2).rstrip("\n"),
                    language=match.group(1) or "text",
                    wrap_lines=False,
                )

        elif part.strip():
            st.markdown(part)


# SIDEBAR

with st.sidebar:

    st.markdown(
        """
        <div class="brand">
            <span class="brand-icon">🤖</span>
            <span class="brand-title">AI TEAM</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("### Команда")

    picked_key = st.radio(
        "Выбрать агента",
        options=[a["key"] for a in AGENTS],
        format_func=lambda key: (
            KEY_TO_AGENT[key]["name"]
            + "  ·  "
            + KEY_TO_AGENT[key]["role"]
        ),
        key="agent_radio",
        label_visibility="collapsed",
    )

    col1, col2 = st.columns(2)

    if col1.button("Очистить", use_container_width=True):
        st.session_state.messages = []
        save_history([])
        st.rerun()

    if col2.button("Перезагрузка", use_container_width=True):
        import agents
        import crew
        import manager

        importlib.reload(agents)
        importlib.reload(crew)
        importlib.reload(manager)

        st.rerun()


current_agent = KEY_TO_AGENT[picked_key]


# ПРИВЕТСТВИЕ

st.markdown(
    """
    <div class="welcome">
        <h1>Команда ИИ</h1>
        <p>Поставьте задачу — команда поможет воплотить её в жизнь.</p>
    </div>
    """,
    unsafe_allow_html=True,
)


# ИСТОРИЯ ЧАТА

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        if message.get("role") == "assistant" and message.get("department"):
            st.caption(
                DEPT_LABELS.get(
                    message["department"],
                    message["department"],
                )
            )

        display_message(message["content"])


# ВВОД СООБЩЕНИЯ

if prompt := st.chat_input(current_agent["placeholder"]):

    st.session_state.messages = append_message(
        st.session_state.messages,
        role="user",
        content=prompt,
        status="ok",
    )

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):

        with st.spinner("Менеджер обрабатывает задачу..."):

            try:
                import manager

                answer, department = manager.ask_manager_with_meta(
                    st.session_state.messages
                )

            except Exception as error:
                answer = f"Ошибка: {type(error).__name__}: {error}"
                department = "direct"

        st.caption(
            DEPT_LABELS.get(department, department)
        )

        display_message(answer)

    import manager

    status = "error" if manager.is_error_message(answer) else "ok"

    st.session_state.messages = append_message(
        st.session_state.messages,
        role="assistant",
        content=answer,
        department=department,
        status=status,
    )

    st.rerun()
