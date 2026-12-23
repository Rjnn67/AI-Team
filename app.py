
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

/* ОСНОВНОЙ ФОН */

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

/* БОКОВАЯ ПАНЕЛЬ */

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

[data-testid="stSidebar"] h3 {
    color: #F8FAFC !important;
    margin-bottom: 18px !important;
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

/* КАРТОЧКИ АГЕНТОВ */

[data-testid="stSidebar"] [class*="st-key-select_manager"],
[data-testid="stSidebar"] [class*="st-key-select_dev"],
[data-testid="stSidebar"] [class*="st-key-select_design"] {
    margin-bottom: 12px;
}

[data-testid="stSidebar"] [class*="st-key-select_manager"] button,
[data-testid="stSidebar"] [class*="st-key-select_dev"] button,
[data-testid="stSidebar"] [class*="st-key-select_design"] button {
    width: 100%;
    min-height: 70px;
    text-align: left !important;
    justify-content: flex-start !important;
    white-space: pre-line !important;
    background: #151F35 !important;
    color: #F1F5F9 !important;
    border-radius: 13px !important;
    border: 1px solid #35425D !important;
    border-left-width: 3px !important;
    padding: 12px 15px 12px 38px !important;
    position: relative !important;
    transition: all 0.2s ease !important;
}

/* Цвет каждой рамки */

[data-testid="stSidebar"] [class*="st-key-select_manager"] button {
    border-color: #A855F7 !important;
}

[data-testid="stSidebar"] [class*="st-key-select_dev"] button {
    border-color: #3B82F6 !important;
}

[data-testid="stSidebar"] [class*="st-key-select_design"] button {
    border-color: #10B981 !important;
}

/* Серые индикаторы — выбор не включает свечение */

[data-testid="stSidebar"] [class*="st-key-select_manager"] button::before,
[data-testid="stSidebar"] [class*="st-key-select_dev"] button::before,
[data-testid="stSidebar"] [class*="st-key-select_design"] button::before {
    content: "";
    position: absolute;
    left: 15px;
    top: 50%;
    transform: translateY(-50%);
    width: 9px;
    height: 9px;
    border-radius: 50%;
    background: #64748B;
    box-shadow: 0 0 3px #64748B;
}

/* Выбранная карточка */

[data-testid="stSidebar"] [class*="st-key-select_manager"] button:hover {
    background: #211B38 !important;
    box-shadow: 0 0 12px #A855F733 !important;
}

[data-testid="stSidebar"] [class*="st-key-select_dev"] button:hover {
    background: #172640 !important;
    box-shadow: 0 0 12px #3B82F633 !important;
}

[data-testid="stSidebar"] [class*="st-key-select_design"] button:hover {
    background: #142C2B !important;
    box-shadow: 0 0 12px #10B98133 !important;
}

/* ВЫБРАННЫЙ АГЕНТ */

[data-testid="stSidebar"] [class*="st-key-select_manager"] button:focus:not(:active) {
    border-color: #A855F7 !important;
    box-shadow: 0 0 12px #A855F755 !important;
}

[data-testid="stSidebar"] [class*="st-key-select_dev"] button:focus:not(:active) {
    border-color: #3B82F6 !important;
    box-shadow: 0 0 12px #3B82F655 !important;
}

[data-testid="stSidebar"] [class*="st-key-select_design"] button:focus:not(:active) {
    border-color: #10B981 !important;
    box-shadow: 0 0 12px #10B98155 !important;
}

/* КНОПКИ SIDEBAR */

.stButton > button {
    color: #E2E8F0 !important;
    font-weight: 600 !important;
    transition: all 0.2s ease !important;
}

/* ОЧИСТИТЬ */

[data-testid="stSidebar"] [class*="st-key-clear_history"] button {
    background: #7F1D2D !important;
    border: 1px solid #DC3545 !important;
    color: white !important;
    border-radius: 10px !important;
}

/* ПЕРЕЗАГРУЗКА */

[data-testid="stSidebar"] [class*="st-key-reload_app"] button {
    background: #1D4ED8 !important;
    border: 1px solid #3B82F6 !important;
    color: white !important;
    border-radius: 10px !important;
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

/* АВАТАРЫ */

[data-testid="stChatMessage"] [data-testid="chatAvatarIcon-user"] {
    background: #F08AA4 !important;
}

[data-testid="stChatMessage"] [data-testid="chatAvatarIcon-assistant"] {
    background: #F2A66F !important;
}

/* ПОЛНОСТЬЮ ТЁМНЫЕ БЛОКИ КОДА */

[data-testid="stCodeBlock"],
[data-testid="stCodeBlock"] > div,
[data-testid="stCodeBlock"] pre,
[data-testid="stCodeBlock"] code,
[data-testid="stCodeBlock"] [data-testid="stCode"],
.stCodeBlock,
.stCodeBlock pre,
.stCodeBlock code {
    background: #080F1D !important;
    color: #E2E8F0 !important;
}

[data-testid="stCodeBlock"] {
    border: 1px solid #293650 !important;
    border-radius: 12px !important;
    overflow: hidden !important;
}

[data-testid="stCodeBlock"] button {
    background: #111D32 !important;
    color: #CBD5E1 !important;
    border: 1px solid #35425D !important;
    border-radius: 7px !important;
}

[data-testid="stCodeBlock"] button:hover {
    background: #263653 !important;
    color: white !important;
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
    transition: all 0.2s ease !important;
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
    transition: all 0.2s ease !important;
}

/* ЗЕЛЁНЫЙ LED ПРИ ВВЕДЁННОМ ТЕКСТЕ */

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

/* ПОДПИСИ */

.stCaption {
    color: #94A3B8 !important;
}

/* УБИРАЕМ ЛИШНИЕ РАЗДЕЛИТЕЛИ */

hr {
    display: none !important;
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


# БОКОВАЯ ПАНЕЛЬ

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

    # Карточки агентов
    for agent in AGENTS:
        if st.button(
            f"{agent['name']}\n{agent['role']}",
            key=f"select_{agent['key']}",
            use_container_width=True,
        ):
            st.session_state.agent_radio = agent["key"]
            st.rerun()

    picked_key = st.session_state.agent_radio

    st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        if st.button(
            "Очистить",
            key="clear_history",
            use_container_width=True,
        ):
            st.session_state.messages = []
            save_history([])
            st.rerun()

    with col2:
        if st.button(
            "Перезагрузка",
            key="reload_app",
            use_container_width=True,
        ):
            import agents
            import crew
            import manager

            importlib.reload(agents)
            importlib.reload(crew)
            importlib.reload(manager)

            st.rerun()


current_agent = KEY_TO_AGENT[picked_key]


# ПРИВЕТСТВЕННАЯ ОБЛАСТЬ

st.markdown(
    """
    <div class="welcome">
        <h1>Команда ИИ</h1>
        <p>Поставьте задачу — команда поможет воплотить её в жизнь.</p>
    </div>
    """,
    unsafe_allow_html=True,
)


# ИСТОРИЯ СООБЩЕНИЙ

for message in st.session_state.messages:

    if message["role"] == "user":
        avatar = "🙂"
    else:
        avatar = "🤖"

    with st.chat_message(message["role"], avatar=avatar):

        if message.get("role") == "assistant" and message.get("department"):
            st.caption(
                DEPT_LABELS.get(
                    message["department"],
                    message["department"],
                )
            )

        display_message(message["content"])


# ПОЛЕ ВВОДА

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
