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
        "dept": "direct",
        "name": "Менеджер",
        "role": "управление",
        "icon": "👔",
        "color": "#A855F7",
        "placeholder": "Напиши менеджеру...",
    },
    {
        "key": "dev",
        "dept": "programmer",
        "name": "Программист",
        "role": "разработка",
        "icon": "💻",
        "color": "#3B82F6",
        "placeholder": "Поставь задачу программисту...",
    },
    {
        "key": "design",
        "dept": "designer",
        "name": "Дизайнер",
        "role": "визуальные решения",
        "icon": "🎨",
        "color": "#10B981",
        "placeholder": "Опиши задачу дизайнеру...",
    },
]

DEPT_TO_KEY = {
    "direct": "manager",
    "programmer": "dev",
    "designer": "design",
    "both": "manager",
}

DEPT_LABELS = {
    "direct": "👔 Менеджер",
    "programmer": "💻 Программист",
    "designer": "🎨 Дизайнер",
    "both": "👥 Команда",
}

if "messages" not in st.session_state:
    st.session_state.messages = load_history()

if "active_agent" not in st.session_state:
    st.session_state.active_agent = "manager"

st.markdown(
    """
<style>
.stApp {
    max-width: 1100px;
    margin: auto;
    background: radial-gradient(circle at 20% 0%, #162038 0%, #0F172A 55%, #0B1120 100%);
    color: #E2E8F0;
}

div[data-testid="stChatMessage"] {
    max-width: 100%;
}

div[data-testid="stChatInput"]:focus-within {
    border-color: #22c55e !important;
    box-shadow: 0 0 0 1px #22c55e !important;
}

div[data-testid="stChatInput"] textarea:focus {
    outline: none !important;
    box-shadow: none !important;
}

[data-testid="stSidebar"] {
    background: rgba(15, 23, 42, 0.94);
    border-right: 1px solid rgba(148, 163, 184, 0.16);
}

/* Цельная карточка-кнопка агента */
[data-testid="stSidebar"] .st-key-agent_manager button,
[data-testid="stSidebar"] .st-key-agent_dev button,
[data-testid="stSidebar"] .st-key-agent_design button {
    width: 100%;
    text-align: left !important;
    justify-content: flex-start !important;
    padding: 12px 14px !important;
    border-radius: 12px !important;
    background: rgba(30, 41, 59, 0.58) !important;
    border: 1px solid rgba(148, 163, 184, 0.18) !important;
    color: #F8FAFC !important;
    transition: border-color 0.2s ease, background 0.2s ease, transform 0.15s ease !important;
    position: relative;
}

[data-testid="stSidebar"] .st-key-agent_manager button:hover,
[data-testid="stSidebar"] .st-key-agent_dev button:hover,
[data-testid="stSidebar"] .st-key-agent_design button:hover {
    background: rgba(30, 41, 59, 0.88) !important;
    border-color: rgba(148, 163, 184, 0.42) !important;
}

[data-testid="stSidebar"] .st-key-agent_manager button > div,
[data-testid="stSidebar"] .st-key-agent_dev button > div,
[data-testid="stSidebar"] .st-key-agent_design button > div {
    width: 100%;
    display: flex;
    align-items: center;
    justify-content: space-between;
}

/* Точка-индикатор в правом краю кнопки */
[data-testid="stSidebar"] .st-key-agent_manager button::after,
[data-testid="stSidebar"] .st-key-agent_dev button::after,
[data-testid="stSidebar"] .st-key-agent_design button::after {
    content: "";
    position: absolute;
    right: 14px;
    top: 50%;
    transform: translateY(-50%);
    width: 10px;
    height: 10px;
    border-radius: 999px;
    background: #475569;
    opacity: 0.65;
    transition: all 0.25s ease;
}

/* Активные состояния по цветам ролей */
[data-testid="stSidebar"] .st-key-agent_manager.is-active button {
    background: rgba(88, 28, 135, 0.26) !important;
    border-color: #A855F7 !important;
}
[data-testid="stSidebar"] .st-key-agent_manager.is-active button::after {
    background: #A855F7;
    opacity: 1;
    box-shadow: 0 0 8px #A855F7, 0 0 18px #A855F7;
    animation: squad-pulse 2.2s ease-in-out infinite;
}

[data-testid="stSidebar"] .st-key-agent_dev.is-active button {
    background: rgba(30, 64, 175, 0.28) !important;
    border-color: #3B82F6 !important;
}
[data-testid="stSidebar"] .st-key-agent_dev.is-active button::after {
    background: #3B82F6;
    opacity: 1;
    box-shadow: 0 0 8px #3B82F6, 0 0 18px #3B82F6;
    animation: squad-pulse 2.2s ease-in-out infinite;
}

[data-testid="stSidebar"] .st-key-agent_design.is-active button {
    background: rgba(6, 95, 70, 0.28) !important;
    border-color: #10B981 !important;
}
[data-testid="stSidebar"] .st-key-agent_design.is-active button::after {
    background: #10B981;
    opacity: 1;
    box-shadow: 0 0 8px #10B981, 0 0 18px #10B981;
    animation: squad-pulse 2.2s ease-in-out infinite;
}

@keyframes squad-pulse {
    0%, 100% { transform: translateY(-50%) scale(1); opacity: 1; }
    50% { transform: translateY(-50%) scale(1.28); opacity: 0.65; }
}

@media (prefers-reduced-motion: reduce) {
    [data-testid="stSidebar"] [class*="st-key-agent_"].is-active button::after {
        animation: none;
    }
}
</style>
""",
    unsafe_allow_html=True,
)


def display_message(content: str):
    parts = re.split(r"(```[\w+-]*\n.*?```)", content, flags=re.S)

    for part in parts:
        if part.startswith("```") and part.endswith("```"):
            match = re.match(r"```([\w+-]*)\n(.*?)```", part, re.S)
            if match:
                language = match.group(1) or "text"
                code = match.group(2).rstrip("\n")
                st.code(code, language=language, wrap_lines=False)
        elif part.strip():
            st.markdown(part)


with st.sidebar:
    st.markdown("### Наша команда")

    active_key = st.session_state.active_agent
    # Подсветка активного блока через класс на обёртке кнопки (в старых/новых версиях Streamlit fallback на :focus)
    st.markdown(
        f"""
        <script>
        (function() {{
            const keys = ["agent_manager", "agent_dev", "agent_design"];
            const active = "agent_{active_key}";
            const root = window.parent.document;
            keys.forEach(k => {{
                root.querySelectorAll(".st-key-" + k).forEach(el => {{
                    el.classList.toggle("is-active", k === active);
                }});
            }});
        }})();
        </script>
        """,
        unsafe_allow_html=True,
    )

    for agent in AGENTS:
        label = f"{agent['icon']}  {agent['name']}  ·  {agent['role']}"
        if st.button(
            label,
            key=f"agent_{agent['key']}",
            use_container_width=True,
        ):
            st.session_state.active_agent = agent["key"]
            st.rerun()

    st.markdown("<div style='height: 6px;'></div>", unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    if col1.button("Очистить", use_container_width=True):
        st.session_state.messages = []
        save_history([])
        st.rerun()

    if col2.button("Релоад", use_container_width=True):
        import agents
        import crew
        import manager

        importlib.reload(agents)
        importlib.reload(crew)
        importlib.reload(manager)
        st.rerun()

current_agent = next(a for a in AGENTS if a["key"] == st.session_state.active_agent)

st.title("🤖 AI Team")
st.caption("Единый центр управления интеллектуальной командой")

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
        with st.spinner(f"{current_agent['name']} думает..."):
            try:
                import manager

                answer, department = manager.ask_manager_with_meta(st.session_state.messages)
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
    st.session_state.active_agent = DEPT_TO_KEY.get(department, "manager")
    st.rerun()

counts = {}
for msg in st.session_state.messages:
    if msg.get("role") == "assistant":
        dept = msg.get("department") or "direct"
        counts[dept] = counts.get(dept, 0) + 1

if counts:
    st.sidebar.divider()
    for dept, label in DEPT_LABELS.items():
        if counts.get(dept):
            st.sidebar.caption(f"{label}: {counts[dept]}")
