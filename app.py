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
# CSS — только оформление интерфейса
# ============================================================
sidebar_width = 310
composer_left = "50%" if st.session_state.sidebar_collapsed else f"calc(50% + {sidebar_width // 2}px)"

selected_agent_css = f"""
.st-key-agent_{st.session_state.selected_agent} button {{
    background: linear-gradient(115deg, #315f89 0%, #264b70 56%, #243a59 100%) !important;
    border-color: #91d2ff !important;
    box-shadow: 0 0 0 1px rgba(145,210,255,.25), 0 8px 20px rgba(49,145,205,.23), inset 0 1px 0 rgba(255,255,255,.17) !important;
}}
"""

css = r"""
:root {
  --text: #edf4ff;
  --muted: #a8b9d0;
  --blue: #77c8ff;
  --teal: #72d8c5;
  --violet: #a99cff;
  --coral: #ff7593;
}

/* BACKGROUND: deep graphite-blue with separate cool accents */
.stApp {
  background:
    radial-gradient(ellipse at 53% 1%, rgba(47,119,174,.24) 0%, transparent 37%),
    radial-gradient(ellipse at 93% 63%, rgba(120,83,176,.15) 0%, transparent 31%),
    radial-gradient(ellipse at 8% 87%, rgba(35,142,132,.13) 0%, transparent 29%),
    linear-gradient(132deg, #080e18 0%, #101d2d 48%, #0b1421 100%) !important;
  color: var(--text) !important;
}
html, body, [class*="css"] { color: var(--text); }
header[data-testid="stHeader"] { background: transparent !important; }
[data-testid="stToolbar"] { right: 1rem; }

/* Main work area: real breathing room after the sidebar */
.main .block-container {
  width: 100% !important;
  max-width: 1480px !important;
  padding: 30px 62px 145px 68px !important;
}

/* Native sidebar is only a reserved rail; the panel itself floats separately */
/* collapsed sidebar state */
__SIDEBAR_STATE__
section[data-testid="stSidebar"] {
  width: 310px !important;
  min-width: 310px !important;
  max-width: 310px !important;
  background: transparent !important;
  border: 0 !important;
}
section[data-testid="stSidebar"] > div:first-child {
  width: 310px !important;
  min-width: 310px !important;
  padding: 0 !important;
  background: transparent !important;
}
section[data-testid="stSidebar"] [data-testid="stSidebarHeader"] {
  display: none !important;
}
section[data-testid="stSidebar"] [data-testid="stSidebarContent"],
section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {
  min-height: 100vh !important;
  padding: 0 !important;
  background: transparent !important;
}
.st-key-sidebar_panel {
  position: fixed !important;
  top: 50% !important;
  left: 20px !important;
  transform: translateY(-50%) !important;
  z-index: 1000 !important;
  width: 270px !important;
  min-width: 270px !important;
  max-width: 270px !important;
  height: auto !important;
  min-height: 0 !important;
  max-height: calc(100vh - 58px) !important;
  overflow-y: auto !important;
  box-sizing: border-box !important;
  margin: 0 !important;
  padding: 16px 14px 14px !important;
  border: 1px solid rgba(126,169,211,.44) !important;
  border-radius: 22px !important;
  background:
    radial-gradient(circle at 12% 0%, rgba(79,158,203,.19), transparent 43%),
    radial-gradient(circle at 95% 100%, rgba(137,103,195,.13), transparent 40%),
    linear-gradient(155deg, #192d46 0%, #14263b 56%, #101c2d 100%) !important;
  box-shadow: 0 19px 42px rgba(0,0,0,.38), inset 0 1px 0 rgba(255,255,255,.09) !important;
}
.st-key-sidebar_panel [data-testid="stVerticalBlock"] { gap: .36rem !important; }
.st-key-sidebar_panel hr { display: none !important; }

/* Logo */
.brand-mark {
  width: 44px; height: 44px; display: flex; align-items: center; justify-content: center;
  flex: 0 0 44px; border-radius: 14px;
  background: linear-gradient(145deg, #345d83 0%, #233f61 58%, #172b45 100%);
  border: 1px solid rgba(151,205,239,.74);
  box-shadow: 0 7px 17px rgba(0,0,0,.28), 0 0 17px rgba(88,173,221,.18), inset 0 1px 0 rgba(255,255,255,.2);
}
.brand-mark svg { width: 30px; height: 30px; display: block; }
.brand-name { color: #f1f6ff; font-size: 16px; font-weight: 820; letter-spacing: 1.05px; }
.st-key-collapse_sidebar { display: flex !important; justify-content: flex-end !important; }
.st-key-collapse_sidebar button {
  width: 30px !important; min-width: 30px !important; height: 30px !important; min-height: 30px !important;
  padding: 0 !important; border-radius: 50% !important; color: #cdeaff !important;
  background: linear-gradient(145deg, #29496b, #192e49) !important;
  border: 1px solid #587da2 !important;
  box-shadow: 0 3px 0 #0a1420, 0 5px 10px rgba(0,0,0,.23) !important;
}
.team-heading {
  color: #dce9f7; font-size: 11px; font-weight: 800; letter-spacing: 1.25px;
  text-transform: uppercase; margin: 7px 3px 3px;
}

/* Agents: concise cards, each has its own status hue */
.st-key-agent_manager, .st-key-agent_dev, .st-key-agent_design { margin: 1px 0 !important; }
.st-key-agent_manager button, .st-key-agent_dev button, .st-key-agent_design button {
  position: relative !important;
  width: 100% !important; min-height: 43px !important; height: auto !important;
  display: flex !important; justify-content: flex-start !important; text-align: left !important;
  white-space: pre-line !important; line-height: 1.27 !important;
  padding: 8px 10px 8px 31px !important; border-radius: 12px !important;
  color: #edf5ff !important;
  background: linear-gradient(112deg, #253c57 0%, #1e324a 60%, #192a40 100%) !important;
  border: 1px solid #405b77 !important;
  box-shadow: 0 3px 0 #0a1420, 0 5px 12px rgba(0,0,0,.2), inset 0 1px 0 rgba(255,255,255,.07) !important;
  font-size: 12.5px !important; font-weight: 650 !important;
  transition: transform .16s ease, border-color .16s ease, filter .16s ease !important;
}
.st-key-agent_manager button::before, .st-key-agent_dev button::before, .st-key-agent_design button::before {
  content: ""; position: absolute; left: 13px; top: 50%; transform: translateY(-50%);
  width: 7px; height: 7px; border-radius: 50%;
}
.st-key-agent_manager button::before { background: #63bdff; box-shadow: 0 0 8px rgba(99,189,255,.75); }
.st-key-agent_dev button::before { background: #aa9bff; box-shadow: 0 0 8px rgba(170,155,255,.65); }
.st-key-agent_design button::before { background: #65d4b4; box-shadow: 0 0 8px rgba(101,212,180,.65); }
.st-key-agent_manager button:hover, .st-key-agent_dev button:hover, .st-key-agent_design button:hover {
  transform: translateY(-1px); border-color: #85c8f2 !important; filter: brightness(1.1);
}
__SELECTED_AGENT_CSS__

/* Team status: animated blue pulse, green health indicator */
.team-status { display: flex; align-items: center; gap: 8px; margin: 7px 2px 4px; padding: 6px 2px; color: #cbdbea; font-size: 11.5px; font-weight: 650; }
.heartbeat { width: 39px; height: 17px; flex: 0 0 39px; overflow: visible; }
.heartbeat polyline {
  fill: none; stroke: #72c6ff; stroke-width: 2.2; stroke-linecap: round; stroke-linejoin: round;
  stroke-dasharray: 90; animation: pulseTrace 2s linear infinite;
  filter: drop-shadow(0 0 4px rgba(114,198,255,.58));
}
@keyframes pulseTrace { 0% {stroke-dashoffset:90;opacity:.5;} 45% {opacity:1;} 100% {stroke-dashoffset:0;opacity:.78;} }
.team-dot { width: 7px; height: 7px; border-radius: 50%; margin-left: auto; background: #71849b; }
.team-dot.ok { background: #71d7a8; box-shadow: 0 0 8px rgba(113,215,168,.66); }

/* Compact, unmistakably accented refresh and delete */
.st-key-reload_app, .st-key-clear_history { display: flex !important; justify-content: center !important; }
.st-key-reload_app button, .st-key-clear_history button {
  width: 35px !important; min-width: 35px !important; height: 33px !important; min-height: 33px !important;
  padding: 0 !important; border-radius: 10px !important; font-size: 16px !important; font-weight: 750 !important;
  transition: transform .16s ease, filter .16s ease !important;
}
.st-key-reload_app button {
  color: #c0efff !important; background: linear-gradient(145deg,#287c9d,#17475f) !important;
  border: 1px solid #61bed9 !important; box-shadow: 0 3px 0 #0c2634, 0 5px 11px rgba(0,0,0,.23) !important;
}
.st-key-clear_history button {
  color: #ffd9e0 !important; background: linear-gradient(145deg,#a34c68,#6b354c) !important;
  border: 1px solid #e0839a !important; box-shadow: 0 3px 0 #321b29, 0 5px 11px rgba(0,0,0,.23) !important;
}
.st-key-reload_app button:hover, .st-key-clear_history button:hover { transform: translateY(-1px); filter: brightness(1.13); }

/* Centered top title panel */
.main-brand {
  position: relative; display: flex; align-items: center; justify-content: center;
  width: 100%; min-height: 58px; box-sizing: border-box;
  margin: 2px 0 30px; padding: 10px 58px;
  border: 1px solid rgba(90,125,166,.48); border-radius: 24px;
  color: #f0f6ff; font-size: 23px; line-height: 1.2; font-weight: 820;
  letter-spacing: 1.5px; text-align: center;
  background: linear-gradient(110deg, rgba(20,31,50,.94), rgba(12,19,33,.96) 65%, rgba(20,26,47,.92));
  box-shadow: 0 9px 24px rgba(0,0,0,.23), inset 0 1px 0 rgba(255,255,255,.06);
  text-shadow: 0 3px 18px rgba(108,184,235,.2);
}
.main-brand::before {
  content: ""; position: absolute; left: 27px; top: 50%; transform: translateY(-50%);
  width: 10px; height: 10px; border-radius: 50%; background: #61c7ff;
  box-shadow: 0 0 8px #61c7ff, 0 0 17px rgba(97,199,255,.62);
}
.main-brand::after {
  content: ""; position: absolute; right: 0; top: 0; width: 19%; height: 100%;
  border-right: 1px solid rgba(111,159,207,.24); border-radius: 0 24px 24px 0;
  pointer-events: none;
}

/* History: a standalone small circle at the far right, not part of the title */
.st-key-expand_sidebar {
  position: fixed !important; top: 41px !important; left: 20px !important;
  z-index: 1100 !important; width: 37px !important; height: 37px !important; margin: 0 !important;
}
.st-key-expand_sidebar button {
  width: 36px !important; min-width: 36px !important; height: 36px !important; min-height: 36px !important;
  padding: 0 !important; border-radius: 50% !important; color: #e7f5ff !important; font-size: 18px !important;
  background: linear-gradient(145deg,#3a7197,#203f5d 75%) !important;
  border: 1px solid #82b8d8 !important;
  box-shadow: 0 3px 0 #0b1723, 0 7px 14px rgba(0,0,0,.28), inset 0 1px 0 rgba(255,255,255,.19) !important;
}
.st-key-history_button {
  position: fixed !important; top: 41px !important; right: 25px !important;
  z-index: 1100 !important; width: 37px !important; height: 37px !important; margin: 0 !important;
}
.st-key-history_button button {
  width: 36px !important; min-width: 36px !important; height: 36px !important; min-height: 36px !important;
  padding: 0 !important; border-radius: 50% !important; color: #e7f5ff !important; font-size: 16px !important;
  background: linear-gradient(145deg,#3a7197,#203f5d 75%) !important;
  border: 1px solid #82b8d8 !important;
  box-shadow: 0 3px 0 #0b1723, 0 7px 14px rgba(0,0,0,.28), inset 0 1px 0 rgba(255,255,255,.19) !important;
}
.st-key-history_button button:hover { transform: translateY(-1px); filter: brightness(1.13); }
.st-key-history_panel {
  position: fixed !important; top: 87px !important; right: 25px !important;
  z-index: 1099 !important; width: min(340px, calc(100vw - 36px)) !important;
  max-height: 62vh !important; overflow-y: auto !important;
  padding: 13px 15px !important; border-radius: 16px !important;
  border: 1px solid #4c6d8b !important;
  background: linear-gradient(150deg,#1b3049,#122237) !important;
  box-shadow: 0 16px 38px rgba(0,0,0,.42) !important;
}

/* Empty state: no duplicated AI TEAM title and no small "ready" subtitle */
.welcome { text-align: center; padding: 52px 18px 38px; margin: 0 auto 18px; }
.welcome-mark { width: 82px; height: 82px; margin: 0 auto 17px; display:flex; align-items:center; justify-content:center; }
.welcome-mark svg { width: 78px; height: 78px; filter: drop-shadow(0 0 17px rgba(103,174,237,.34)); }
.welcome h1 { color: #eef5ff; font-size: 30px; font-weight: 740; margin: 0; }
.welcome p { display: none !important; }

/* Message cards: user and assistant have separate blue tones */
[data-testid="stChatMessage"] {
  background: linear-gradient(145deg,rgba(29,49,73,.97),rgba(17,32,51,.98)) !important;
  border: 1px solid #405e7c !important; border-radius: 16px !important;
  padding: 13px 16px !important; margin: 0 0 12px !important;
  box-shadow: 0 7px 17px rgba(0,0,0,.18), inset 0 1px 0 rgba(255,255,255,.045) !important;
}
[class*="st-key-message_user_"] {
  background: linear-gradient(135deg,rgba(37,77,112,.98),rgba(24,50,78,.99)) !important;
  border: 1px solid #5687b2 !important; border-radius: 15px !important;
  padding: 11px 14px !important; box-shadow: 0 6px 16px rgba(0,0,0,.18) !important;
}
[class*="st-key-message_assistant_"] {
  background: linear-gradient(135deg,rgba(29,47,70,.98),rgba(17,31,49,.99)) !important;
  border: 1px solid #405c78 !important; border-radius: 15px !important;
  padding: 11px 14px !important; box-shadow: 0 6px 16px rgba(0,0,0,.17) !important;
}
[class*="st-key-message_user_"] p, [class*="st-key-message_assistant_"] p { color: #edf4ff !important; }
[data-testid="stCodeBlock"], [data-testid="stCodeBlock"] pre, [data-testid="stCodeBlock"] code { background: #091522 !important; color: #dcecff !important; }
[data-testid="stCodeBlock"] { border: 1px solid #3d5e7d !important; border-radius: 11px !important; }

/* Composer: fixed at bottom center of the main work area, with compact controls */
.st-key-composer_bar {
  position: fixed !important; left: __COMPOSER_LEFT__ !important; bottom: 22px !important;
  transform: translateX(-50%) !important; width: min(1080px, calc(100vw - 370px)) !important;
  z-index: 1050 !important; margin: 0 !important; padding: 0 !important;
}
.st-key-composer_bar [data-testid="stHorizontalBlock"] { align-items: center !important; gap: 10px !important; }
.st-key-composer_bar [data-testid="stColumn"] { min-width: 0 !important; }
.st-key-message_form {
  margin: 0 !important; padding: 6px 8px !important;
  border: 1px solid #587f9f !important; border-radius: 17px !important;
  background: linear-gradient(110deg,#203a56 0%,#192d45 57%,#222d49 100%) !important;
  box-shadow: 0 4px 0 #0b1723, 0 9px 21px rgba(0,0,0,.25), inset 0 1px 0 rgba(255,255,255,.09) !important;
}
.st-key-message_form [data-testid="stTextInput"] input {
  min-height: 38px; border: 0 !important; color: #f2f7ff !important;
  background: transparent !important; box-shadow: none !important; font-size: 13.5px !important;
}
.st-key-message_form [data-testid="stTextInput"] input::placeholder { color: #b2c5d9 !important; }
.st-key-message_form [data-testid="stTextInput"] label { display: none !important; }
.st-key-message_form [data-testid="stFormSubmitButton"] button,
.st-key-add_files_popover button {
  width: 35px !important; min-width: 35px !important; height: 35px !important; min-height: 35px !important;
  padding: 0 !important; border-radius: 50% !important; font-size: 18px !important; font-weight: 750 !important;
  transition: transform .16s ease, filter .16s ease !important;
}
.st-key-message_form [data-testid="stFormSubmitButton"] button {
  color: #fff !important; background: linear-gradient(145deg,#78c9f2,#347eaa) !important;
  border: 1px solid #a6dcf5 !important; box-shadow: 0 3px 0 #143a54, 0 6px 11px rgba(0,0,0,.25) !important;
}
.st-key-add_files_popover button {
  color: #d3fff5 !important; background: linear-gradient(145deg,#2b8d84,#1b5b60) !important;
  border: 1px solid #6bcabe !important; box-shadow: 0 3px 0 #10353a, 0 6px 11px rgba(0,0,0,.22) !important;
}
.st-key-message_form [data-testid="stFormSubmitButton"] button:hover, .st-key-add_files_popover button:hover { transform: translateY(-1px); filter: brightness(1.12); }
[data-testid="stPopoverBody"] { background: #172b40 !important; border: 1px solid #466681 !important; border-radius: 14px !important; }
.stCaption { color: #a9bdd1 !important; }

@media (max-width: 900px) {
  section[data-testid="stSidebar"] { width: 286px !important; min-width: 286px !important; max-width: 286px !important; }
  section[data-testid="stSidebar"] > div:first-child { width: 286px !important; min-width: 286px !important; }
  .st-key-sidebar_panel { left: 12px !important; width: 258px !important; min-width: 258px !important; max-width: 258px !important; }
  .main .block-container { padding: 18px 18px 130px !important; }
  .st-key-composer_bar { left: 50% !important; width: calc(100vw - 36px) !important; bottom: 12px !important; }
  .st-key-history_button { top: 12px !important; right: 12px !important; }
  .st-key-expand_sidebar { top: 12px !important; left: 12px !important; }
  .st-key-history_panel { top: 55px !important; right: 12px !important; }
  .main-brand { min-height: 52px; margin-bottom: 24px; font-size: 20px; }
  .welcome { padding: 42px 10px 30px; }
}
"""

sidebar_state_css = (
    'section[data-testid="stSidebar"] { display: none !important; }'
    if st.session_state.sidebar_collapsed else ""
)
css = css.replace("__SIDEBAR_STATE__", sidebar_state_css)
css = css.replace("__SELECTED_AGENT_CSS__", selected_agent_css)
css = css.replace("__COMPOSER_LEFT__", composer_left)
st.markdown(f"<style>\n{css}\n</style>", unsafe_allow_html=True)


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
                '<svg viewBox="0 0 48 48" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">'
                '<defs><linearGradient id="metalR" x1="0" y1="0" x2="1" y2="1">'
                '<stop offset="0" stop-color="#f1fbff"/><stop offset=".32" stop-color="#a9dfff"/>'
                '<stop offset=".68" stop-color="#649bd5"/><stop offset="1" stop-color="#e2eaff"/>'
                '</linearGradient></defs>'
                '<path d="M9 9h21c7 0 11 3.6 11 9.1 0 5.2-3.5 8.3-9.7 9.2L42 40H29.5L20 28.4h-4.1L13.4 40H3.5L9 9Zm8.3 7.7-1.2 4.4h12.3c2.9 0 4.4-.9 4.4-2.5 0-1.3-1.3-1.9-4-1.9H17.3Z" fill="url(#metalR)" stroke="#c8e8ff" stroke-width=".7" stroke-linejoin="round"/>'
                '<path d="m23 29 8.6 10.8" stroke="#7baddf" stroke-width="1.2" opacity=".9"/>'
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
                label = f"{agent['name']}\n{agent['role']}"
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
    if st.button("›", key="expand_sidebar", help="Развернуть панель"):
        st.session_state.sidebar_collapsed = False
        st.rerun()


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
        '<div class="welcome-mark">'
        '<svg viewBox="0 0 48 48" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">'
        '<defs><linearGradient id="heroR" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0" stop-color="#f1fbff"/><stop offset=".32" stop-color="#a9dfff"/>'
        '<stop offset=".68" stop-color="#649bd5"/><stop offset="1" stop-color="#e2eaff"/>'
        '</linearGradient></defs>'
        '<path d="M9 9h21c7 0 11 3.6 11 9.1 0 5.2-3.5 8.3-9.7 9.2L42 40H29.5L20 28.4h-4.1L13.4 40H3.5L9 9Zm8.3 7.7-1.2 4.4h12.3c2.9 0 4.4-.9 4.4-2.5 0-1.3-1.3-1.9-4-1.9H17.3Z" fill="url(#heroR)" stroke="#c8e8ff" stroke-width=".7" stroke-linejoin="round"/>'
        '</svg></div>'
        '<h1>Привет!</h1>'
        '</div>',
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
