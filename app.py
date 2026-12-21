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
