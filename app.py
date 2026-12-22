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
DEPT_LABELS = {
    "direct": "👔 Менеджер",
    "programmer": "💻 Программист",
    "designer": "🎨 Дизайнер",
    "both": "👥 Команда",
}

if "messages" not in st.session_state:
    st.session_state.messages = load_history()

if "agent_radio" not in st.session_state:
    st.session_state.agent_radio = "manager"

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
    background: rgba(15, 23, 42, 0.96);
    border-right: 1px solid rgba(148, 163, 184, 0.16);
}

[data-testid="stSidebar"] div[role="radiogroup"] {
    display: flex;
    flex-direction: column;
    gap: 8px;
}

[data-testid="stSidebar"] div[role="radiogroup"] > label {
    position: relative;
    display: flex;
    align-items: center;
    padding: 12px 36px 12px 14px;
    border-radius: 12px;
    background: rgba(30, 41, 59, 0.62);
    border: 1px solid rgba(148, 163, 184, 0.2);
    cursor: pointer;
    transition: border-color 0.2s ease, background 0.2s ease;
}

[data-testid="stSidebar"] div[role="radiogroup"] > label > div:first-child {
    display: none;
}

[data-testid="stSidebar"] div[role="radiogroup"] > label::after {
    content: "";
    position: absolute;
