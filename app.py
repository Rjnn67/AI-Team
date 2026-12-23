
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
.stApp {
    background: #0B1020;
    color: #E5E7EB;
}
header[data-testid="stHeader"] {
    background: transparent;
}
.block-container {
    max-width: 1250px;
    padding-top: 2rem;
}
[data-testid="stSidebar"] {
    background: #10172A;
    border-right: 1px solid #25304A;
}
[data-testid="stSidebar"] > div {
    padding-top: 2rem;
}
.agent-card {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 14px;
    margin: 8px 0;
    background: #151F35;
    border: 1px solid #293650;
    border-radius: 12px;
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
.welcome {
    text-align: center;
    padding: 100px 20px 70px;
}
.welcome h1 {
    font-size: 42px;
    color: #F8FAFC;
    font-weight: 700;
}
.welcome p {
    color: #94A3B8;
    font-size: 16px;
}
.stChatMessage {
    background: #151F35;
    border: 1px solid #293650;
    border-radius: 14px;
}
.stChatInput textarea {
    background: #151F35;
}
div[data-testid="stChatInput"] {
    border-color: #35425D;
}
</style>
""", unsafe_allow_html=True)


def render_agents():
    for agent in AGENTS:
        active = agent["key"] in st.session_state.active_agents
        dot_class = "agent-dot active" if active else "agent-dot"
        glow = agent["color"] if active else "#475569"

        st.markdown(
            f"""
            <div class="agent-card">
                <div class="{dot_class}"
                     style="background:{glow}; color:{glow};"></div>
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
    st.markdown("## AI TEAM")
    st.caption("Ваша команда искусственного интеллекта")
    st.divider()

    st.markdown("### Команда")
    render_agents()

    st.divider()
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

    if col2.button("Релоад", use_container_width=True):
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
            st.caption(DEPT_LABELS.get(message["department"], message["department"]))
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
