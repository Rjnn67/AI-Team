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
    min-width: 318px !important;
    max-width: 318px !important;
    background: transparent !important;
}
"""
if st.session_state.sidebar_collapsed:
    sidebar_css = "section[data-testid=\"stSidebar\"] { display:none !important; }"

selected_agent_css = f"""
.st-key-agent_{st.session_state.selected_agent} button {{
    background: linear-gradient(112deg, #315c83 0%, #244765 52%, #253b5a 100%) !important;
    border-color: #83c9f5 !important;
    box-shadow: 0 0 0 1px rgba(131,201,245,.24), 0 8px 22px rgba(37,132,184,.22), inset 0 1px 0 rgba(255,255,255,.16) !important;
}}
"""

st.markdown(
f"""
<style>
:root {{
  --bg: #0b111d;
  --text: #edf4ff;
  --muted: #a6b6ca;
  --blue: #79c7f5;
  --teal: #72d7c5;
  --violet: #b5a3ff;
  --coral: #ff8e9f;
}}

.stApp {{
  background:
    radial-gradient(ellipse at 52% 4%, rgba(54,129,179,.30) 0%, transparent 35%),
    radial-gradient(ellipse at 88% 35%, rgba(119,91,180,.19) 0%, transparent 32%),
    radial-gradient(ellipse at 12% 82%, rgba(42,150,143,.18) 0%, transparent 31%),
    linear-gradient(125deg, #0a111b 0%, #132338 48%, #101a2a 100%) !important;
  color:var(--text) !important;
}}
html, body, [class*="css"] {{ color:var(--text); }}
header[data-testid="stHeader"] {{ background:transparent !important; }}
[data-testid="stToolbar"] {{ right:1.1rem; }}

.main .block-container {{
  max-width: 1460px !important;
  padding: 34px 72px 44px !important;
}}

/* Sidebar is a compact floating card, not a full-height rail. */
{sidebar_css}
section[data-testid="stSidebar"] > div:first-child {{
  background:transparent !important;
  padding:30px 14px !important;
}}
[data-testid="stSidebarContent"] {{
  height:calc(100vh - 60px) !important;
  min-height:0 !important;
  max-height:calc(100vh - 60px) !important;
  display:flex !important;
  align-items:center !important;
  justify-content:center !important;
  overflow:visible !important;
  background:transparent !important;
  padding:0 !important;
}}
.st-key-sidebar_panel {{
  width:calc(100% - 26px) !important;
  max-width:266px !important;
  max-height:calc(100vh - 100px) !important;
  overflow-y:auto !important;
  box-sizing:border-box !important;
  margin:0 auto !important;
  padding:16px 13px 13px !important;
  border:1px solid rgba(117,155,194,.42) !important;
  border-radius:21px !important;
  background:
    radial-gradient(circle at 10% 0%, rgba(105,190,216,.22), transparent 39%),
    radial-gradient(circle at 95% 100%, rgba(144,116,205,.13), transparent 40%),
    linear-gradient(155deg, #1c3149 0%, #16283d 52%, #111e30 100%) !important;
  box-shadow:0 20px 44px rgba(0,0,0,.38), inset 0 1px 0 rgba(255,255,255,.09) !important;
}}
.st-key-sidebar_panel [data-testid="stVerticalBlock"] {{ gap:.42rem !important; }}
.st-key-sidebar_panel hr {{ border-color:rgba(145,174,205,.18) !important; }}

/* Abstract team mark: four connected specialists, no letter badge. */
.brand-mark {{
  width:46px; height:46px; display:flex; align-items:center; justify-content:center;
  border-radius:15px; flex:0 0 46px;
  background:linear-gradient(145deg,#315d82 0%,#203c5b 58%,#182a42 100%);
  border:1px solid rgba(151,205,239,.72);
  box-shadow:0 8px 20px rgba(0,0,0,.28), 0 0 22px rgba(90,170,220,.18), inset 0 1px 0 rgba(255,255,255,.2);
}}
.brand-mark svg {{ width:29px; height:29px; display:block; }}
.brand-name {{ color:#f2f7ff; font-size:17px; font-weight:800; letter-spacing:1.2px; }}
.st-key-collapse_sidebar button {{
  width:32px !important; min-width:32px !important; height:32px !important; min-height:32px !important;
  padding:0 !important; border-radius:50% !important; color:#b9d9f2 !important;
  background:rgba(111,157,198,.13) !important; border:1px solid rgba(139,178,213,.28) !important;
}}

.team-heading {{
  color:#c6d8ec; font-size:11px; font-weight:800; letter-spacing:1.35px;
  text-transform:uppercase; margin:8px 3px 3px;
}}
.st-key-agent_manager, .st-key-agent_dev, .st-key-agent_design {{ margin:2px 0 !important; }}
.st-key-agent_manager button, .st-key-agent_dev button, .st-key-agent_design button {{
  width:100% !important; min-height:43px !important; height:auto !important;
  display:flex !important; justify-content:flex-start !important; text-align:left !important;
  white-space:pre-line !important; line-height:1.27 !important;
  padding:7px 11px !important; border-radius:12px !important;
  color:#eaf3ff !important;
  background:linear-gradient(112deg,#263a53 0%,#1d3048 58%,#192b41 100%) !important;
  border:1px solid #405a77 !important;
  box-shadow:0 4px 0 #0b1420, 0 7px 15px rgba(0,0,0,.2), inset 0 1px 0 rgba(255,255,255,.07) !important;
  font-size:13px !important; font-weight:650 !important;
  transition:all .18s ease !important;
}}
.st-key-agent_manager button:hover, .st-key-agent_dev button:hover, .st-key-agent_design button:hover {{
  transform:translateY(-2px); border-color:#80c4ed !important;
  filter:brightness(1.13); box-shadow:0 5px 0 #0b1420, 0 10px 19px rgba(0,0,0,.25), 0 0 16px rgba(105,190,235,.16) !important;
}}
{selected_agent_css}

.team-status {{ display:flex; align-items:center; gap:9px; margin:7px 2px 5px; padding:7px 2px; color:#c3d6e9; font-size:12px; font-weight:650; }}
.heartbeat {{ width:42px; height:18px; flex:0 0 42px; overflow:visible; }}
.heartbeat polyline {{ fill:none; stroke:#77d4ec; stroke-width:2.3; stroke-linecap:round; stroke-linejoin:round; stroke-dasharray:90; animation:pulseTrace 2s linear infinite; filter:drop-shadow(0 0 4px rgba(119,212,236,.6)); }}
@keyframes pulseTrace {{ 0% {{stroke-dashoffset:90;opacity:.5;}} 45% {{opacity:1;}} 100% {{stroke-dashoffset:0;opacity:.75;}} }}
.team-dot {{ width:7px; height:7px; border-radius:50%; margin-left:auto; background:#71849a; }}
.team-dot.ok {{ background:#72d7aa; box-shadow:0 0 9px rgba(114,215,170,.7); }}

/* Small but clearly accented utility controls. */
.st-key-reload_app, .st-key-clear_history {{ display:flex !important; justify-content:center !important; }}
.st-key-reload_app button, .st-key-clear_history button {{
  width:35px !important; min-width:35px !important; height:33px !important; min-height:33px !important;
  padding:0 !important; border-radius:10px !important; font-size:16px !important; font-weight:750 !important;
  transition:all .18s ease !important;
}}
.st-key-reload_app button {{ color:#a9e5ff !important; background:linear-gradient(145deg,#236b89,#17445e) !important; border:1px solid #54a9c8 !important; box-shadow:0 4px 0 #0d2637,0 7px 13px rgba(0,0,0,.24) !important; }}
.st-key-clear_history button {{ color:#ffd0d7 !important; background:linear-gradient(145deg,#984b61,#67384e) !important; border:1px solid #d17a8e !important; box-shadow:0 4px 0 #321b29,0 7px 13px rgba(0,0,0,.24) !important; }}
.st-key-reload_app button:hover, .st-key-clear_history button:hover {{ transform:translateY(-2px); filter:brightness(1.15); }}

/* Header title is centered in the page; history remains a separate round control. */
.main-brand {{
  display:block;
  width:100%;
  text-align:center;
  color:#f1f6ff;
  font-size:28px;
  line-height:1.2;
  font-weight:850;
  letter-spacing:2.7px;
  padding:10px 0 8px;
  margin:0 0 34px;
  text-shadow:0 4px 24px rgba(102,177,231,.28);
}}
.st-key-history_button {{
  position:fixed !important;
  top:22px !important;
  right:28px !important;
  z-index:1005 !important;
  width:35px !important;
  margin:0 !important;
}}
.st-key-expand_sidebar {{
  position:fixed !important;
  top:22px !important;
  left:18px !important;
  z-index:1005 !important;
  width:35px !important;
  margin:0 !important;
}}
.st-key-history_button button, .st-key-expand_sidebar button {{
  width:35px !important; min-width:35px !important; height:35px !important; min-height:35px !important;
  padding:0 !important; border-radius:50% !important; color:#e0f1ff !important; font-size:16px !important;
  background:linear-gradient(145deg,#37658a,#203d5c 72%) !important;
  border:1px solid #76a8cc !important;
  box-shadow:0 4px 0 #0b1725,0 8px 16px rgba(0,0,0,.27),inset 0 1px 0 rgba(255,255,255,.2) !important;
}}
.st-key-history_button button:hover, .st-key-expand_sidebar button:hover {{ transform:translateY(-2px); filter:brightness(1.15); }}

.welcome {{ text-align:center; padding:42px 18px 34px; margin:0 auto 18px; }}
.welcome h1 {{ color:#f0f6ff; font-size:29px; font-weight:750; margin:0 0 9px; letter-spacing:.1px; }}

/* User and assistant messages have different surfaces, not one flat shade. */
[data-testid="stChatMessage"] {{
  background:linear-gradient(145deg,rgba(30,49,72,.96),rgba(19,34,52,.98)) !important;
  border:1px solid #405b78 !important; border-radius:17px !important;
  padding:14px 17px !important; margin:0 0 13px !important;
  box-shadow:0 8px 20px rgba(0,0,0,.19),inset 0 1px 0 rgba(255,255,255,.045) !important;
}}
[class*="st-key-message_user_"] {{
  background:linear-gradient(135deg,rgba(37,75,107,.98),rgba(27,52,78,.98)) !important;
  border:1px solid #5685ad !important; border-radius:16px !important;
  padding:12px 15px !important; box-shadow:0 8px 19px rgba(0,0,0,.2),inset 0 1px 0 rgba(255,255,255,.06) !important;
}}
[class*="st-key-message_assistant_"] {{
  background:linear-gradient(135deg,rgba(29,46,67,.98),rgba(19,33,51,.99)) !important;
  border:1px solid #405a76 !important; border-radius:16px !important;
  padding:12px 15px !important; box-shadow:0 8px 19px rgba(0,0,0,.18),inset 0 1px 0 rgba(255,255,255,.04) !important;
}}
[class*="st-key-message_user_"] p, [class*="st-key-message_assistant_"] p {{ color:#edf4ff !important; }}
[data-testid="stCodeBlock"], [data-testid="stCodeBlock"] pre, [data-testid="stCodeBlock"] code {{ background:#0b1726 !important; color:#dcecff !important; }}
[data-testid="stCodeBlock"] {{ border:1px solid #3c5d7c !important; border-radius:12px !important; }}

/* Composer: distinct raised tray, compact round attach/send controls. */
.st-key-message_form {{
  margin-top:26px !important;
  padding:7px 9px !important; border:1px solid #52799b !important; border-radius:19px !important;
  background:linear-gradient(115deg,#213b58 0%,#192e47 56%,#202c49 100%) !important;
  box-shadow:0 5px 0 #0b1724,0 11px 25px rgba(0,0,0,.28),inset 0 1px 0 rgba(255,255,255,.1) !important;
}}
.st-key-message_form [data-testid="stTextInput"] input {{ min-height:40px; border:0 !important; color:#f2f7ff !important; background:transparent !important; box-shadow:none !important; font-size:14px !important; }}
.st-key-message_form [data-testid="stTextInput"] input::placeholder {{ color:#b1c3d8 !important; }}
.st-key-message_form [data-testid="stTextInput"] label {{ display:none !important; }}
.st-key-message_form [data-testid="stFormSubmitButton"] button, .st-key-add_files_popover button {{
  width:35px !important; min-width:35px !important; height:35px !important; min-height:35px !important;
  padding:0 !important; border-radius:50% !important; font-size:18px !important; font-weight:750 !important;
  transition:all .18s ease !important;
}}
.st-key-message_form [data-testid="stFormSubmitButton"] button {{ color:white !important; background:linear-gradient(145deg,#78c8f5,#347eae) !important; border:1px solid #a5dcff !important; box-shadow:0 4px 0 #143d5b,0 7px 14px rgba(0,0,0,.3),inset 0 1px 0 rgba(255,255,255,.25) !important; }}
.st-key-add_files_popover button {{ color:#c9f3ed !important; background:linear-gradient(145deg,#287c7b,#1b535e) !important; border:1px solid #62bdb6 !important; box-shadow:0 4px 0 #10353c,0 7px 14px rgba(0,0,0,.25) !important; }}
.st-key-message_form [data-testid="stFormSubmitButton"] button:hover, .st-key-add_files_popover button:hover {{ transform:translateY(-2px); filter:brightness(1.14); }}
[data-testid="stPopoverBody"] {{ background:#172b42 !important; border:1px solid #4c6c8b !important; border-radius:15px !important; }}
.stCaption {{ color:#a7bad0 !important; }}

@media (max-width:900px) {{
  .main .block-container {{ padding:18px 16px 26px !important; }}
  section[data-testid="stSidebar"] {{ min-width:286px !important; max-width:286px !important; }}
  [data-testid="stSidebarContent"] {{ height:calc(100vh - 28px) !important; max-height:calc(100vh - 28px) !important; }}
  .welcome {{ padding:44px 10px 34px; }}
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
                    '<defs><linearGradient id="teamMark" x1="0" y1="0" x2="1" y2="1">'
                    '<stop offset="0" stop-color="#b7edff"/><stop offset=".55" stop-color="#78c9f1"/><stop offset="1" stop-color="#b1a1ff"/>'
                    '</linearGradient></defs>'
                    '<path d="M11 12.5 20 8l9 4.5v14L20 32l-9-5.5z" fill="none" stroke="url(#teamMark)" stroke-width="1.7" opacity=".9"/>'
                    '<path d="M13.5 20h13M20 12.5v15" stroke="url(#teamMark)" stroke-width="1.8" stroke-linecap="round" opacity=".9"/>'
                    '<circle cx="13.5" cy="20" r="4" fill="#68c9d2" stroke="#d5faff" stroke-width="1.1"/>'
                    '<circle cx="26.5" cy="20" r="4" fill="#9b93ed" stroke="#ece8ff" stroke-width="1.1"/>'
                    '<circle cx="20" cy="12.5" r="4" fill="#79bdf0" stroke="#e2f5ff" stroke-width="1.1"/>'
                    '<circle cx="20" cy="27.5" r="4" fill="#65c6a9" stroke="#dffff3" stroke-width="1.1"/>'
                    '</svg></div>',
                    unsafe_allow_html=True,
                )
            with title_col:
                st.markdown('<div class="brand-name">AI Team</div>', unsafe_allow_html=True)
            with collapse_col:
                if st.button("‹", key="collapse_sidebar", help="Свернуть панель"):
                    st.session_state.sidebar_collapsed = True
                    st.rerun()

            st.markdown(
                '<div class="team-heading">КОМАНДА</div>',
                unsafe_allow_html=True,
            )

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
# MAIN HEADER: CENTERED TITLE; HISTORY FLOATS INDEPENDENTLY AT RIGHT
# ============================================================
if st.session_state.sidebar_collapsed:
    if st.button("›", key="expand_sidebar", help="Развернуть панель"):
        st.session_state.sidebar_collapsed = False
        st.rerun()

st.markdown(
    '<div class="main-brand">AI TEAM</div>',
    unsafe_allow_html=True,
)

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
