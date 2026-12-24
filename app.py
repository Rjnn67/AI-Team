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
# CSS — оформление интерфейса. Логика приложения ниже не меняется.
# ============================================================
sidebar_css = """
section[data-testid="stSidebar"] {
    width: 306px !important;
    min-width: 306px !important;
    max-width: 306px !important;
    background: transparent !important;
}
"""
if st.session_state.sidebar_collapsed:
    sidebar_css = 'section[data-testid="stSidebar"] { display: none !important; }'

composer_left = "50%" if st.session_state.sidebar_collapsed else "calc(50% + 153px)"

selected_agent_css = f"""
.st-key-agent_{st.session_state.selected_agent} button {{
    background: linear-gradient(115deg, #315c83 0%, #244766 55%, #263b59 100%) !important;
    border-color: #83cafa !important;
    box-shadow: 0 0 0 1px rgba(131,202,250,.22), 0 7px 18px rgba(42,135,187,.20), inset 0 1px 0 rgba(255,255,255,.15) !important;
}}
"""

st.markdown(
f"""
<style>
:root {{
  --text: #edf4ff;
  --muted: #aabbd0;
  --blue: #83cafa;
  --teal: #73d8c7;
  --violet: #b6a3ff;
  --coral: #ff91a4;
}}

/* BACKGROUND: distinct but restrained cool tones */
.stApp {{
  background:
    radial-gradient(ellipse at 55% 2%, rgba(43,116,167,.24) 0%, transparent 36%),
    radial-gradient(ellipse at 91% 68%, rgba(113,83,165,.15) 0%, transparent 30%),
    radial-gradient(ellipse at 8% 82%, rgba(34,129,123,.12) 0%, transparent 29%),
    linear-gradient(130deg, #0a111c 0%, #111e2e 48%, #0c1624 100%) !important;
  color: var(--text) !important;
}}
html, body, [class*="css"] {{ color: var(--text); }}
header[data-testid="stHeader"] {{ background: transparent !important; }}
[data-testid="stToolbar"] {{ right: 1rem; }}

/* Real gap between sidebar and the working area */
.main .block-container {{
  width: 100% !important;
  max-width: 1420px !important;
  padding: 28px 58px 150px 66px !important;
}}

{sidebar_css}
section[data-testid="stSidebar"] > div:first-child {{
  background: transparent !important;
  padding: 22px 13px !important;
}}
section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"],
section[data-testid="stSidebar"] [data-testid="stSidebarContent"] {{
  min-height: calc(100vh - 44px) !important;
  display: flex !important;
  flex-direction: column !important;
  justify-content: center !important;
  padding: 0 !important;
  background: transparent !important;
}}
.st-key-sidebar_panel {{
  width: calc(100% - 12px) !important;
  max-width: 270px !important;
  height: auto !important;
  min-height: 0 !important;
  max-height: calc(100vh - 76px) !important;
  overflow-y: auto !important;
  box-sizing: border-box !important;
  margin: auto !important;
  padding: 15px 13px 13px !important;
  border: 1px solid rgba(122,164,201,.38) !important;
  border-radius: 20px !important;
  background:
    radial-gradient(circle at 12% 0%, rgba(79,157,192,.17), transparent 43%),
    radial-gradient(circle at 96% 100%, rgba(130,104,184,.12), transparent 38%),
    linear-gradient(155deg, #1a2d43 0%, #15263a 56%, #111f30 100%) !important;
  box-shadow: 0 16px 34px rgba(0,0,0,.32), inset 0 1px 0 rgba(255,255,255,.07) !important;
}}
.st-key-sidebar_panel [data-testid="stVerticalBlock"] {{ gap: .34rem !important; }}
.st-key-sidebar_panel hr {{ display: none !important; }}

/* Abstract connected-nodes emblem, not a GTA-style letter or robot */
.brand-mark {{
  width: 43px; height: 43px; display: flex; align-items: center; justify-content: center;
  flex: 0 0 43px; border-radius: 13px;
  background: linear-gradient(145deg, #315b7a 0%, #24415e 60%, #1c3048 100%);
  border: 1px solid rgba(143,204,231,.68);
  box-shadow: 0 6px 15px rgba(0,0,0,.24), 0 0 15px rgba(88,173,205,.14), inset 0 1px 0 rgba(255,255,255,.17);
}}
.brand-mark svg {{ width: 28px; height: 28px; display: block; }}
.brand-name {{ color: #f1f6ff; font-size: 16px; font-weight: 800; letter-spacing: 1.05px; }}
.st-key-collapse_sidebar {{ display: flex !important; justify-content: flex-end !important; }}
.st-key-collapse_sidebar button {{
  width: 29px !important; min-width: 29px !important; height: 29px !important; min-height: 29px !important;
  padding: 0 !important; border-radius: 50% !important; color: #c7e4f5 !important;
  background: rgba(105,157,190,.14) !important; border: 1px solid rgba(139,190,218,.3) !important;
}}
.team-heading {{
  color: #d6e6f5; font-size: 11px; font-weight: 800; letter-spacing: 1.2px;
  text-transform: uppercase; margin: 5px 3px 3px;
}}

/* Agent controls: compact and distinct from the background */
.st-key-agent_manager, .st-key-agent_dev, .st-key-agent_design {{ margin: 1px 0 !important; }}
.st-key-agent_manager button, .st-key-agent_dev button, .st-key-agent_design button {{
  width: 100% !important; min-height: 42px !important; height: auto !important;
  display: flex !important; justify-content: flex-start !important; text-align: left !important;
  white-space: pre-line !important; line-height: 1.25 !important;
  padding: 7px 10px !important; border-radius: 11px !important;
  color: #edf5ff !important;
  background: linear-gradient(112deg, #253c57 0%, #1e324a 60%, #1a2b41 100%) !important;
  border: 1px solid #405d79 !important;
  box-shadow: 0 3px 0 #0a1420, 0 5px 11px rgba(0,0,0,.18), inset 0 1px 0 rgba(255,255,255,.06) !important;
  font-size: 12.5px !important; font-weight: 650 !important;
  transition: transform .16s ease, border-color .16s ease, filter .16s ease !important;
}}
.st-key-agent_manager button:hover, .st-key-agent_dev button:hover, .st-key-agent_design button:hover {{
  transform: translateY(-1px); border-color: #83cafa !important; filter: brightness(1.1);
}}
{selected_agent_css}

/* Indicator line uses teal; selection remains blue */
.team-status {{ display: flex; align-items: center; gap: 8px; margin: 6px 2px 4px; padding: 5px 2px; color: #c7d9e9; font-size: 11.5px; font-weight: 650; }}
.heartbeat {{ width: 38px; height: 16px; flex: 0 0 38px; overflow: visible; }}
.heartbeat polyline {{ fill: none; stroke: #72d8c7; stroke-width: 2.2; stroke-linecap: round; stroke-linejoin: round; stroke-dasharray: 90; animation: pulseTrace 2s linear infinite; filter: drop-shadow(0 0 3px rgba(114,216,199,.46)); }}
@keyframes pulseTrace {{ 0% {{stroke-dashoffset:90;opacity:.5;}} 45% {{opacity:1;}} 100% {{stroke-dashoffset:0;opacity:.75;}} }}
.team-dot {{ width: 7px; height: 7px; border-radius: 50%; margin-left: auto; background: #7d90a5; }}
.team-dot.ok {{ background: #77d6a9; box-shadow: 0 0 8px rgba(119,214,169,.55); }}

/* Small accent utility buttons */
.st-key-reload_app, .st-key-clear_history {{ display: flex !important; justify-content: center !important; }}
.st-key-reload_app button, .st-key-clear_history button {{
  width: 34px !important; min-width: 34px !important; height: 32px !important; min-height: 32px !important;
  padding: 0 !important; border-radius: 9px !important; font-size: 16px !important; font-weight: 750 !important;
  transition: transform .16s ease, filter .16s ease !important;
}}
.st-key-reload_app button {{ color: #b9edff !important; background: linear-gradient(145deg,#267b94,#194b64) !important; border: 1px solid #5cb5cb !important; box-shadow: 0 3px 0 #0c2633, 0 5px 10px rgba(0,0,0,.22) !important; }}
.st-key-clear_history button {{ color: #ffd8df !important; background: linear-gradient(145deg,#984d64,#65364c) !important; border: 1px solid #d17d91 !important; box-shadow: 0 3px 0 #321b29, 0 5px 10px rgba(0,0,0,.22) !important; }}
.st-key-reload_app button:hover, .st-key-clear_history button:hover {{ transform: translateY(-1px); filter: brightness(1.12); }}

/* Centered AI TEAM title. History is a separate fixed circular button. */
.main-brand {{
  display: block; width: 100%; text-align: center;
  color: #f2f7ff; font-size: 27px; line-height: 1.2; font-weight: 850;
  letter-spacing: 2.4px; padding: 8px 0 9px; margin: 0 auto 31px;
  text-shadow: 0 3px 19px rgba(104,174,220,.2);
}}
.st-key-history_button {{
  position: fixed !important; top: 62px !important; right: 24px !important;
  z-index: 1005 !important; width: 38px !important; height: 38px !important;
  margin: 0 !important; display: flex !important; justify-content: center !important;
}}
.st-key-history_button > div {{ width: 38px !important; }}
.st-key-history_button button {{
  width: 36px !important; min-width: 36px !important; height: 36px !important; min-height: 36px !important;
  padding: 0 !important; border-radius: 50% !important; color: #e6f4ff !important; font-size: 16px !important;
  background: linear-gradient(145deg,#3a7192,#234560 75%) !important;
  border: 1px solid #83b8d6 !important;
  box-shadow: 0 3px 0 #0b1723, 0 6px 12px rgba(0,0,0,.24), inset 0 1px 0 rgba(255,255,255,.18) !important;
}}
.st-key-history_button button:hover {{ transform: translateY(-1px); filter: brightness(1.12); }}
.st-key-history_panel {{
  position: fixed !important; top: 106px !important; right: 24px !important;
  z-index: 1004 !important; width: min(340px, calc(100vw - 36px)) !important;
  max-height: 65vh !important; overflow-y: auto !important;
  padding: 14px 15px !important; border-radius: 15px !important;
  border: 1px solid #486783 !important;
  background: linear-gradient(150deg,#1b3048,#122236) !important;
  box-shadow: 0 15px 38px rgba(0,0,0,.4) !important;
}}

/* Welcome: keep the main heading, remove the small secondary line */
.welcome {{ text-align: center; padding: 67px 18px 50px; margin: 0 auto 18px; }}
.welcome h1 {{ color: #f0f6ff; font-size: 31px; font-weight: 750; margin: 0; letter-spacing: .1px; }}
.welcome p {{ display: none !important; }}

/* Message cards retain their existing content and behavior */
[data-testid="stChatMessage"] {{
  background: linear-gradient(145deg,rgba(30,50,73,.97),rgba(18,33,51,.98)) !important;
  border: 1px solid #405d79 !important; border-radius: 16px !important;
  padding: 13px 16px !important; margin: 0 0 12px !important;
  box-shadow: 0 7px 17px rgba(0,0,0,.17), inset 0 1px 0 rgba(255,255,255,.04) !important;
}}
[class*="st-key-message_user_"] {{
  background: linear-gradient(135deg,rgba(35,75,107,.96),rgba(25,49,74,.98)) !important;
  border: 1px solid #507fa5 !important; border-radius: 15px !important;
  padding: 11px 14px !important; box-shadow: 0 6px 16px rgba(0,0,0,.17) !important;
}}
[class*="st-key-message_assistant_"] {{
  background: linear-gradient(135deg,rgba(29,48,70,.98),rgba(18,32,49,.99)) !important;
  border: 1px solid #405b77 !important; border-radius: 15px !important;
  padding: 11px 14px !important; box-shadow: 0 6px 16px rgba(0,0,0,.16) !important;
}}
[class*="st-key-message_user_"] p, [class*="st-key-message_assistant_"] p {{ color: #edf4ff !important; }}
[data-testid="stCodeBlock"], [data-testid="stCodeBlock"] pre, [data-testid="stCodeBlock"] code {{ background: #0a1522 !important; color: #dcecff !important; }}
[data-testid="stCodeBlock"] {{ border: 1px solid #3b5c78 !important; border-radius: 11px !important; }}

/* Composer: centered in the available main area, with enough bottom/side gap */
.st-key-composer_bar {{
  position: fixed !important; left: {composer_left} !important; bottom: 22px !important;
  transform: translateX(-50%) !important; width: min(1060px, calc(100vw - 380px)) !important;
  z-index: 1002 !important; margin: 0 !important; padding: 0 !important;
}}
.st-key-composer_bar [data-testid="stHorizontalBlock"] {{ align-items: center !important; gap: 10px !important; }}
.st-key-composer_bar [data-testid="stColumn"] {{ min-width: 0 !important; }}
.st-key-message_form {{
  margin: 0 !important; padding: 6px 8px !important;
  border: 1px solid #557d9e !important; border-radius: 17px !important;
  background: linear-gradient(110deg,#213b56 0%,#192e45 56%,#202b46 100%) !important;
  box-shadow: 0 4px 0 #0b1723, 0 9px 21px rgba(0,0,0,.25), inset 0 1px 0 rgba(255,255,255,.08) !important;
}}
.st-key-message_form [data-testid="stTextInput"] input {{
  min-height: 38px; border: 0 !important; color: #f2f7ff !important;
  background: transparent !important; box-shadow: none !important; font-size: 13.5px !important;
}}
.st-key-message_form [data-testid="stTextInput"] input::placeholder {{ color: #b2c5d9 !important; }}
.st-key-message_form [data-testid="stTextInput"] label {{ display: none !important; }}
.st-key-message_form [data-testid="stFormSubmitButton"] button,
.st-key-add_files_popover button {{
  width: 35px !important; min-width: 35px !important; height: 35px !important; min-height: 35px !important;
  padding: 0 !important; border-radius: 50% !important; font-size: 18px !important; font-weight: 750 !important;
  transition: transform .16s ease, filter .16s ease !important;
}}
.st-key-message_form [data-testid="stFormSubmitButton"] button {{
  color: #fff !important; background: linear-gradient(145deg,#78c9f2,#347eaa) !important;
  border: 1px solid #a6dcf5 !important; box-shadow: 0 3px 0 #143a54, 0 6px 11px rgba(0,0,0,.25) !important;
}}
.st-key-add_files_popover button {{
  color: #d3fff5 !important; background: linear-gradient(145deg,#2b8d84,#1b5b60) !important;
  border: 1px solid #6bcabe !important; box-shadow: 0 3px 0 #10353a, 0 6px 11px rgba(0,0,0,.22) !important;
}}
.st-key-message_form [data-testid="stFormSubmitButton"] button:hover, .st-key-add_files_popover button:hover {{ transform: translateY(-1px); filter: brightness(1.12); }}
[data-testid="stPopoverBody"] {{ background: #172b40 !important; border: 1px solid #466681 !important; border-radius: 14px !important; }}
.stCaption {{ color: #a9bdd1 !important; }}

@media (max-width: 900px) {{
  section[data-testid="stSidebar"] {{ width: 286px !important; min-width: 286px !important; max-width: 286px !important; }}
  .main .block-container {{ padding: 18px 18px 130px !important; }}
  .st-key-composer_bar {{ left: 50% !important; width: calc(100vw - 36px) !important; bottom: 12px !important; }}
  .st-key-history_button {{ top: 12px !important; right: 12px !important; }}
  .st-key-history_panel {{ top: 55px !important; right: 12px !important; }}
  .welcome {{ padding: 48px 10px 35px; }}
  .welcome h1 {{ font-size: 25px; }}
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
# MAIN HEADER: TITLE CENTERED; HISTORY IS A SEPARATE ICON BUTTON
# ============================================================
st.markdown(
    '<div class="main-brand">AI TEAM</div>',
    unsafe_allow_html=True,
)

if st.button("◷", key="history_button", help="История переписки"):
    st.session_state.history_open = not st.session_state.history_open
    st.rerun()

if st.session_state.history_open:
    with st.container(key="history_panel"):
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
        
        '<h1>AI TEAM</h1>'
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
# COMPOSER: EXISTING FILE UPLOAD AND MESSAGE FORM, VISUALLY GROUPED
# ============================================================
with st.container(key="composer_bar"):
    plus_col, composer_col = st.columns([0.55, 9.45], vertical_alignment="center")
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
            input_col, send_col = st.columns([9, 0.55], vertical_alignment="center")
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
