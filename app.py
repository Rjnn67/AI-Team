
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

/* ОСНОВНОЙ ИНТЕРФЕЙС */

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
    padding: 28px 18px !important;
}

[data-testid="stSidebar"] h3 {
    color: #F8FAFC !important;
}

/* ЛОГОТИП */

.brand {
    display: flex;
    align-items: center;
    gap: 10px;
    margin-bottom: 30px;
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

/* ЗАГОЛОВОК КОМАНДЫ */

.team-heading {
    color: #F8FAFC;
    font-size: 18px;
    font-weight: 700;
    margin: 28px 0 16px;
}

/* КАРТОЧКИ RADIO */

[data-testid="stSidebar"] [role="radiogroup"] {
    display: flex !important;
    flex-direction: column !important;
    gap: 13px !important;
}

/* Каждая карточка */

[data-testid="stSidebar"] [role="radiogroup"] label {
    position: relative !important;
    display: flex !important;
    align-items: center !important;
    min-height: 70px !important;
    box-sizing: border-box !important;
    margin: 0 !important;
    padding: 13px 14px 13px 42px !important;
    background: #151F35 !important;
    border: 1px solid #293650 !important;
    border-radius: 12px !important;
    overflow: hidden !important;
    cursor: pointer !important;
    transition: background .2s ease, box-shadow .2s ease !important;
}

/* Убираем стандартные цвета Streamlit */

[data-testid="stSidebar"] [role="radiogroup"] label:hover {
    background: #1B2942 !important;
}

/* ЦВЕТНОЙ УГОЛОК L — МЕНЕДЖЕР */

[data-testid="stSidebar"] [role="radiogroup"] label:nth-child(1)::before {
    content: "";
    position: absolute;
    top: 0;
    left: 0;
    width: 34%;
    height: 2px;
    background: #A855F7;
    box-shadow: 0 0 8px #A855F7;
    pointer-events: none;
}

[data-testid="stSidebar"] [role="radiogroup"] label:nth-child(1)::after {
    content: "";
    position: absolute;
    top: 0;
    left: 0;
    width: 2px;
    height: 48%;
    background: #A855F7;
    box-shadow: 0 0 8px #A855F7;
    pointer-events: none;
}

/* ЦВЕТНОЙ УГОЛОК L — ПРОГРАММИСТ */

[data-testid="stSidebar"] [role="radiogroup"] label:nth-child(2)::before {
    content: "";
    position: absolute;
    top: 0;
    left: 0;
    width: 34%;
    height: 2px;
    background: #3B82F6;
    box-shadow: 0 0 8px #3B82F6;
    pointer-events: none;
}

[data-testid="stSidebar"] [role="radiogroup"] label:nth-child(2)::after {
    content: "";
    position: absolute;
    top: 0;
    left: 0;
    width: 2px;
    height: 48%;
    background: #3B82F6;
    box-shadow: 0 0 8px #3B82F6;
    pointer-events: none;
}

/* ЦВЕТНОЙ УГОЛОК L — ДИЗАЙНЕР */

[data-testid="stSidebar"] [role="radiogroup"] label:nth-child(3)::before {
    content: "";
    position: absolute;
    top: 0;
    left: 0;
    width: 34%;
    height: 2px;
    background: #10B981;
    box-shadow: 0 0 8px #10B981;
    pointer-events: none;
}

[data-testid="stSidebar"] [role="radiogroup"] label:nth-child(3)::after {
    content: "";
    position: absolute;
    top: 0;
    left: 0;
    width: 2px;
    height: 48%;
    background: #10B981;
    box-shadow: 0 0 8px #10B981;
    pointer-events: none;
}

/* СЕРАЯ ТОЧКА АКТИВНОСТИ — НЕ МЕНЯЕТСЯ */

[data-testid="stSidebar"] [role="radiogroup"] label {
    --activity-color: #64748B;
}

[data-testid="stSidebar"] [role="radiogroup"] label .activity-dot {
    background: #64748B !important;
}

/* КРУЖОК ВЫБОРА RADIO */

[data-testid="stSidebar"] [role="radiogroup"] label input[type="radio"] {
    accent-color: #A855F7 !important;
}

/* Выбранный кружок менеджера */

[data-testid="stSidebar"] [role="radiogroup"] label:nth-child(1):has(input:checked) {
    background: #211B38 !important;
    box-shadow: 0 0 12px #A855F733 !important;
}

[data-testid="stSidebar"] [role="radiogroup"] label:nth-child(1):has(input:checked) input {
    accent-color: #A855F7 !important;
}

/* Выбранный кружок программиста */

[data-testid="stSidebar"] [role="radiogroup"] label:nth-child(2):has(input:checked) {
    background: #172640 !important;
    box-shadow: 0 0 12px #3B82F633 !important;
}

[data-testid="stSidebar"] [role="radiogroup"] label:nth-child(2):has(input:checked) input {
    accent-color: #3B82F6 !important;
}

/* Выбранный кружок дизайнера */

[data-testid="stSidebar"] [role="radiogroup"] label:nth-child(3):has(input:checked) {
    background: #142C2B !important;
    box-shadow: 0 0 12px #10B98133 !important;
}

[data-testid="stSidebar"] [role="radiogroup"] label:nth-child(3):has(input:checked) input {
    accent-color: #10B981 !important;
}

/* ВНУТРЕННИЙ КРУЖОК BASEWEB */

[data-testid="stSidebar"] [role="radiogroup"] label:nth-child(1):has(input:checked) > div:first-child {
    border-color: #A855F7 !important;
}

[data-testid="stSidebar"] [role="radiogroup"] label:nth-child(2):has(input:checked) > div:first-child {
    border-color: #3B82F6 !important;
}

[data-testid="stSidebar"] [role="radiogroup"] label:nth-child(3):has(input:checked) > div:first-child {
    border-color: #10B981 !important;
}

[data-testid="stSidebar"] [role="radiogroup"] label:nth-child(1):has(input:checked) > div:first-child > div {
    background: #A855F7 !important;
}

[data-testid="stSidebar"] [role="radiogroup"] label:nth-child(2):has(input:checked) > div:first-child > div {
    background: #3B82F6 !important;
}

[data-testid="stSidebar"] [role="radiogroup"] label:nth-child(3):has(input:checked) > div:first-child > div {
    background: #10B981 !important;
}

/* ТЕКСТ RADIO */

[data-testid="stSidebar"] [role="radiogroup"] label p {
    color: #F1F5F9 !important;
    font-size: 14px !important;
    font-weight: 600 !important;
}

/* СКРЫТЬ ПОДПИСЬ RADIO */

[data-testid="stSidebar"] [data-testid="stWidgetLabel"] {
    display: none !important;
}

/* КНОПКИ SIDEBAR */

.stButton > button {
    min-height: 40px !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    transition: all .2s ease !important;
}

/* ОЧИСТИТЬ */

[data-testid="stSidebar"] [data-testid="stHorizontalBlock"] > div:first-child button {
    background: #7F1D2D !important;
    color: #FFFFFF !important;
    border: 1px solid #DC3545 !important;
}

/* ПЕРЕЗАГРУЗКА */

[data-testid="stSidebar"] [data-testid="stHorizontalBlock"] > div:last-child button {
    background: #1D4ED8 !important;
    color: #FFFFFF !important;
    border: 1px solid #3B82F6 !important;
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

/* ТЁМНЫЕ БЛОКИ КОДА */

[data-testid="stCodeBlock"] {
    background: #080F1D !important;
    border: 1px solid #293650 !important;
    border-radius: 12px !important;
    overflow: hidden !important;
}

[data-testid="stCodeBlock"] > div,
[data-testid="stCodeBlock"] pre,
[data-testid="stCodeBlock"] code,
[data-testid="stCodeBlock"] span,
[data-testid="stCodeBlock"] div {
    background-color: #080F1D !important;
}

[data-testid="stCodeBlock"] pre,
[data-testid="stCodeBlock"] code {
    color: #E2E8F0 !important;
}

/* КНОПКА КОПИРОВАНИЯ */

[data-testid="stCodeBlock"] button {
    background: #111D32 !important;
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
    border: 1px solid #6D3CC3 !important;
    border-radius: 14px !important;
    box-shadow: 0 0 5px #A855F722 !important;
    transition: all .2s ease !important;
}

[data-testid="stChatInput"] > div {
    background: #151F35 !important;
    border-radius: 14px !important;
}

[data-testid="stChatInput"] textarea {
    background: transparent !important;
    color: #F1F5F9 !important;
    caret-color: #A855F7 !important;
}

[data-testid="stChatInput"] textarea::placeholder {
    color: #94A3B8 !important;
}

/* ФИОЛЕТОВОЕ СВЕЧЕНИЕ ПРИ ФОКУСЕ */

[data-testid="stChatInput"]:focus-within {
    border: 1px solid #A855F7 !important;
    box-shadow:
        0 0 5px #A855F7,
        0 0 12px #A855F766,
        0 0 22px #A855F733 !important;
}

/* КНОПКА ОТПРАВКИ */

[data-testid="stChatInput"] button {
    background: #293650 !important;
    color: #CBD5E1 !important;
    border: 1px solid #35425D !important;
    border-radius: 9px !important;
    transition: all .2s ease !important;
}

/* ЗЕЛЁНОЕ LED-СВЕЧЕНИЕ ПРИ ВВОДЕ */

[data-testid="stChatInput"]:has(textarea:not(:placeholder-shown)) button {
    background: #059669 !important;
    color: #FFFFFF !important;
    border: 1px solid #34D399 !important;
    box-shadow:
        0 0 4px #10B981,
        0 0 10px #10B981,
        0 0 20px #10B98188 !important;
}

[data-testid="stChatInput"]:has(textarea:not(:placeholder-shown)) button:hover {
    background: #047857 !important;
    box-shadow:
        0 0 7px #10B981,
        0 0 15px #10B981,
        0 0 26px #10B981AA !important;
}

/* ФОКУС ПОЛЯ */

[data-testid="stChatInput"]:focus-within textarea {
    outline: none !important;
}

/* ПОДПИСИ И РАЗДЕЛИТЕЛИ */

.stCaption {
    color: #94A3B8 !important;
}

hr {
    display: none !important;
}

[data-testid="stVerticalBlock"],
[data-testid="stHorizontalBlock"] {
    background: transparent !important;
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

    st.markdown(
        '<div class="team-heading">Команда</div>',
        unsafe_allow_html=True,
    )

    picked_key = st.radio(
        "Выбрать агента",
        options=[a["key"] for a in AGENTS],
        format_func=lambda key: (
            KEY_TO_AGENT[key]["name"]
            + " · "
            + KEY_TO_AGENT[key]["role"]
        ),
        key="agent_radio",
        label_visibility="collapsed",
    )

    col1, col2 = st.columns(2)

    with col1:
        if st.button("Очистить", use_container_width=True):
            st.session_state.messages = []
            save_history([])
            st.rerun()

    with col2:
        if st.button("Перезагрузка", use_container_width=True):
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

    avatar = "🙂" if message["role"] == "user" else "🤖"

    with st.chat_message(message["role"], avatar=avatar):

        if message.get("role") == "assistant" and message.get("department"):
            st.caption(
                DEPT_LABELS.get(
                    message["department"],
                    message["department"],
                )
            )

        display_message(message["content"])


# ОТПРАВКА СООБЩЕНИЯ

if prompt := st.chat_input(current_agent["placeholder"]):

    st.session_state.messages = append_message(
        st.session_state.messages,
        role="user",
        content=prompt,
        status="ok",
    )

    with st.chat_message("user", avatar="🙂"):
        st.markdown(prompt)

    with st.chat_message("assistant", avatar="🤖"):

        with st.spinner("Менеджер обрабатывает задачу..."):

            try:
                import manager

                answer, department = manager.ask_manager_with_meta(
                    st.session_state.messages
                )

            except Exception as error:
                answer = f"Ошибка: {type(error).__name__}: {error}"
                department = "direct"

        st.caption(DEPT_LABELS.get(department, department))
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
