import importlib
import re
from pathlib import Path

import streamlit as st

from storage import append_message, load_history, save_history


# ============================================================
# PAGE
# ============================================================
st.set_page_config(
    page_title="AI Team",
    page_icon="R",
    layout="wide",
    initial_sidebar_state="expanded",
)

AGENTS = [
    {
        "key": "manager",
        "name": "Менеджер",
        "role": "Управление",
        "placeholder": "Напиши менеджеру...",
    },
    {
        "key": "dev",
        "name": "Программист",
        "role": "Разработка",
        "placeholder": "Поставь задачу программисту...",
    },
    {
        "key": "design",
        "name": "Дизайнер",
        "role": "Визуальные решения",
        "placeholder": "Опиши задачу дизайнеру...",
    },
]
KEY_TO_AGENT = {agent["key"]: agent for agent in AGENTS}
DEPT_LABELS = {
    "direct": "Менеджер",
    "programmer": "Программист",
    "designer": "Дизайнер",
    "both": "Команда",
}

if "messages" not in st.session_state:
    st.session_state.messages = load_history()
if "selected_agent" not in st.session_state:
    st.session_state.selected_agent = "manager"
if "sidebar_collapsed" not in st.session_state:
    st.session_state.sidebar_collapsed = False
if "history_open" not in st.session_state:
    st.session_state.history_open = False
if "last_department" not in st.session_state:
    st.session_state.last_department = "direct"


# ============================================================
# CSS — только оформление, без вмешательства в логику агентов
# ============================================================
sidebar_css = """
section[data-testid="stSidebar"] {
    background: transparent !important;
    min-width: 318px !important;
    max-width: 318px !important;
    padding: 0 !important;
}
"""
if st.session_state.sidebar_collapsed:
    sidebar_css = """
    section[data-testid="stSidebar"] { display: none !important; }
    """

selected_agent_css = f"""
.st-key-agent_{st.session_state.selected_agent} button {{
    background: linear-gradient(120deg, #263d62 0%, #1b2d49 58%, #19253a 100%) !important;
    border-color: #78b9ff !important;
    box-shadow: 0 0 0 1px rgba(120,185,255,.25),
                0 7px 18px rgba(33,105,180,.20),
                inset 0 1px 0 rgba(255,255,255,.10) !important;
}}
"""

st.markdown(
f"""
<style>
:root {{
    --ink: #090f1b;
    --ink-blue: #101c2d;
    --panel: #142238;
    --panel-light: #1a2c45;
    --line: #304765;
    --text: #edf4ff;
    --muted: #9aacc5;
    --blue: #70b8ff;
    --cyan: #61d5d0;
    --violet: #a995ff;
    --rose: #ff8195;
}}

.stApp {{
    background:
      radial-gradient(ellipse at 52% 4%, rgba(49,105,160,.25), transparent 34%),
      radial-gradient(ellipse at 92% 72%, rgba(73,61,132,.13), transparent 30%),
      radial-gradient(ellipse at 8% 88%, rgba(35,119,126,.10), transparent 27%),
      linear-gradient(135deg, #080e19 0%, #0c1727 48%, #0a1220 100%) !important;
    color: var(--text) !important;
}}
html, body, [class*="css"] {{ color: var(--text); }}
header[data-testid="stHeader"] {{ background: transparent !important; }}
[data-testid="stToolbar"] {{ right: 1.2rem; }}

.main .block-container {{
    max-width: 1450px !important;
    padding: 26px 48px 42px !important;
}}

/* Floating sidebar: visible breathing room on every side */
{sidebar_css}
section[data-testid="stSidebar"] > div {{
    background: transparent !important;
}}
[data-testid="stSidebarContent"] {{
    padding: 0 7px !important;
}}
.st-key-sidebar_panel {{
    width: calc(100% - 26px);
    margin: 24px auto 24px !important;
    padding: 19px 16px 16px !important;
    background:
      radial-gradient(circle at 12% 0%, rgba(91,143,205,.16), transparent 42%),
      linear-gradient(155deg, #172941 0%, #111e31 58%, #101a2a 100%) !important;
    border: 1px solid #344d6c !important;
    border-radius: 22px !important;
    box-shadow: 0 18px 42px rgba(0,0,0,.34),
                inset 0 1px 0 rgba(255,255,255,.07) !important;
}}
.st-key-sidebar_panel [data-testid="stVerticalBlock"] {{
    gap: .48rem !important;
}}

/* Brand mark — custom abstract team symbol, no letterform */
.brand-row {{
    display:flex; align-items:center; justify-content:center; gap:11px;
    margin: 1px 0 18px; padding: 1px 0 16px;
    border-bottom: 1px solid rgba(128,157,193,.20);
}}
.brand-mark {{
    width:43px; height:43px; display:flex; align-items:center; justify-content:center;
    border-radius:14px; overflow:hidden;
    background:linear-gradient(145deg,#315b83 0%,#1c3452 55%,#17253a 100%);
    border:1px solid #6a9ac7;
    box-shadow:0 7px 17px rgba(0,0,0,.28), 0 0 18px rgba(86,164,225,.18),
               inset 0 1px 0 rgba(255,255,255,.22);
}}
.brand-mark svg {{ width:29px; height:29px; display:block; }}
.brand-name {{
    font-size:18px; font-weight:800; letter-spacing:1.1px;
    color:#f0f6ff; text-transform:uppercase;
}}

/* Team heading */
.team-heading {{
    color:#dce9f8; font-size:13px; font-weight:750;
    letter-spacing:.7px; text-transform:uppercase;
    margin: 3px 2px 5px;
}}

/* Agent cards */
.st-key-agent_manager, .st-key-agent_dev, .st-key-agent_design {{
    margin: 3px 0 !important;
}}
.st-key-agent_manager button,
.st-key-agent_dev button,
.st-key-agent_design button {{
    width:100%; min-height:51px !important; height:auto !important;
    display:flex; justify-content:flex-start; text-align:left;
    white-space:pre-line; line-height:1.32;
    padding:9px 13px !important;
    border-radius:13px !important;
    color:#e9f2ff !important;
    background:linear-gradient(125deg,#1b2c43,#152237 68%,#132034) !important;
    border:1px solid #344963 !important;
    box-shadow:0 3px 0 #080f1a, 0 6px 13px rgba(0,0,0,.20),
               inset 0 1px 0 rgba(255,255,255,.055) !important;
    font-size:13px !important; font-weight:650 !important;
    transition:transform .18s ease, border-color .18s ease, box-shadow .18s ease !important;
}}
.st-key-agent_manager button:hover,
.st-key-agent_dev button:hover,
.st-key-agent_design button:hover {{
    transform:translateY(-2px);
    border-color:#6ca8df !important;
    box-shadow:0 5px 0 #080f1a, 0 10px 18px rgba(0,0,0,.25),
               0 0 15px rgba(87,158,220,.13) !important;
}}
{selected_agent_css}

/* Status — subtle, no decorative divider clutter */
.team-status {{
    display:flex; align-items:center; gap:9px;
    margin: 10px 1px 5px; padding: 9px 3px 8px;
    color:#c4d4e8; font-size:12px; font-weight:600;
}}
.heartbeat {{ width:43px; height:19px; flex:0 0 43px; overflow:visible; }}
.heartbeat polyline {{
    fill:none; stroke:#70c4ff; stroke-width:2.2; stroke-linecap:round;
    stroke-linejoin:round; stroke-dasharray:90;
    animation:pulseTrace 2s linear infinite;
    filter:drop-shadow(0 0 4px rgba(112,196,255,.55));
}}
@keyframes pulseTrace {{
    0% {{ stroke-dashoffset:90; opacity:.5; }}
    45% {{ opacity:1; }}
    100% {{ stroke-dashoffset:0; opacity:.7; }}
}}
.team-dot {{ width:7px; height:7px; border-radius:50%; margin-left:auto; background:#64758d; }}
.team-dot.ok {{ background:#63d5a6; box-shadow:0 0 9px rgba(99,213,166,.65); }}

/* Compact action buttons with distinct accents */
.st-key-reload_app button, .st-key-clear_history button {{
    min-height:36px !important; height:36px !important;
    width:38px !important; min-width:38px !important;
    padding:0 !important; border-radius:12px !important;
    font-size:18px !important; font-weight:700 !important;
    transition:all .18s ease !important;
}}
.st-key-reload_app button {{
    color:#8ed4ff !important;
    background:linear-gradient(145deg,#1c5270,#15364f) !important;
    border:1px solid #438bb0 !important;
    box-shadow:0 3px 0 #0a1b29, 0 6px 12px rgba(0,0,0,.22) !important;
}}
.st-key-clear_history button {{
    color:#ffb0bd !important;
    background:linear-gradient(145deg,#71394a,#482b3b) !important;
    border:1px solid #a85c70 !important;
    box-shadow:0 3px 0 #21121b, 0 6px 12px rgba(0,0,0,.22) !important;
}}
.st-key-reload_app button:hover, .st-key-clear_history button:hover {{
    transform:translateY(-2px); filter:brightness(1.12);
}}

/* Centered page title and independent round history control */
.top-row {{ min-height:56px; margin:0 0 20px; }}
.main-brand {{
    text-align:center; font-size:27px; line-height:1.25;
    font-weight:820; letter-spacing:2.4px; color:#f0f6ff;
    padding:8px 0 7px;
    text-shadow:0 3px 22px rgba(96,164,226,.22);
}}
.st-key-history_button button,
.st-key-expand_sidebar button {{
    width:39px !important; min-width:39px !important;
    height:39px !important; min-height:39px !important;
    padding:0 !important; border-radius:50% !important;
    color:#d7ebff !important; font-size:17px !important;
    background:linear-gradient(145deg,#2a4968,#17283d 76%) !important;
    border:1px solid #5c83a8 !important;
    box-shadow:0 4px 0 #09121e, 0 7px 14px rgba(0,0,0,.26),
               inset 0 1px 0 rgba(255,255,255,.17) !important;
}}
.st-key-history_button button:hover,
.st-key-expand_sidebar button:hover {{
    border-color:#9bcfff !important; transform:translateY(-2px);
    box-shadow:0 5px 0 #09121e, 0 9px 17px rgba(0,0,0,.3),
               0 0 15px rgba(96,174,237,.2) !important;
}}

/* Empty state: understated, without a second logo or tiny tagline */
.welcome {{
    text-align:center; padding:76px 18px 64px; margin:0 auto 18px;
}}
.welcome h1 {{
    color:#eaf3ff; font-size:28px; font-weight:700; letter-spacing:.2px;
    margin:0 0 8px;
}}
.welcome p {{ color:#9eb2ca; font-size:14px; margin:0; }}

/* Conversation surfaces: separate tones for user and AI */
[data-testid="stChatMessage"] {{
    background:linear-gradient(145deg,rgba(25,43,66,.92),rgba(16,29,46,.94)) !important;
    border:1px solid #334c69 !important; border-radius:17px !important;
    padding:14px 17px !important; margin:0 0 13px !important;
    box-shadow:0 7px 19px rgba(0,0,0,.16), inset 0 1px 0 rgba(255,255,255,.035) !important;
}}
[class*="st-key-message_user_"] {{
    background:linear-gradient(135deg,rgba(34,69,101,.94),rgba(22,43,67,.97)) !important;
    border:1px solid #4b789f !important; border-radius:16px !important;
    padding:12px 15px !important; box-shadow:0 7px 18px rgba(0,0,0,.18) !important;
}}
[class*="st-key-message_assistant_"] {{
    background:linear-gradient(135deg,rgba(26,39,59,.97),rgba(17,29,46,.98)) !important;
    border:1px solid #344a64 !important; border-radius:16px !important;
    padding:12px 15px !important; box-shadow:0 7px 18px rgba(0,0,0,.16) !important;
}}
[data-testid="stChatMessage"] p,
[class*="st-key-message_user_"] p,
[class*="st-key-message_assistant_"] p {{ color:#eaf2fc !important; }}
[data-testid="stCodeBlock"], [data-testid="stCodeBlock"] pre,
[data-testid="stCodeBlock"] code {{
    background:#0a1422 !important; color:#dcecff !important;
}}
[data-testid="stCodeBlock"] {{
    border:1px solid #35516f !important; border-radius:12px !important;
}}

/* Composer */
.composer-help {{ color:#8fa8c4; font-size:12px; padding:0 4px 7px; }}
.st-key-message_form {{
    padding:7px 8px !important; border:1px solid #456789 !important;
    border-radius:19px !important;
    background:linear-gradient(120deg,#1b304b,#14253b 62%,#17243a) !important;
    box-shadow:0 6px 0 #09121d, 0 11px 25px rgba(0,0,0,.25),
               inset 0 1px 0 rgba(255,255,255,.07) !important;
}}
.st-key-message_form [data-testid="stTextInput"] input {{
    min-height:40px; border:0 !important; outline:0 !important;
    color:#f0f6ff !important; background:transparent !important;
    box-shadow:none !important; font-size:14px !important;
}}
.st-key-message_form [data-testid="stTextInput"] input::placeholder {{ color:#9bb0c9 !important; }}
.st-key-message_form [data-testid="stTextInput"] label {{ display:none !important; }}
.st-key-message_form [data-testid="stFormSubmitButton"] button {{
    width:39px !important; min-width:39px !important;
    height:39px !important; min-height:39px !important;
    padding:0 !important; border-radius:50% !important;
    color:#fff !important; font-size:21px !important;
    border:1px solid #8cc7ff !important;
    background:linear-gradient(145deg,#68b8f5,#27618f) !important;
    box-shadow:0 4px 0 #102b49, 0 7px 13px rgba(0,0,0,.3),
               inset 0 1px 0 rgba(255,255,255,.24) !important;
}}
.st-key-add_files_popover button {{
    width:39px !important; min-width:39px !important;
    height:39px !important; min-height:39px !important;
    padding:0 !important; border-radius:50% !important;
    color:#d9efff !important; font-size:21px !important;
    background:linear-gradient(145deg,#28516d,#172c43) !important;
    border:1px solid #5a8cab !important;
    box-shadow:0 4px 0 #09121d, 0 7px 13px rgba(0,0,0,.25) !important;
}}
[data-testid="stPopoverBody"] {{
    background:#142238 !important; border:1px solid #3b5878 !important;
    border-radius:15px !important;
}}
.stCaption {{ color:#9aadc5 !important; }}
.stButton > button:focus {{ outline:none !important; }}

@media (max-width: 900px) {{
    .main .block-container {{ padding:18px 16px 26px !important; }}
    section[data-testid="stSidebar"] {{ min-width:285px !important; max-width:285px !important; }}
    .welcome {{ padding:48px 10px 40px; }}
    .welcome h1 {{ font-size:23px; }}
}}
</style>
""", unsafe_allow_html=True)

# ============================================================
# HELPERS
# ============================================================
def display_message(content: str) -> None:
    """Render markdown and fenced code blocks without losing code formatting."""
    parts = re.split(r"(```[\w+-]*\n.*?```)", str(content), flags=re.S)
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


def add_to_history(role: str, content: str, **metadata) -> None:
    st.session_state.messages = append_message(
        st.session_state.messages,
        role=role,
        content=content,
        **metadata,
    )
    save_history(st.session_state.messages)


def read_text_attachment(uploaded_file) -> str:
    """Read only common text/code formats; other formats are not falsely treated as parsed."""
    suffix = Path(uploaded_file.name).suffix.lower()
    text_extensions = {
        ".txt", ".md", ".py", ".js", ".ts", ".jsx", ".tsx", ".html",
        ".css", ".json", ".csv", ".xml", ".yaml", ".yml", ".sql", ".log",
    }
    if suffix not in text_extensions:
        return f"[Прикреплён файл: {uploaded_file.name}. Содержимое этого формата автоматически не извлечено.]"
    try:
        raw = uploaded_file.getvalue()
        decoded = raw.decode("utf-8")
    except UnicodeDecodeError:
        decoded = raw.decode("utf-8", errors="replace")
    except Exception as error:
        return f"[Не удалось прочитать {uploaded_file.name}: {error}]"
    return f"\n\n--- Файл: {uploaded_file.name} ---\n{decoded[:30000]}\n--- Конец файла ---"


# ============================================================
# FLOATING SIDEBAR PANEL
# ============================================================
if not st.session_state.sidebar_collapsed:
    with st.sidebar:
        with st.container(key="sidebar_panel"):
            logo_col, title_col, collapse_col = st.columns([0.8, 2.1, 0.7], vertical_alignment="center")
            with logo_col:
                st.markdown(
                    '<div class="brand-mark">'
                    '<svg viewBox="0 0 40 40" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">'
                    '<defs><linearGradient id="markA" x1="0" y1="0" x2="1" y2="1">'
                    '<stop offset="0" stop-color="#9be5ff"/><stop offset="1" stop-color="#6d9dff"/>'
                    '</linearGradient><linearGradient id="markB" x1="0" y1="0" x2="1" y2="1">'
                    '<stop offset="0" stop-color="#c0adff"/><stop offset="1" stop-color="#7b83ed"/>'
                    '</linearGradient></defs>'
                    '<path d="M8 11 L20 5 L32 11 L32 27 L20 34 L8 27 Z" fill="none" stroke="#dcecff" stroke-opacity=".78" stroke-width="1.7"/>'
                    '<rect x="11" y="13" width="7" height="14" rx="3.5" fill="url(#markA)"/>'
                    '<rect x="21" y="9" width="7" height="18" rx="3.5" fill="url(#markB)"/>'
                    '<circle cx="20" cy="31" r="2.2" fill="#77d8d0"/>'
                    '</svg></div>',
                    unsafe_allow_html=True,
                )
            with title_col:
                st.markdown('<div class="brand-name">AI Team</div>', unsafe_allow_html=True)
            with collapse_col:
                if st.button("‹", key="collapse_sidebar", help="Свернуть панель"):
                    st.session_state.sidebar_collapsed = True
                    st.rerun()

            for agent in AGENTS:
                selected = st.session_state.selected_agent == agent["key"]
                marker = "●" if selected else "○"
                label = f"{agent['name']}   {marker}\n{agent['role']}"
                if st.button(
                    label,
                    key=f"agent_{agent['key']}",
                    use_container_width=True,
                ):
                    st.session_state.selected_agent = agent["key"]
                    st.rerun()

            all_team_active = st.session_state.last_department == "both"
            dot_class = "ok" if all_team_active else ""
            st.markdown(
                '<div class="team-status">'
                '<svg class="heartbeat" viewBox="0 0 100 32" aria-hidden="true">'
                '<polyline points="1,17 22,17 30,17 38,5 46,27 54,10 61,17 99,17" />'
                '</svg>'
                '<span>Команда в порядке</span>'
                f'<span class="team-dot {dot_class}"></span>'
                '</div>',
                unsafe_allow_html=True,
            )

            reload_col, clear_col = st.columns(2, gap="small")
            with reload_col:
                if st.button("⟳", key="reload_app", help="Перезагрузить систему", use_container_width=True):
                    try:
                        import agents
                        import crew
                        import manager
                        importlib.reload(agents)
                        importlib.reload(crew)
                        importlib.reload(manager)
                        st.success("Модули перезагружены")
                        st.rerun()
                    except Exception as error:
                        st.error(f"Ошибка перезагрузки: {type(error).__name__}: {error}")
            with clear_col:
                if st.button("⌫", key="clear_history", help="Очистить переписку", use_container_width=True):
                    st.session_state.messages = []
                    save_history([])
                    st.rerun()
else:
    # Sidebar is hidden; this compact control restores it.
    pass


# ============================================================
# MAIN HEADER: CENTERED TITLE + SEPARATE ROUND HISTORY BUTTON
# ============================================================
if st.session_state.sidebar_collapsed:
    expand_col, title_col, history_col = st.columns([0.8, 5, 0.8], vertical_alignment="center")
    with expand_col:
        if st.button("›", key="expand_sidebar", help="Развернуть панель"):
            st.session_state.sidebar_collapsed = False
            st.rerun()
else:
    spacer_col, title_col, history_col = st.columns([1, 5, 1], vertical_alignment="center")

with title_col:
    st.markdown('<div class="main-brand">AI TEAM</div>', unsafe_allow_html=True)
with history_col:
    with st.popover("◷", key="history_button", help="История переписки"):
        st.markdown("**История переписки**")
        if st.session_state.messages:
            for index, message in enumerate(st.session_state.messages, start=1):
                speaker = "Вы" if message.get("role") == "user" else "AI Team"
                preview = str(message.get("content", "")).strip().replace("\n", " ")
                if len(preview) > 105:
                    preview = preview[:102] + "..."
                st.caption(f"{index}. {speaker}")
                st.write(preview)
        else:
            st.caption("Сообщений пока нет.")


# ============================================================
# WELCOME / CHAT
# ============================================================
current_agent = KEY_TO_AGENT.get(
    st.session_state.selected_agent,
    AGENTS[0],
)

if not st.session_state.messages:
    st.markdown(
        '<div class="welcome">'
        
        '<h1>Привет! Твоя AI команда готова помочь</h1>'
        '<p>Поставь задачу менеджеру, программисту или дизайнеру.</p>'
        '</div>',
        unsafe_allow_html=True,
    )
else:
    st.markdown(
        f'<div style="text-align:center;margin:12px 0 22px;color:#9eafc7;font-size:13px;">Диалог: {current_agent["name"]}</div>',
        unsafe_allow_html=True,
    )

for message_index, message in enumerate(st.session_state.messages):
    role = message.get("role", "assistant")
    if role == "user":
        left_space, message_col = st.columns([3.2, 6.8], gap="small")
        with message_col:
            with st.container(key=f"message_user_{message_index}"):
                st.caption("Вы")
                display_message(message.get("content", ""))
    else:
        message_col, right_space = st.columns([6.8, 3.2], gap="small")
        with message_col:
            with st.container(key=f"message_assistant_{message_index}"):
                if message.get("department"):
                    st.caption(DEPT_LABELS.get(message["department"], message["department"]))
                else:
                    st.caption("AI Team")
                display_message(message.get("content", ""))


# ============================================================
# COMPOSER: SEPARATE ROUND +, ROUNDED FIELD, 3D SEND ARROW
# ============================================================
plus_col, composer_col = st.columns([0.65, 9.35], vertical_alignment="bottom")
with plus_col:
    with st.popover("＋", key="add_files_popover", help="Добавить файл"):
        uploaded_files = st.file_uploader(
            "Выбери файлы",
            accept_multiple_files=True,
            key="chat_attachments",
            label_visibility="collapsed",
        )
        if uploaded_files:
            st.caption("Прикреплено: " + ", ".join(file.name for file in uploaded_files))

with composer_col:
    with st.form("message_form", clear_on_submit=True, border=False):
        input_col, send_col = st.columns([9, 0.65], vertical_alignment="center")
        with input_col:
            prompt = st.text_input(
                "Сообщение",
                placeholder=current_agent["placeholder"],
                label_visibility="collapsed",
                key="message_input",
            )
        with send_col:
            submitted = st.form_submit_button("➜", help="Отправить")

if submitted:
    uploaded_files = st.session_state.get("chat_attachments", []) or []
    clean_prompt = (prompt or "").strip()

    attachment_context = ""
    if uploaded_files:
        for uploaded_file in uploaded_files:
            attachment_context += read_text_attachment(uploaded_file)

    if clean_prompt or uploaded_files:
        if not clean_prompt:
            clean_prompt = "Изучи прикреплённые файлы и объясни их содержание."
        full_prompt = clean_prompt + attachment_context

        add_to_history(
            "user",
            clean_prompt + ("\n\nПрикреплены файлы: " + ", ".join(f.name for f in uploaded_files) if uploaded_files else ""),
            status="ok",
        )

        try:
            import manager

            answer, department = manager.ask_manager_with_meta(
                st.session_state.messages[:-1] + [
                    {"role": "user", "content": full_prompt}
                ]
            )
        except Exception as error:
            answer = f"Ошибка: {type(error).__name__}: {error}"
            department = "direct"

        st.session_state.last_department = department
        try:
            import manager
            status = "error" if manager.is_error_message(answer) else "ok"
        except Exception:
            status = "ok"

        add_to_history(
            "assistant",
            answer,
            department=department,
            status=status,
        )
        st.rerun()
