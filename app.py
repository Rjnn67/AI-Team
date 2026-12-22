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

KEY_TO_AGENT = {a["key"]: a for a in AGENTS}
LABEL_TO_KEY = {a["label"]: a["key"] for a in [
    {"key": a["key"], "label": f"{a['icon']} {a['name']} — {a['role']}"} for a in AGENTS
]}
DEPT_TO_KEY = {"direct": "manager", "programmer": "dev", "designer": "design", "both": "manager"}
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

[data-testid="stSidebar"] {
    background: rgba(15, 23, 42, 0.94);
    border-right: 1px solid rgba(148, 163, 184, 0.16);
}

[data-testid="stSidebar"] div[role="radiogroup"] > label {
    padding: 10px 12px;
    border-radius: 10px;
    border: 1px solid rgba(148, 163, 184, 0.25);
    margin-bottom: 6px;
}

[data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked) {
    border-color: #22c55e;
    box-shadow: 0 0 0 1px #22c55e;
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
                st.code(match.group(2).rstrip("\n"), language=match.group(1) or "text", wrap_lines=False)
        elif part.strip():
            st.markdown(part)


with st.sidebar:
    st.markdown("### Наша команда")
    labels = [f"{a['icon']} {a['name']} — {a['role']}" for a in AGENTS]
    current_agent = KEY_TO_AGENT[st.session_state.active_agent]
    current_label = f"{current_agent['icon']} {current_agent['name']} — {current_agent['role']}"
    picked_label = st.radio(
        "Активный агент",
        labels,
        index=labels.index(current_label),
        label_visibility="collapsed",
    )
    st.session_state.active_agent = LABEL_TO_KEY[picked_label]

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

current_agent = KEY_TO_AGENT[st.session_state.active_agent]

st.title("🤖 AI Team")
st.caption(f"Активен: {current_agent['icon']} {current_agent['name']} — {current_agent['role']}")

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        if message.get("role") == "assistant" and message.get("department"):
            st.caption(DEPT_LABELS.get(message["department"], message["department"]))
        display_message(message["content"])

if prompt := st.chat_input(current_agent["placeholder"]):
    st.session_state.messages = append_message(st.session_state.messages, role="user", content=prompt, status="ok")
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
        st.session_state.messages, role="assistant", content=answer, department=department, status=status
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
