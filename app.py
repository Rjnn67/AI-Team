import re
import importlib
import streamlit as st
from storage import load_history, save_history, append_message


st.set_page_config(
    page_title="AI Team",
    page_icon="🤖",
    layout="wide",
)

st.markdown(
    """
<style>
.stApp {
    max-width: 1100px;
    margin: auto;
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

div[data-testid="stButton"] button:focus {
    border-color: #22c55e !important;
    color: #22c55e !important;
    box-shadow: 0 0 0 1px #22c55e !important;
}
</style>
""",
    unsafe_allow_html=True,
)

st.title("🤖 AI Team")
st.caption("Единый центр управления интеллектуальной командой")

st.sidebar.title("Наша команда")
st.sidebar.write("👔 Менеджер — управление")
st.sidebar.write("💻 Программист — разработка")
st.sidebar.write("🎨 Дизайнер — визуальные решения")

if "messages" not in st.session_state:
    st.session_state.messages = load_history()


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


col1, col2 = st.sidebar.columns(2)
if col1.button("Очистить"):
    st.session_state.messages = []
    save_history([])
    st.rerun()

if col2.button("Релоад"):
    import agents
    import crew
    import manager

    importlib.reload(agents)
    importlib.reload(crew)
    importlib.reload(manager)
    st.rerun()

DEPT_LABELS = {
    "direct": "👔 Менеджер",
    "programmer": "💻 Программист",
    "designer": "🎨 Дизайнер",
    "both": "👥 Команда",
}

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        if message.get("role") == "assistant" and message.get("department"):
            st.caption(DEPT_LABELS.get(message["department"], message["department"]))
        display_message(message["content"])


if prompt := st.chat_input("Напиши менеджеру..."):
    st.session_state.messages = append_message(
        st.session_state.messages,
        role="user",
        content=prompt,
        status="ok",
    )

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Менеджер думает..."):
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
import streamlit as st

st.set_page_config(page_title="Команда ИИ", page_icon="🤖", layout="wide")

if "active_agent" not in st.session_state:
    st.session_state.active_agent = "manager"

AGENTS = [
    {
        "key": "manager",
        "name": "Менеджер",
        "role": "управление",
        "icon": "👔",
        "color": "#A855F7",  # фиолетовый
        "placeholder": "Напиши менеджеру...",
    },
    {
        "key": "dev",
        "name": "Программист",
        "role": "разработка",
        "icon": "💻",
        "color": "#3B82F6",  # синий
        "placeholder": "Поставь задачу программисту...",
    },
    {
        "key": "design",
        "name": "Дизайнер",
        "role": "визуальные решения",
        "icon": "🎨",
        "color": "#10B981",  # изумрудный
        "placeholder": "Опиши задачу дизайнеру...",
    },
]

st.markdown("""
<style>
.stApp {
    background: radial-gradient(circle at 20% 0%, #162038 0%, #0F172A 55%, #0B1120 100%);
    color: #E2E8F0;
}

[data-testid="stSidebar"] {
    background: rgba(15, 23, 42, 0.92);
    border-right: 1px solid rgba(148, 163, 184, 0.16);
}

.squad-card {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    padding: 11px 13px;
    margin-bottom: 8px;
    border-radius: 12px;
    background: rgba(30, 41, 59, 0.55);
    border: 1px solid rgba(148, 163, 184, 0.16);
    transition: border-color 0.2s ease, background 0.2s ease;
}

.squad-card-left {
    display: flex;
    align-items: center;
    gap: 10px;
    min-width: 0;
}

.squad-title {
    font-size: 0.92rem;
    font-weight: 600;
    color: #F8FAFC;
    line-height: 1.2;
}

.squad-role {
    font-size: 0.78rem;
    color: #94A3B8;
    line-height: 1.25;
}

.squad-dot {
    width: 10px;
    height: 10px;
    border-radius: 999px;
    flex-shrink: 0;
    background: #475569;
    opacity: 0.55;
    transition: all 0.25s ease;
}

.squad-card.is-active {
    background: rgba(30, 41, 59, 0.9);
    border-color: var(--agent-color);
}

.squad-card.is-active .squad-dot {
    background: var(--agent-color);
    opacity: 1;
    box-shadow: 0 0 8px var(--agent-color), 0 0 18px var(--agent-color);
    animation: gentle-pulse 2.4s ease-in-out infinite;
}

@keyframes gentle-pulse {
    0%, 100% { transform: scale(1); opacity: 0.95; }
    50% { transform: scale(1.22); opacity: 0.65; }
}

@media (prefers-reduced-motion: reduce) {
    .squad-card.is-active .squad-dot { animation: none; }
}
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("### Наша команда")
    for agent in AGENTS:
        is_active = st.session_state.active_agent == agent["key"]
        active_cls = "is-active" if is_active else ""
        st.markdown(
            f"""
            <div class="squad-card {active_cls}" style="--agent-color: {agent['color']};">
                <div class="squad-card-left">
                    <span>{agent['icon']}</span>
                    <div>
                        <div class="squad-title">{agent['name']}</div>
                        <div class="squad-role">{agent['role']}</div>
                    </div>
                </div>
                <span class="squad-dot"></span>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button(f"Выбрать: {agent['name']}", key=f"select_{agent['key']}", use_container_width=True):
            st.session_state.active_agent = agent["key"]
            st.rerun()

    col1, col2 = st.columns(2)
    with col1:
        clear_clicked = st.button("Очистить", use_container_width=True)
    with col2:
        reload_clicked = st.button("Релоад", use_container_width=True)
