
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
    {"key": "manager", "name": "Менеджер", "role": "Управление", "color": "#A855F7", "placeholder": "Напиши менеджеру..."},
    {"key": "dev", "name": "Программист", "role": "Разработка", "color": "#3B82F6", "placeholder": "Поставь задачу программисту..."},
    {"key": "design", "name": "Дизайнер", "role": "Визуальные решения", "color": "#10B981", "placeholder": "Опиши задачу дизайнеру..."},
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

/* БОКОВАЯ ПАНЕЛЬ */

[data-testid="stSidebar"] {
    background: #10172A !important;
    border-right: 1px solid #293650;
}

[data-testid="stSidebar"] > div {
    background: #10172A !important;
}

[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #F8FAFC !important;
}

/* КАРТОЧКИ АГЕНТОВ */

.agent-card {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 15px;
    margin: 9px 0;
    background: #151F35;
    border: 1px solid #293650;
    border-radius: 13px;
    transition: border-color 0.2s ease;
}

.agent-dot {
    width: 9px;
    height: 9px;
    border-radius: 50%;
    flex-shrink: 0;
}

.agent-dot.active {
    box-shadow: 0 0 12px currentColor;
}

.agent-name {
    font-size: 14px;
    font-weight: 600;
    color: #F1F5F9;
}

.agent-role {
    font-size: 12px;
    color: #94A3B8;
    margin-top: 3px;
}

/* ПРИВЕТСТВЕННАЯ ОБЛАСТЬ */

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
    margin-bottom: 14px;
}

[data-testid="stChatMessage"] p {
    color: #E2E8F0 !important;
}

/* БЛОКИ КОДА */

[data-testid="stCodeBlock"],
[data-testid="stCodeBlock"] > div,
[data-testid="stCodeBlock"] pre,
.stCodeBlock,
.stCodeBlock pre {
    background: #0E1729 !important;
    color: #E2E8F0 !important;
    border-radius: 10px !important;
}

[data-testid="stCodeBlock"] {
    border: 1px solid #293650 !important;
    overflow: hidden;
}

/* НИЖНЯЯ ПАНЕЛЬ */

[data-testid="stBottom"],
[data-testid="stBottom"] > div {
    background: #0B1020 !important;
}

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
    caret-color: #A855F7 !important;
}

[data-testid="stChatInput"] textarea::placeholder {
    color: #94A3B8 !important;
}

[data-testid="stChatInput"] button {
    background: #293650 !important;
    color: #E2E8F0 !important;
    border: none !important;
    border-radius: 9px !important;
}

/* ВСЕ КНОПКИ */

.stButton > button {
    background: #1B2942 !important;
    color: #E2E8F0 !important;
    border: 1px solid #35425D !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    transition: all 0.2s ease;
}

.stButton > button:hover {
    background: #263653 !important;
    border-color: #64748B !important;
    color: #FFFFFF !important;
}

.stButton > button:active {
    background: #334766 !important;
}

/* ПЕРЕКЛЮЧАТЕЛЬ АГЕНТОВ */

[data-testid="stSidebar"] [role="radiogroup"] label {
    background: #151F35 !important;
    border: 1px solid #293650 !important;
    border-radius: 9px !important;
    padding: 10px !important;
    color: #E2E8F0 !important;
}

[data-testid="stSidebar"] [role="radiogroup"] label:hover {
    border-color: #64748B !important;
}

/* РАЗДЕЛИТЕЛИ И ПОДПИСИ */

hr {
    border-color: #293650 !important;
}

.stCaption {
    color: #94A3B8 !important;
}

[data-testid="stMarkdownContainer"] {
    color: #E2E8F0;
}

/* УБИРАЕМ ЛИШНИЙ СВЕТЛЫЙ ФОН */

[data-testid="stVerticalBlock"],
[data-testid="stHorizontalBlock"] {
    background-color: transparent;
}


/* БЛОКИ КОДА */

[data-testid="stCodeBlock"],
[data-testid="stCode"],
.stCodeBlock,
.stCodeBlock pre,
.stCodeBlock code,
[data-testid="stCodeBlock"] pre,
[data-testid="stCodeBlock"] code {
    background: #0E1729 !important;
    color: #E2E8F0 !important;
}

[data-testid="stCodeBlock"] {
    border: 1px solid #35425D !important;
    border-radius: 12px !important;
    overflow: hidden;
}

[data-testid="stCodeBlock"] button {
    background: #1B2942 !important;
    color: #E2E8F0 !important;
    border-color: #35425D !important;
}

[data-testid="stCodeBlock"] button:hover {
    background: #293650 !important;
}


/* ЛОГОТИП */

.brand {
    display: flex;
    align-items: center;
    gap: 10px;
    margin: 0 0 28px 0;
}

.brand-icon {
    width: 30px;
    height: 30px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 21px;
    background: #1B2942;
    border-radius: 9px;
}

.brand-title {
    color: #F8FAFC;
    font-size: 19px;
    font-weight: 800;
    letter-spacing: 1px;
}

/* ОТСТУП ПАНЕЛИ */

[data-testid="stSidebar"] > div:first-child {
    padding: 28px 18px !important;
}

/* КАРТОЧКИ АГЕНТОВ */

.agent-card {
    background: #151F35;
    border: 1px solid #293650;
    border-radius: 12px;
    padding: 15px;
    margin: 10px 0;
}

/* УБИРАЕМ ЛИШНИЕ ПОДПИСИ */

[data-testid="stSidebar"] .stCaption {
    display: none;
}

/* КНОПКА ОЧИСТКИ */

[data-testid="stSidebar"] [data-testid="stHorizontalBlock"] > div:first-child button {
    background: #7F1D2D !important;
    color: #FFFFFF !important;
    border: 1px solid #DC3545 !important;
}

/* КНОПКА ПЕРЕЗАГРУЗКИ */

[data-testid="stSidebar"] [data-testid="stHorizontalBlock"] > div:last-child button {
    background: #1D4ED8 !important;
    color: #FFFFFF !important;
    border: 1px solid #3B82F6 !important;
}

/* УБИРАЕМ ДЕКОРАТИВНЫЕ ПОЛОСЫ */

[data-testid="stSidebar"] hr {
    display: none;
}

</style>
""", unsafe_allow_html=True)



def render_agents():
    for agent in AGENTS:
        active = agent["key"] in st.session_state.active_agents
        selected = agent["key"] == st.session_state.agent_radio

        color = agent["color"] if (active or selected) else "#475569"
        dot_class = "agent-dot active" if active else "agent-dot"

        st.markdown(
            f"""
            <div class="agent-card">
                <div class="{dot_class}"
                     style="background:{color}; color:{color};"></div>
                <div>
                    <div class="agent-name">{agent['name']}</div>
                    <div class="agent-role">{agent['role']}</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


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
    render_agents()

    st.markdown("### Выбрать агента")

    picked_key = st.radio(
        "Активный агент",
        options=[a["key"] for a in AGENTS],
        format_func=lambda key: KEY_TO_AGENT[key]["name"],
        key="agent_radio",
        label_visibility="collapsed",
    )

    col1, col2 = st.columns(2)

    if col1.button("Очистить", use_container_width=True):
        st.session_state.messages = []
        save_history([])
        st.rerun()

    if col2.button("Перезагрузка", use_container_width=True):
        import agents, crew, manager
        importlib.reload(agents)
        importlib.reload(crew)
        importlib.reload(manager)
        st.rerun()



current_agent = KEY_TO_AGENT[picked_key]

st.markdown(
    """
    <div class="welcome">
        <h1>Команда ИИ</h1>
        <p>Поставьте задачу — команда поможет воплотить её в жизнь.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        if message.get("role") == "assistant" and message.get("department"):
            st.caption(
                DEPT_LABELS.get(
                    message["department"],
                    message["department"]
                )
            )

        display_message(message["content"])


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
