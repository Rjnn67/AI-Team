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
    min-width: 300px !important;
    max-width: 300px !important;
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
    padding: 32px 48px 48px !important;
}}

/* Floating sidebar: space from edges, not full height */
{sidebar_css}
section[data-testid="stSidebar"] > div {{
    background: transparent !important;
}}
[data-testid="stSidebarContent"] {{
    padding: 18px 12px !important;
}}
.st-key-sidebar_panel {{
    width: calc(100% - 20px);
    margin: 12px auto 12px !important;
    padding: 16px 14px 14px !important;
    background:
      radial-gradient(circle at 12% 0%, rgba(91,143,205,.16), transparent 42%),
      linear-gradient(155deg, #172941 0%, #111e31 58%, #101a2a 100%) !important;
    border: 1px solid #344d6c !important;
    border-radius: 20px !important;
    box-shadow: 0 14px 36px rgba(0,0,0,.32),
                inset 0 1px 0 rgba(255,255,255,.07) !important;
}}
.st-key-sidebar_panel [data-testid="stVerticalBlock"] {{
    gap: .42rem !important;
}}

/* Brand mark */
.brand-row {{
    display:flex; align-items:center; justify-content:center; gap:10px;
    margin: 0 0 14px; padding: 0 0 12px;
    border-bottom: 1px solid rgba(128,157,193,.18);
}}
.brand-mark {{
    width:38px; height:38px; display:flex; align-items:center; justify-content:center;
    border-radius:12px; overflow:hidden;
    background:linear-gradient(145deg,#315b83 0%,#1c3452 55%,#17253a 100%);
    border:1px solid #6a9ac7;
    box-shadow:0 6px 14px rgba(0,0,0,.26), 0 0 14px rgba(86,164,225,.16),
               inset 0 1px 0 rgba(255,255,255,.20);
}}
.brand-mark svg {{ width:26px; height:26px; display:block; }}
.brand-name {{
    font-size:16px; font-weight:800; letter-spacing:1px;
    color:#f0f6ff; text-transform:uppercase;
}}

/* Team heading */
.team-heading {{
    color:#dce9f8; font-size:12px; font-weight:700;
    letter-spacing:.6px; text-transform:uppercase;
    margin: 2px 2px 4px;
}}

/* Agent cards — slightly compact */
.st-key-agent_manager, .st-key-agent_dev, .st-key-agent_design {{
    margin: 2px 0 !important;
}}
.st-key-agent_manager button,
.st-key-agent_dev button,
.st-key-agent_design button {{
    width:100%; min-height:46px !important; height:auto !important;
    display:flex; justify-content:flex-start; text-align:left;
    white-space:pre-line; line-height:1.28;
    padding:8px 12px !important;
    border-radius:12px !important;
    color:#e9f2ff !important;
    background:linear-gradient(125deg,#1b2c43,#152237 68%,#132034) !important;
    border:1px solid #344963 !important;
    box-shadow:0 3px 0 #080f1a, 0 5px 11px rgba(0,0,0,.18),
               inset 0 1px 0 rgba(255,255,255,.05) !important;
    font-size:12.5px !important; font-weight:650 !important;
    transition:transform .18s ease, border-color .18s ease, box-shadow .18s ease !important;
}}
.st-key-agent_manager button:hover,
.st-key-agent_dev button:hover,
.st-key-agent_design button:hover {{
    transform:translateY(-1px);
    border-color:#6ca8df !important;
    box-shadow:0 4px 0 #080f1a, 0 8px 15px rgba(0,0,0,.22),
               0 0 12px rgba(87,158,220,.12) !important;
}}
{selected_agent_css}

/* Status — единый спокойный оттенок, без лишнего шума */
.team-status {{
    display:flex; align-items:center; gap:8px;
    margin: 8px 1px 4px; padding: 7px 2px 6px;
    color:#a8bdd4; font-size:11.5px; font-weight:600;
}}
.heartbeat {{ width:38px; height:16px; flex:0 0 38px; overflow:visible; }}
.heartbeat polyline {{
    fill:none; stroke:#6eb0d8; stroke-width:2; stroke-linecap:round;
    stroke-linejoin:round; stroke-dasharray:90;
    animation:pulseTrace 2s linear infinite;
    filter:drop-shadow(0 0 3px rgba(110,176,216,.4));
}}
@keyframes pulseTrace {{
    0% {{ stroke-dashoffset:90; opacity:.45; }}
    45% {{ opacity:.9; }}
    100% {{ stroke-dashoffset:0; opacity:.6; }}
}}
.team-dot {{ width:6px; height:6px; border-radius:50%; margin-left:auto; background:#5a6d82; }}
.team-dot.ok {{ background:#5fc49a; box-shadow:0 0 7px rgba(95,196,154,.55); }}

/* Action buttons — smaller, distinct accent colors */
.st-key-reload_app button, .st-key-clear_history button {{
    min-height:32px !important; height:32px !important;
    width:34px !important; min-width:34px !important;
    padding:0 !important; border-radius:10px !important;
    font-size:15px !important; font-weight:700 !important;
    transition:all .18s ease !important;
}}
.st-key-reload_app button {{
    color:#7ec8f0 !important;
    background:linear-gradient(145deg,#1a4a66,#14344c) !important;
    border:1px solid #3a7a9e !important;
    box-shadow:0 2px 0 #0a1b29, 0 4px 10px rgba(0,0,0,.2) !important;
}}
.st-key-clear_history button {{
    color:#f0a0ad !important;
    background:linear-gradient(145deg,#6a3444,#422836) !important;
    border:1px solid #9a5568 !important;
    box-shadow:0 2px 0 #21121b, 0 4px 10px rgba(0,0,0,.2) !important;
}}
.st-key-reload_app button:hover, .st-key-clear_history button:hover {{
    transform:translateY(-1px); filter:brightness(1.1);
}}

/* Centered title + independent round history button (right) */
.top-row {{ min-height:48px; margin:0 0 24px; }}
.main-brand {{
    text-align:center; font-size:26px; line-height:1.2;
    font-weight:820; letter-spacing:2.2px; color:#f0f6ff;
    padding:10px 0 8px;
    text-shadow:0 3px 20px rgba(96,164,226,.2);
}}
.st-key-history_button button,
.st-key-expand_sidebar button {{
    width:34px !important; min-width:34px !important;
    height:34px !important; min-height:34px !important;
    padding:0 !important; border-radius:50% !important;
    color:#d0e6f8 !important; font-size:15px !important;
    background:linear-gradient(145deg,#274460,#16263a 76%) !important;
    border:1px solid #547a9c !important;
    box-shadow:0 3px 0 #09121e, 0 5px 11px rgba(0,0,0,.24),
               inset 0 1px 0 rgba(255,255,255,.14) !important;
}}
.st-key-history_button button:hover,
.st-key-expand_sidebar button:hover {{
    border-color:#8ec0ef !important; transform:translateY(-1px);
    box-shadow:0 4px 0 #09121e, 0 7px 14px rgba(0,0,0,.28),
               0 0 12px rgba(96,174,237,.18) !important;
}}

/* Welcome — clean, one tone */
.welcome {{
    text-align:center; padding:72px 18px 60px; margin:0 auto 20px;
}}
.welcome h1 {{
    color:#e8f1fc; font-size:26px; font-weight:700; letter-spacing:.15px;
    margin:0 0 8px;
}}
.welcome p {{ color:#94a9c2; font-size:13.5px; margin:0; }}

/* Conversation surfaces */
[data-testid="stChatMessage"] {{
    background:linear-gradient(145deg,rgba(25,43,66,.92),rgba(16,29,46,.94)) !important;
    border:1px solid #334c69 !important; border-radius:16px !important;
    padding:13px 16px !important; margin:0 0 12px !important;
    box-shadow:0 6px 16px rgba(0,0,0,.15), inset 0 1px 0 rgba(255,255,255,.03) !important;
}}
[class*="st-key-message_user_"] {{
    background:linear-gradient(135deg,rgba(34,69,101,.94),rgba(22,43,67,.97)) !important;
    border:1px solid #4b789f !important; border-radius:15px !important;
    padding:11px 14px !important; box-shadow:0 6px 16px rgba(0,0,0,.16) !important;
}}
[class*="st-key-message_assistant_"] {{
    background:linear-gradient(135deg,rgba(26,39,59,.97),rgba(17,29,46,.98)) !important;
    border:1px solid #344a64 !important; border-radius:15px !important;
    padding:11px 14px !important; box-shadow:0 6px 16px rgba(0,0,0,.15) !important;
}}
[data-testid="stChatMessage"] p,
[class*="st-key-message_user_"] p,
[class*="st-key-message_assistant_"] p {{ color:#eaf2fc !important; }}
[data-testid="stCodeBlock"], [data-testid="stCodeBlock"] pre,
[data-testid="stCodeBlock"] code {{
    background:#0a1422 !important; color:#dcecff !important;
}}
[data-testid="stCodeBlock"] {{
    border:1px solid #35516f !important; border-radius:11px !important;
}}

/* Composer — slightly smaller controls */
.composer-help {{ color:#8fa8c4; font-size:12px; padding:0 4px 7px; }}
.st-key-message_form {{
    padding:6px 7px !important; border:1px solid #456789 !important;
    border-radius:18px !important;
    background:linear-gradient(120deg,#1b304b,#14253b 62%,#17243a) !important;
    box-shadow:0 5px 0 #09121d, 0 9px 22px rgba(0,0,0,.23),
               inset 0 1px 0 rgba(255,255,255,.06) !important;
}}
.st-key-message_form [data-testid="stTextInput"] input {{
    min-height:36px; border:0 !important; outline:0 !important;
    color:#f0f6ff !important; background:transparent !important;
    box-shadow:none !important; font-size:13.5px !important;
}}
.st-key-message_form [data-testid="stTextInput"] input::placeholder {{ color:#9bb0c9 !important; }}
.st-key-message_form [data-testid="stTextInput"] label {{ display:none !important; }}
.st-key-message_form [data-testid="stFormSubmitButton"] button {{
    width:34px !important; min-width:34px !important;
    height:34px !important; min-height:34px !important;
    padding:0 !important; border-radius:50% !important;
    color:#fff !important; font-size:18px !important;
    border:1px solid #7ebaf0 !important;
    background:linear-gradient(145deg,#5aade8,#245a86) !important;
    box-shadow:0 3px 0 #102b49, 0 5px 11px rgba(0,0,0,.28),
               inset 0 1px 0 rgba(255,255,255,.22) !important;
}}
.st-key-add_files_popover button {{
    width:34px !important; min-width:34px !important;
    height:34px !important; min-height:34px !important;
    padding:0 !important; border-radius:50% !important;
    color:#d0e8f8 !important; font-size:18px !important;
    background:linear-gradient(145deg,#244c66,#152a40) !important;
    border:1px solid #5284a2 !important;
    box-shadow:0 3px 0 #09121d, 0 5px 11px rgba(0,0,0,.22) !important;
}}
[data-testid="stPopoverBody"] {{
    background:#142238 !important; border:1px solid #3b5878 !important;
    border-radius:14px !important;
}}
.stCaption {{ color:#9aadc5 !important; }}
.stButton > button:focus {{ outline:none !important; }}

@media (max-width: 900px) {{
    .main .block-container {{ padding:20px 16px 28px !important; }}
    section[data-testid="stSidebar"] {{ min-width:270px !important; max-width:270px !important; }}
    .welcome {{ padding:48px 10px 40px; }}
    .welcome h1 {{ font-size:22px; }}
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
                if st.button("✕", key="clear_history", help="Очистить переписку", use_container_width=True):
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
    expand_col, title_col, history_col = st.columns([0.7, 5.5, 0.7], vertical_alignment="center")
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
        f'<div style="text-align:center;margin:14px 0 24px;color:#94a9c2;font-size:12.5px;">Диалог: {current_agent["name"]}</div>',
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
plus_col, composer_col = st.columns([0.55, 9.45], vertical_alignment="bottom")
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
        input_col, send_col = st.columns([9.2, 0.55], vertical_alignment="center")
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
