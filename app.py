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
# CSS
# ============================================================
sidebar_css = """
section[data-testid="stSidebar"] {
    background: transparent !important;
    min-width: 290px !important;
    max-width: 290px !important;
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
    padding: 36px 52px 52px !important;
}}

/* ===== SIDEBAR: отступы со всех сторон, не на всю высоту ===== */
{sidebar_css}
section[data-testid="stSidebar"] > div {{
    background: transparent !important;
}}
[data-testid="stSidebarContent"] {{
    padding: 22px 14px !important;
    display: flex !important;
    flex-direction: column !important;
    align-items: center !important;
}}
.st-key-sidebar_panel {{
    width: calc(100% - 8px) !important;
    margin: 0 auto !important;
    padding: 14px 12px 12px !important;
    background:
      radial-gradient(circle at 12% 0%, rgba(91,143,205,.16), transparent 42%),
      linear-gradient(155deg, #172941 0%, #111e31 58%, #101a2a 100%) !important;
    border: 1px solid #344d6c !important;
    border-radius: 18px !important;
    box-shadow: 0 12px 32px rgba(0,0,0,.30),
                inset 0 1px 0 rgba(255,255,255,.07) !important;
}}
.st-key-sidebar_panel [data-testid="stVerticalBlock"] {{
    gap: 0.35rem !important;
}}

/* Brand */
.brand-mark {{
    width:36px; height:36px; display:flex; align-items:center; justify-content:center;
    border-radius:11px; overflow:hidden;
    background:linear-gradient(145deg,#315b83 0%,#1c3452 55%,#17253a 100%);
    border:1px solid #6a9ac7;
    box-shadow:0 5px 12px rgba(0,0,0,.24), 0 0 12px rgba(86,164,225,.14),
               inset 0 1px 0 rgba(255,255,255,.18);
}}
.brand-mark svg {{ width:24px; height:24px; display:block; }}
.brand-name {{
    font-size:15px; font-weight:800; letter-spacing:0.9px;
    color:#f0f6ff; text-transform:uppercase;
}}

/* Agent cards */
.st-key-agent_manager, .st-key-agent_dev, .st-key-agent_design {{
    margin: 1px 0 !important;
}}
.st-key-agent_manager button,
.st-key-agent_dev button,
.st-key-agent_design button {{
    width:100%; min-height:44px !important; height:auto !important;
    display:flex; justify-content:flex-start; text-align:left;
    white-space:pre-line; line-height:1.26;
    padding:7px 11px !important;
    border-radius:11px !important;
    color:#e9f2ff !important;
    background:linear-gradient(125deg,#1b2c43,#152237 68%,#132034) !important;
    border:1px solid #344963 !important;
    box-shadow:0 2px 0 #080f1a, 0 4px 10px rgba(0,0,0,.16),
               inset 0 1px 0 rgba(255,255,255,.05) !important;
    font-size:12px !important; font-weight:650 !important;
    transition:transform .15s ease, border-color .15s ease, box-shadow .15s ease !important;
}}
.st-key-agent_manager button:hover,
.st-key-agent_dev button:hover,
.st-key-agent_design button:hover {{
    transform:translateY(-1px);
    border-color:#6ca8df !important;
    box-shadow:0 3px 0 #080f1a, 0 7px 13px rgba(0,0,0,.20),
               0 0 10px rgba(87,158,220,.10) !important;
}}
{selected_agent_css}

/* Status — один спокойный оттенок */
.team-status {{
    display:flex; align-items:center; gap:7px;
    margin: 6px 1px 3px; padding: 6px 2px 5px;
    color:#9eb3ca; font-size:11px; font-weight:600;
}}
.heartbeat {{ width:34px; height:14px; flex:0 0 34px; overflow:visible; }}
.heartbeat polyline {{
    fill:none; stroke:#6aabc8; stroke-width:1.8; stroke-linecap:round;
    stroke-linejoin:round; stroke-dasharray:90;
    animation:pulseTrace 2s linear infinite;
    filter:drop-shadow(0 0 2px rgba(106,171,200,.35));
}}
@keyframes pulseTrace {{
    0% {{ stroke-dashoffset:90; opacity:.4; }}
    45% {{ opacity:.85; }}
    100% {{ stroke-dashoffset:0; opacity:.55; }}
}}
.team-dot {{ width:6px; height:6px; border-radius:50%; margin-left:auto; background:#556878; }}
.team-dot.ok {{ background:#58b890; box-shadow:0 0 6px rgba(88,184,144,.5); }}

/* ===== Кнопки перезагрузки и очистки — МАЛЕНЬКИЕ, цветные ===== */
.st-key-reload_app button,
.st-key-clear_history button {{
    min-height: 30px !important;
    height: 30px !important;
    max-height: 30px !important;
    width: 32px !important;
    min-width: 32px !important;
    max-width: 32px !important;
    padding: 0 !important;
    border-radius: 9px !important;
    font-size: 14px !important;
    font-weight: 700 !important;
    transition: all .15s ease !important;
}}
.st-key-reload_app button {{
    color: #7ec8f0 !important;
    background: linear-gradient(145deg, #1a4a66, #14344c) !important;
    border: 1px solid #3a7a9e !important;
    box-shadow: 0 2px 0 #0a1b29, 0 3px 8px rgba(0,0,0,.18) !important;
}}
.st-key-clear_history button {{
    color: #f0a0ad !important;
    background: linear-gradient(145deg, #6a3444, #422836) !important;
    border: 1px solid #9a5568 !important;
    box-shadow: 0 2px 0 #21121b, 0 3px 8px rgba(0,0,0,.18) !important;
}}
.st-key-reload_app button:hover,
.st-key-clear_history button:hover {{
    transform: translateY(-1px);
    filter: brightness(1.12);
}}

/* ===== Заголовок по центру + круглая история справа ===== */
.main-brand {{
    text-align: center !important;
    font-size: 26px;
    line-height: 1.2;
    font-weight: 820;
    letter-spacing: 2.2px;
    color: #f0f6ff;
    padding: 8px 0;
    text-shadow: 0 3px 18px rgba(96,164,226,.18);
}}
.st-key-history_button button,
.st-key-expand_sidebar button,
.st-key-collapse_sidebar button {{
    width: 32px !important;
    min-width: 32px !important;
    max-width: 32px !important;
    height: 32px !important;
    min-height: 32px !important;
    max-height: 32px !important;
    padding: 0 !important;
    border-radius: 50% !important;
    color: #d0e6f8 !important;
    font-size: 14px !important;
    background: linear-gradient(145deg, #274460, #16263a 76%) !important;
    border: 1px solid #547a9c !important;
    box-shadow: 0 2px 0 #09121e, 0 4px 10px rgba(0,0,0,.22),
                inset 0 1px 0 rgba(255,255,255,.12) !important;
}}
.st-key-history_button button:hover,
.st-key-expand_sidebar button:hover,
.st-key-collapse_sidebar button:hover {{
    border-color: #8ec0ef !important;
    transform: translateY(-1px);
    box-shadow: 0 3px 0 #09121e, 0 6px 12px rgba(0,0,0,.26),
                0 0 10px rgba(96,174,237,.16) !important;
}}

/* Welcome */
.welcome {{
    text-align: center;
    padding: 68px 18px 56px;
    margin: 0 auto 18px;
}}
.welcome h1 {{
    color: #e8f1fc;
    font-size: 25px;
    font-weight: 700;
    letter-spacing: .1px;
    margin: 0 0 7px;
}}
.welcome p {{
    color: #94a9c2;
    font-size: 13px;
    margin: 0;
}}

/* Messages */
[data-testid="stChatMessage"] {{
    background: linear-gradient(145deg,rgba(25,43,66,.92),rgba(16,29,46,.94)) !important;
    border: 1px solid #334c69 !important;
    border-radius: 15px !important;
    padding: 12px 15px !important;
    margin: 0 0 11px !important;
    box-shadow: 0 5px 14px rgba(0,0,0,.14), inset 0 1px 0 rgba(255,255,255,.03) !important;
}}
[class*="st-key-message_user_"] {{
    background: linear-gradient(135deg,rgba(34,69,101,.94),rgba(22,43,67,.97)) !important;
    border: 1px solid #4b789f !important;
    border-radius: 14px !important;
    padding: 10px 13px !important;
    box-shadow: 0 5px 14px rgba(0,0,0,.15) !important;
}}
[class*="st-key-message_assistant_"] {{
    background: linear-gradient(135deg,rgba(26,39,59,.97),rgba(17,29,46,.98)) !important;
    border: 1px solid #344a64 !important;
    border-radius: 14px !important;
    padding: 10px 13px !important;
    box-shadow: 0 5px 14px rgba(0,0,0,.14) !important;
}}
[data-testid="stChatMessage"] p,
[class*="st-key-message_user_"] p,
[class*="st-key-message_assistant_"] p {{ color: #eaf2fc !important; }}
[data-testid="stCodeBlock"],
[data-testid="stCodeBlock"] pre,
[data-testid="stCodeBlock"] code {{
    background: #0a1422 !important;
    color: #dcecff !important;
}}
[data-testid="stCodeBlock"] {{
    border: 1px solid #35516f !important;
    border-radius: 10px !important;
}}

/* Composer — компактные круглые кнопки */
.st-key-message_form {{
    padding: 5px 6px !important;
    border: 1px solid #456789 !important;
    border-radius: 16px !important;
    background: linear-gradient(120deg,#1b304b,#14253b 62%,#17243a) !important;
    box-shadow: 0 4px 0 #09121d, 0 8px 18px rgba(0,0,0,.22),
                inset 0 1px 0 rgba(255,255,255,.06) !important;
}}
.st-key-message_form [data-testid="stTextInput"] input {{
    min-height: 34px;
    border: 0 !important;
    outline: 0 !important;
    color: #f0f6ff !important;
    background: transparent !important;
    box-shadow: none !important;
    font-size: 13px !important;
}}
.st-key-message_form [data-testid="stTextInput"] input::placeholder {{
    color: #9bb0c9 !important;
}}
.st-key-message_form [data-testid="stTextInput"] label {{
    display: none !important;
}}
.st-key-message_form [data-testid="stFormSubmitButton"] button {{
    width: 32px !important;
    min-width: 32px !important;
    max-width: 32px !important;
    height: 32px !important;
    min-height: 32px !important;
    max-height: 32px !important;
    padding: 0 !important;
    border-radius: 50% !important;
    color: #fff !important;
    font-size: 16px !important;
    border: 1px solid #7ebaf0 !important;
    background: linear-gradient(145deg, #5aade8, #245a86) !important;
    box-shadow: 0 2px 0 #102b49, 0 4px 10px rgba(0,0,0,.26),
                inset 0 1px 0 rgba(255,255,255,.2) !important;
}}
.st-key-add_files_popover button {{
    width: 32px !important;
    min-width: 32px !important;
    max-width: 32px !important;
    height: 32px !important;
    min-height: 32px !important;
    max-height: 32px !important;
    padding: 0 !important;
    border-radius: 50% !important;
    color: #d0e8f8 !important;
    font-size: 16px !important;
    background: linear-gradient(145deg, #244c66, #152a40) !important;
    border: 1px solid #5284a2 !important;
    box-shadow: 0 2px 0 #09121d, 0 4px 10px rgba(0,0,0,.2) !important;
}}
[data-testid="stPopoverBody"] {{
    background: #142238 !important;
    border: 1px solid #3b5878 !important;
    border-radius: 13px !important;
}}
.stCaption {{ color: #9aadc5 !important; }}
.stButton > button:focus {{ outline: none !important; }}

@media (max-width: 900px) {{
    .main .block-container {{ padding: 20px 14px 28px !important; }}
    section[data-testid="stSidebar"] {{
        min-width: 260px !important;
        max-width: 260px !important;
    }}
    .welcome {{ padding: 44px 10px 36px; }}
    .welcome h1 {{ font-size: 21px; }}
}}
</style>
""", unsafe_allow_html=True)


# ============================================================
# HELPERS
# ============================================================
def display_message(content: str) -> None:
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
# SIDEBAR PANEL
# ============================================================
if not st.session_state.sidebar_collapsed:
    with st.sidebar:
        with st.container(key="sidebar_panel"):
            logo_col, title_col, collapse_col = st.columns(
                [0.75, 2.2, 0.65], vertical_alignment="center"
            )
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
                st.markdown(
                    '<div class="brand-name">AI Team</div>',
                    unsafe_allow_html=True,
                )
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

            # БЕЗ use_container_width — иначе кнопки не уменьшаются
            reload_col, clear_col = st.columns(2, gap="small")
            with reload_col:
                if st.button("⟳", key="reload_app", help="Перезагрузить систему"):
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
                        st.error(
                            f"Ошибка перезагрузки: {type(error).__name__}: {error}"
                        )
            with clear_col:
                if st.button("✕", key="clear_history", help="Очистить переписку"):
                    st.session_state.messages = []
                    save_history([])
                    st.rerun()


# ============================================================
# HEADER: AI TEAM по центру + история круглая справа
# ============================================================
if st.session_state.sidebar_collapsed:
    expand_col, title_col, history_col = st.columns(
        [0.6, 5.8, 0.6], vertical_alignment="center"
    )
    with expand_col:
        if st.button("›", key="expand_sidebar", help="Развернуть панель"):
            st.session_state.sidebar_collapsed = False
            st.rerun()
else:
    spacer_col, title_col, history_col = st.columns(
        [1, 5, 1], vertical_alignment="center"
    )

with title_col:
    st.markdown('<div class="main-brand">AI TEAM</div>', unsafe_allow_html=True)
with history_col:
    with st.popover("◷", key="history_button", help="История переписки"):
        st.markdown("**История переписки**")
        if st.session_state.messages:
            for index, message in enumerate(st.session_state.messages, start=1):
                speaker = "Вы" if message.get("role") == "user" else "AI Team"
                preview = (
                    str(message.get("content", "")).strip().replace("\n", " ")
                )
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
        f'<div style="text-align:center;margin:14px 0 22px;color:#94a9c2;font-size:12px;">'
        f'Диалог: {current_agent["name"]}</div>',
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
                    st.caption(
                        DEPT_LABELS.get(
                            message["department"], message["department"]
                        )
                    )
                else:
                    st.caption("AI Team")
                display_message(message.get("content", ""))


# ============================================================
# COMPOSER
# ============================================================
plus_col, composer_col = st.columns([0.5, 9.5], vertical_alignment="bottom")
with plus_col:
    with st.popover("＋", key="add_files_popover", help="Добавить файл"):
        uploaded_files = st.file_uploader(
            "Выбери файлы",
            accept_multiple_files=True,
            key="chat_attachments",
            label_visibility="collapsed",
        )
        if uploaded_files:
            st.caption(
                "Прикреплено: " + ", ".join(file.name for file in uploaded_files)
            )

with composer_col:
    with st.form("message_form", clear_on_submit=True, border=False):
        input_col, send_col = st.columns([9.3, 0.5], vertical_alignment="center")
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
            clean_prompt
            + (
                "\n\nПрикреплены файлы: "
                + ", ".join(f.name for f in uploaded_files)
                if uploaded_files
                else ""
            ),
            status="ok",
        )

        try:
            import manager

            answer, department = manager.ask_manager_with_meta(
                st.session_state.messages[:-1]
                + [{"role": "user", "content": full_prompt}]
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
