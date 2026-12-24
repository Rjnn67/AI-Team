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


# Exact custom metallic mark sampled from the reference image.
BRAND_MARK_URI = "data:image/png;base64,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"
BRAND_MARK_HTML = f'<img class="brand-symbol" src="{BRAND_MARK_URI}" alt="AI Team" />'
AI_AVATAR_HTML = f'<div class="message-avatar ai">{BRAND_MARK_HTML}</div>'
USER_AVATAR_HTML = (
    '<div class="message-avatar user"><svg viewBox="0 0 48 48" aria-hidden="true">'
    '<circle cx="24" cy="16" r="9" fill="#b9d9ff"/>'
    '<path d="M7 42c1.4-10.2 7.4-15.2 17-15.2S39.6 31.8 41 42" fill="#8db9ff"/>'
    '</svg></div>'
)


# ============================================================
# CSS — только оформление интерфейса
# ============================================================
sidebar_width = 420
composer_left = "50%" if st.session_state.sidebar_collapsed else f"calc(50% + {sidebar_width // 2}px)"

selected_agent_css = f"""
.st-key-agent_{st.session_state.selected_agent} button {{
    background: linear-gradient(115deg, #315f89 0%, #264b70 56%, #243a59 100%) !important;
    border-color: #91d2ff !important;
    box-shadow: 0 0 0 1px rgba(145,210,255,.25), 0 8px 20px rgba(49,145,205,.23), inset 0 1px 0 rgba(255,255,255,.17) !important;
}}
"""
selected_main_agent_css = f"""
.st-key-main_agent_{st.session_state.selected_agent} button {{
    background:linear-gradient(145deg,#182b55,#111d3c) !important;
    border-color:#617de1 !important;
    color:#e3ebff !important;
    box-shadow:0 0 16px rgba(85,119,229,.17),inset 0 1px 0 rgba(255,255,255,.06) !important;
}}
"""

css = r"""
:root {
  --text: #edf3ff;
  --muted: #a8b5d0;
  --rail: 420px;
  --blue: #79baff;
  --violet: #9c91ff;
  --teal: #64d6be;
  --coral: #ff6688;
}

html, body { background:#050814 !important; color:var(--text); }
.stApp {
  background:
    radial-gradient(ellipse at 72% 8%, rgba(54,82,171,.20) 0%, transparent 38%),
    radial-gradient(ellipse at 92% 70%, rgba(97,67,174,.12) 0%, transparent 30%),
    radial-gradient(ellipse at 10% 86%, rgba(24,105,158,.12) 0%, transparent 32%),
    linear-gradient(135deg,#050813 0%,#090e1d 52%,#070b18 100%) !important;
  color:var(--text) !important;
}
html, body, [class*="css"] { color:var(--text); }
header[data-testid="stHeader"] { background:transparent !important; }
[data-testid="stToolbar"] { right:1rem; }

/* Outer desktop frame and top chrome from the reference. */
.app-window-frame {
  position:fixed; inset:26px 26px 24px 26px; z-index:0; pointer-events:none;
  border:1px solid rgba(107,119,174,.25); border-radius:30px;
  box-shadow:inset 0 1px 0 rgba(255,255,255,.025);
}
.window-chrome {
  position:fixed; top:27px; left:27px; right:27px; height:60px; z-index:1200;
  display:flex; align-items:center; justify-content:space-between;
  padding:0 19px; box-sizing:border-box;
  border-bottom:1px solid rgba(84,102,158,.25);
  background:linear-gradient(180deg,rgba(8,12,26,.78),rgba(8,12,26,.12));
  border-radius:28px 28px 0 0; pointer-events:none;
}
.window-brand { display:flex; align-items:center; gap:10px; color:#dce7ff; font-size:15px; font-weight:650; }
.window-brand .brand-symbol { width:29px; height:25px; object-fit:contain; }
.window-controls { display:flex; align-items:center; gap:35px; color:#d6dcf5; font-size:22px; line-height:1; opacity:.92; }
.window-controls span:last-child { font-size:25px; font-weight:300; }

/* Streamlit sidebar rail reserves space; the panel itself floats with margins. */
section[data-testid="stSidebar"] {
  width:420px !important; min-width:420px !important; max-width:420px !important;
  background:transparent !important; border:0 !important;
}
section[data-testid="stSidebar"] > div:first-child {
  width:420px !important; min-width:420px !important; padding:0 !important;
  background:transparent !important;
}
section[data-testid="stSidebar"] [data-testid="stSidebarHeader"] { display:none !important; }
section[data-testid="stSidebar"] [data-testid="stSidebarContent"],
section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {
  min-height:100vh !important; padding:0 !important; background:transparent !important;
}
__SIDEBAR_STATE__
.st-key-sidebar_panel {
  position:fixed !important; left:26px !important; top:50% !important;
  transform:translateY(-50%) !important; z-index:1100 !important;
  width:388px !important; min-width:388px !important; max-width:388px !important;
  height:auto !important; min-height:0 !important;
  max-height:calc(100vh - 150px) !important; overflow-y:auto !important;
  box-sizing:border-box !important; margin:0 !important;
  padding:22px 15px 18px !important;
  border:1px solid rgba(100,119,180,.53) !important; border-radius:31px !important;
  background:
    radial-gradient(ellipse at 12% 5%,rgba(61,99,184,.17),transparent 43%),
    radial-gradient(ellipse at 98% 95%,rgba(80,64,153,.13),transparent 36%),
    linear-gradient(150deg,#0d1429 0%,#0a1021 58%,#090f1f 100%) !important;
  box-shadow:0 20px 48px rgba(0,0,0,.46),inset 0 1px 0 rgba(255,255,255,.05) !important;
}
.st-key-sidebar_panel [data-testid="stVerticalBlock"] { gap:.55rem !important; }
.st-key-sidebar_panel [data-testid="stHorizontalBlock"] { align-items:center !important; }

/* The emblem is the same metallic symbol as the reference, not a Rockstar logo. */
.brand-symbol { display:block; width:100%; height:100%; object-fit:contain; }
.brand-mark { width:78px; height:62px; display:flex; align-items:center; justify-content:center; flex:0 0 78px; }
.brand-name { color:#e8edff; font-size:25px; line-height:1; font-weight:730; letter-spacing:.2px; white-space:nowrap; }
.st-key-collapse_sidebar { display:flex !important; justify-content:flex-end !important; }
.st-key-expand_sidebar { position:fixed !important; left:32px !important; top:108px !important; z-index:1150 !important; width:58px !important; }
.st-key-expand_sidebar button {
  width:58px !important; min-width:58px !important; height:58px !important; min-height:58px !important;
  padding:0 !important; border-radius:50% !important; color:#8fc4ff !important;
  background:radial-gradient(circle at 35% 25%,#243d73,#101a3b 74%) !important;
  border:1px solid #465eaa !important; box-shadow:0 0 18px rgba(78,111,231,.20),inset 0 1px 0 rgba(255,255,255,.11) !important;
  font-size:30px !important;
}
.st-key-collapse_sidebar button {
  width:58px !important; min-width:58px !important; height:58px !important; min-height:58px !important;
  padding:0 !important; border-radius:50% !important; color:#8fc4ff !important;
  background:radial-gradient(circle at 35% 25%,#243d73,#101a3b 74%) !important;
  border:1px solid #465eaa !important; box-shadow:0 0 18px rgba(78,111,231,.20),inset 0 1px 0 rgba(255,255,255,.11) !important;
  font-size:30px !important;
}
.team-heading { display:none !important; }

/* Agent cards: large cards from the reference, with icon, two-line label and status dot. */
.st-key-agent_manager, .st-key-agent_dev, .st-key-agent_design { margin:7px 0 !important; }
.st-key-agent_manager button, .st-key-agent_dev button, .st-key-agent_design button {
  position:relative !important; width:100% !important; min-height:94px !important; height:94px !important;
  display:flex !important; justify-content:flex-start !important; align-items:center !important;
  white-space:pre-line !important; text-align:left !important; line-height:1.48 !important;
  padding:12px 50px 12px 104px !important; border-radius:26px !important;
  color:#f0f3ff !important; font-size:17px !important; font-weight:650 !important;
  background:linear-gradient(120deg,rgba(17,23,43,.97),rgba(13,18,35,.98)) !important;
  border:1px solid rgba(88,99,146,.36) !important;
  box-shadow:0 8px 18px rgba(0,0,0,.19),inset 0 1px 0 rgba(255,255,255,.035) !important;
  transition:background .18s ease,border-color .18s ease,box-shadow .18s ease !important;
}
.st-key-agent_manager button::before, .st-key-agent_dev button::before, .st-key-agent_design button::before {
  content:""; position:absolute; left:25px; top:50%; transform:translateY(-50%);
  width:51px; height:51px; background-repeat:no-repeat; background-position:center; background-size:contain;
}
.st-key-agent_manager button::before {
  background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Ccircle cx='26' cy='21' r='11' fill='%237bbaff'/%3E%3Ccircle cx='44' cy='27' r='8' fill='%237bbaff'/%3E%3Cpath d='M7 54c1-12 8-19 19-19s18 7 19 19H7Zm35-17c9 0 15 6 16 17H49c0-7-2-12-7-17Z' fill='%237bbaff'/%3E%3C/svg%3E");
}
.st-key-agent_dev button::before {
  background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Cpath d='M23 12 5 32l18 20 5-5-13-15 13-15-5-5Zm18 0-5 5 13 15-13 15 5 5 18-20-18-20Z' fill='none' stroke='%237bbaff' stroke-width='6' stroke-linecap='round' stroke-linejoin='round'/%3E%3Cpath d='m36 8-9 48' stroke='%237bbaff' stroke-width='4' stroke-linecap='round'/%3E%3C/svg%3E");
}
.st-key-agent_design button::before {
  background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Cpath d='M32 6C16 6 5 17 5 32c0 14 10 25 24 25h5c5 0 8-4 8-8 0-3-2-5-2-8 0-3 3-5 7-5 7 0 12-5 12-12C59 14 47 6 32 6Z' fill='%237d9cf4'/%3E%3Ccircle cx='20' cy='23' r='4' fill='%230d1530'/%3E%3Ccircle cx='32' cy='17' r='4' fill='%230d1530'/%3E%3Ccircle cx='44' cy='23' r='4' fill='%230d1530'/%3E%3Ccircle cx='19' cy='37' r='4' fill='%230d1530'/%3E%3C/svg%3E");
}
.st-key-agent_manager button::after, .st-key-agent_dev button::after, .st-key-agent_design button::after {
  content:""; position:absolute; right:20px; top:50%; transform:translateY(-50%);
  width:15px; height:15px; border-radius:50%; background:#354263;
  box-shadow:0 0 0 1px rgba(160,177,226,.08);
}
.st-key-agent_manager button::after { background:#35aaff; box-shadow:0 0 13px rgba(53,170,255,.8); }
.st-key-agent_manager button:hover, .st-key-agent_dev button:hover, .st-key-agent_design button:hover {
  border-color:#607ac7 !important; filter:brightness(1.12);
}
.st-key-agent_manager button {
  background:linear-gradient(112deg,#17264a 0%,#111d3a 62%,#10182f 100%) !important;
  border-color:#627ce1 !important;
  box-shadow:0 0 0 1px rgba(92,124,237,.16),0 0 24px rgba(66,103,231,.17),inset 0 1px 0 rgba(255,255,255,.08) !important;
}
__SELECTED_AGENT_CSS__

/* Separator and active team status. */
.team-separator { height:1px; margin:18px 13px 12px; background:linear-gradient(90deg,transparent,rgba(112,128,184,.42),transparent); }
.team-status { display:flex; align-items:center; gap:15px; margin:7px 18px 10px; padding:10px 3px; color:#c6d0e8; font-size:15px; font-weight:500; }
.heartbeat { width:58px; height:30px; flex:0 0 58px; overflow:visible; }
.heartbeat polyline { fill:none; stroke:#70aaff; stroke-width:2.5; stroke-linecap:round; stroke-linejoin:round; stroke-dasharray:none; animation:pulseGlow 1.8s ease-in-out infinite; filter:drop-shadow(0 0 5px rgba(79,151,255,.7)); }
@keyframes pulseGlow { 0%,100% {opacity:.72;} 50% {opacity:1;} }
.team-dot { width:12px; height:12px; border-radius:50%; margin-left:auto; background:#3b4767; }
.team-dot.ok { background:#58d8a5; box-shadow:0 0 12px rgba(88,216,165,.75); }

/* Refresh and trash are distinct, icon-only controls. */
.st-key-reload_app, .st-key-clear_history { display:flex !important; justify-content:center !important; }
.st-key-reload_app button, .st-key-clear_history button {
  width:140px !important; max-width:100% !important; min-width:0 !important;
  height:58px !important; min-height:58px !important; padding:0 !important;
  border-radius:30px !important; font-size:27px !important; font-weight:700 !important;
  background:linear-gradient(145deg,#111a31,#0b1224) !important;
  border:1px solid rgba(83,99,153,.38) !important;
  box-shadow:0 7px 16px rgba(0,0,0,.22),inset 0 1px 0 rgba(255,255,255,.05) !important;
}
.st-key-reload_app button { color:#ff6389 !important; }
.st-key-clear_history button { color:#ff6389 !important; font-size:0 !important; position:relative !important; display:flex !important; align-items:center !important; justify-content:center !important; }
.st-key-clear_history button::before { content:""; display:block; width:15px; height:17px; margin-top:7px; border:2px solid #ff6389; border-top:0; border-radius:0 0 3px 3px; }
.st-key-clear_history button::after { content:""; position:absolute; width:21px; height:3px; top:calc(50% - 13px); left:50%; transform:translateX(-50%); border-radius:2px; background:#ff6389; box-shadow:0 -4px 0 -1px #ff6389; }

/* Main workspace frame. The work area is clearly separated from the left panel. */
section.main { position:relative !important; z-index:1 !important; }
section.main::before {
  content:""; position:fixed; left:__MAIN_LEFT__ !important; right:26px !important;
  top:88px !important; bottom:54px !important; z-index:-1 !important; pointer-events:none;
  border:1px solid rgba(83,101,164,.31); border-radius:32px;
  background:
    radial-gradient(ellipse at 52% 0%,rgba(44,68,145,.11),transparent 42%),
    linear-gradient(150deg,rgba(9,14,29,.74),rgba(5,9,20,.86));
  box-shadow:0 20px 48px rgba(0,0,0,.22),inset 0 1px 0 rgba(255,255,255,.025);
}
.main .block-container {
  position:relative !important; z-index:2 !important;
  width:100% !important; max-width:none !important; box-sizing:border-box !important;
  padding:88px 26px 150px 28px !important;
}

/* Main top title is centered; history is an independent round button. */
.main-brand {
  position:relative; isolation:isolate; display:flex; align-items:center; justify-content:center;
  width:100%; min-height:70px; box-sizing:border-box;
  margin:0 0 20px; padding:10px 75px;
  border:0; border-radius:0;
  color:#edf2ff; font-size:23px; line-height:1.2; font-weight:720;
  letter-spacing:.3px; text-align:center;
  background:transparent; box-shadow:none;
}
.main-brand::before {
  content:""; position:absolute; z-index:-1; left:-28px; top:0;
  width:min(835px, calc(100% - 155px)); height:70px;
  border:1px solid rgba(79,98,160,.45); border-radius:27px;
  background:linear-gradient(105deg,rgba(18,26,53,.96),rgba(9,14,30,.97) 67%,rgba(20,24,48,.95));
  box-shadow:0 9px 26px rgba(0,0,0,.25),inset 0 1px 0 rgba(255,255,255,.07);
  clip-path:polygon(0 0,100% 0,91% 100%,7% 100%,0 72%);
}
.main-brand .status-orb {
  position:absolute; left:0; top:50%; transform:translateY(-50%);
  width:19px; height:19px; border-radius:50%; background:#329aff;
  border:1px solid #75c7ff; box-shadow:0 0 12px rgba(48,153,255,.8),0 0 25px rgba(48,153,255,.42);
}
.st-key-history_button { position:fixed !important; top:109px !important; right:52px !important; z-index:1150 !important; width:74px !important; height:74px !important; margin:0 !important; }
.st-key-history_button button {
  width:74px !important; min-width:74px !important; height:74px !important; min-height:74px !important;
  padding:0 !important; border-radius:50% !important; color:#a9c2ff !important; font-size:32px !important;
  background:radial-gradient(circle at 33% 23%,#243866,#101733 73%) !important;
  border:1px solid #5368b5 !important; box-shadow:0 0 19px rgba(75,105,218,.19),inset 0 1px 0 rgba(255,255,255,.11) !important;
}
.st-key-history_button button:hover { filter:brightness(1.15); }
.st-key-history_panel { position:fixed !important; top:184px !important; right:47px !important; z-index:1149 !important; width:min(340px,calc(100vw - 40px)) !important; max-height:60vh !important; overflow-y:auto !important; padding:14px 16px !important; border:1px solid #5368a8 !important; border-radius:18px !important; background:linear-gradient(150deg,#182448,#0e1730) !important; box-shadow:0 16px 38px rgba(0,0,0,.46) !important; }

/* Welcome section, centered in the actual work area. */
.welcome { text-align:center; padding:16px 12px 7px; margin:0 auto 8px; }
.welcome-mark { width:100px; height:78px; margin:0 auto 17px; display:flex; align-items:center; justify-content:center; }
.welcome-mark .brand-symbol { width:100%; height:100%; filter:drop-shadow(0 0 17px rgba(104,149,255,.36)); }
.welcome h1 { color:#e7eaff; font-size:36px; line-height:1.2; font-weight:760; margin:0 0 8px; }
.welcome p { color:#a6a5d0; font-size:21px; line-height:1.35; margin:0; }
.st-key-main_agent_manager, .st-key-main_agent_dev, .st-key-main_agent_design { display:flex !important; justify-content:center !important; }
.st-key-main_agent_manager button, .st-key-main_agent_dev button, .st-key-main_agent_design button {
  width:100% !important; min-height:52px !important; height:52px !important;
  border-radius:28px !important; padding:0 15px !important; color:#bac5e7 !important;
  background:linear-gradient(145deg,#111a34,#0b1226) !important;
  border:1px solid rgba(83,99,155,.43) !important; font-size:15px !important;
  box-shadow:inset 0 1px 0 rgba(255,255,255,.045) !important;
}
__SELECTED_MAIN_AGENT_CSS__

/* Conversation bubbles and avatars. */
.message-avatar { width:76px; height:76px; border-radius:50%; display:flex; align-items:center; justify-content:center; box-sizing:border-box; }
.message-avatar.ai { border:1px solid #536da9; background:radial-gradient(circle at 35% 22%,#1d3157,#080f21 73%); box-shadow:0 0 16px rgba(91,130,225,.17),inset 0 1px 0 rgba(255,255,255,.1); }
.message-avatar.ai .brand-symbol { width:50px; height:40px; }
.message-avatar.user { width:58px; height:58px; border:1px solid #87b8ff; background:radial-gradient(circle at 35% 20%,#4773b3,#122347 76%); box-shadow:0 0 15px rgba(84,139,234,.19),inset 0 1px 0 rgba(255,255,255,.13); }
.message-avatar.user svg { width:42px; height:42px; }
[class*="st-key-message_user_"], [class*="st-key-message_assistant_"] {
  width:fit-content !important; max-width:100% !important; min-width:0 !important;
  border-radius:23px !important; padding:15px 20px !important;
  box-shadow:0 8px 22px rgba(0,0,0,.22),inset 0 1px 0 rgba(255,255,255,.045) !important;
}
[class*="st-key-message_user_"] { background:linear-gradient(135deg,rgba(35,49,105,.98),rgba(18,27,64,.99)) !important; border:1px solid #576fca !important; }
[class*="st-key-message_assistant_"] { background:linear-gradient(135deg,rgba(23,28,49,.98),rgba(14,19,36,.99)) !important; border:1px solid #46527c !important; }
[class*="st-key-message_user_"] p, [class*="st-key-message_assistant_"] p { color:#edf2ff !important; font-size:16px !important; }
[data-testid="stCodeBlock"], [data-testid="stCodeBlock"] pre, [data-testid="stCodeBlock"] code { background:#080e1b !important; color:#dce8ff !important; }
[data-testid="stCodeBlock"] { border:1px solid #3b4a77 !important; border-radius:13px !important; }

/* Bottom composer is centered against the main pane, not the entire browser window. */
.st-key-composer_bar {
  position:fixed !important; left:__COMPOSER_LEFT__ !important; bottom:clamp(30px,8.4vh,86px) !important;
  transform:translateX(-50%) !important; width:min(1020px,calc(100vw - 520px)) !important;
  z-index:1120 !important; margin:0 !important; padding:0 !important;
}
.st-key-composer_bar [data-testid="stHorizontalBlock"] { align-items:center !important; gap:13px !important; }
.st-key-composer_bar [data-testid="stColumn"] { min-width:0 !important; }
.st-key-message_form { margin:0 !important; padding:0 !important; border:0 !important; background:transparent !important; box-shadow:none !important; }
.st-key-message_form [data-testid="stHorizontalBlock"] { gap:12px !important; align-items:center !important; }
.st-key-message_form [data-testid="stTextInput"] {
  box-sizing:border-box !important; min-height:80px !important; padding:10px 19px !important;
  border:1px solid #4c5c9b !important; border-radius:42px !important;
  background:linear-gradient(110deg,#111a33,#0d1428 56%,#171b37) !important;
  box-shadow:0 7px 18px rgba(0,0,0,.27),inset 0 1px 0 rgba(255,255,255,.055) !important;
}
.st-key-message_form [data-testid="stTextInput"] input {
  min-height:54px !important; border:0 !important; color:#edf2ff !important;
  background:transparent !important; box-shadow:none !important; font-size:17px !important;
}
.st-key-message_form [data-testid="stTextInput"] input::placeholder { color:#8992b4 !important; }
.st-key-message_form [data-testid="stTextInput"] label { display:none !important; }
.st-key-message_form [data-testid="stFormSubmitButton"] button,
.st-key-add_files_popover button {
  width:84px !important; min-width:84px !important; height:84px !important; min-height:84px !important;
  padding:0 !important; border-radius:50% !important; font-size:34px !important; font-weight:750 !important;
  transition:filter .16s ease,transform .16s ease !important;
}
.st-key-message_form [data-testid="stFormSubmitButton"] button {
  color:#dceaff !important; background:radial-gradient(circle at 35% 22%,#315ca4,#101c43 74%) !important;
  border:1px solid #627fc8 !important; box-shadow:0 0 17px rgba(74,112,225,.2),inset 0 1px 0 rgba(255,255,255,.16) !important;
}
.st-key-add_files_popover button {
  color:#dceaff !important; background:radial-gradient(circle at 35% 22%,#315ca4,#101c43 74%) !important;
  border:1px solid #627fc8 !important; box-shadow:0 0 17px rgba(74,112,225,.2),inset 0 1px 0 rgba(255,255,255,.16) !important;
}
.st-key-message_form [data-testid="stFormSubmitButton"] button:hover,
.st-key-add_files_popover button:hover { transform:translateY(-1px); filter:brightness(1.15); }
[data-testid="stPopoverBody"] { background:#141d3a !important; border:1px solid #5367a6 !important; border-radius:16px !important; }
.stCaption { color:#a8b5d0 !important; }

@media (max-width:1100px) {
  section[data-testid="stSidebar"] { width:300px !important; min-width:300px !important; max-width:300px !important; }
  section[data-testid="stSidebar"] > div:first-child { width:300px !important; min-width:300px !important; }
  .st-key-sidebar_panel { left:14px !important; width:272px !important; min-width:272px !important; max-width:272px !important; padding:17px 10px !important; }
  .st-key-agent_manager button, .st-key-agent_dev button, .st-key-agent_design button { min-height:76px !important; height:76px !important; padding-left:78px !important; font-size:14px !important; }
  .st-key-agent_manager button::before, .st-key-agent_dev button::before, .st-key-agent_design button::before { left:17px; width:40px; height:40px; }
  .main .block-container { padding:88px 18px 130px 18px !important; }
  section.main::before { left:318px !important; right:14px !important; }
  .st-key-composer_bar { left:calc(50% + 150px) !important; width:calc(100vw - 350px) !important; bottom:24px !important; }
  .st-key-history_button { top:104px !important; right:27px !important; width:58px !important; height:58px !important; }
  .st-key-history_button button { width:58px !important; min-width:58px !important; height:58px !important; min-height:58px !important; }
}
@media (max-width:760px) {
  section[data-testid="stSidebar"] { width:0 !important; min-width:0 !important; max-width:0 !important; }
  section[data-testid="stSidebar"] > div:first-child { display:none !important; }
  .st-key-sidebar_panel { left:12px !important; width:min(330px,calc(100vw - 24px)) !important; min-width:0 !important; max-width:none !important; }
  .main .block-container { padding:88px 14px 110px !important; }
  section.main::before { left:12px !important; right:12px !important; top:88px !important; bottom:16px !important; }
  .st-key-composer_bar { left:50% !important; width:calc(100vw - 34px) !important; bottom:18px !important; }
  .st-key-composer_bar [data-testid="stHorizontalBlock"] { gap:7px !important; }
  .st-key-message_form [data-testid="stTextInput"] { min-height:62px !important; padding:5px 12px !important; }
  .st-key-message_form [data-testid="stTextInput"] input { min-height:45px !important; font-size:14px !important; }
  .st-key-message_form [data-testid="stFormSubmitButton"] button, .st-key-add_files_popover button { width:52px !important; min-width:52px !important; height:52px !important; min-height:52px !important; }
  .st-key-history_button { top:104px !important; right:23px !important; }
  .main-brand { min-height:60px; font-size:19px; }
  .welcome-mark { width:78px; height:62px; }
  .welcome h1 { font-size:27px; }
  .welcome p { font-size:16px; }
  .message-avatar { width:44px; height:44px; }
  .message-avatar.user { width:44px; height:44px; }
  .message-avatar.ai .brand-symbol { width:31px; height:24px; }
  .message-avatar.user svg { width:26px; height:26px; }
  .app-window-frame { inset:12px; border-radius:22px; }
  .window-chrome { top:13px; left:13px; right:13px; height:48px; }
  .window-controls { gap:16px; }
}
"""

sidebar_state_css = (
    'section[data-testid="stSidebar"] { display:none !important; width:0 !important; min-width:0 !important; max-width:0 !important; }'
    if st.session_state.sidebar_collapsed else ""
)
css = css.replace("__SIDEBAR_STATE__", sidebar_state_css)
css = css.replace("__SELECTED_AGENT_CSS__", selected_agent_css)
css = css.replace("__SELECTED_MAIN_AGENT_CSS__", selected_main_agent_css)
css = css.replace("__COMPOSER_LEFT__", composer_left)
css = css.replace("__MAIN_LEFT__", "28px" if st.session_state.sidebar_collapsed else f"{sidebar_width + 28}px")
st.markdown(f"<style>\n{css}\n</style>", unsafe_allow_html=True)
st.markdown(
    '<div class="app-window-frame"></div>'
    '<div class="window-chrome">'
    '<div class="window-brand">' + BRAND_MARK_HTML + '<span>AI Team</span></div>'
    '<div class="window-controls"><span>—</span><span>□</span><span>×</span></div>'
    '</div>',
    unsafe_allow_html=True,
)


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
                    '<div class="brand-mark">' + BRAND_MARK_HTML + '</div>',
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
                label = f"{agent['name']}\n{agent['role']}"
                if st.button(
                    label,
                    key=f"agent_{agent['key']}",
                    use_container_width=True,
                ):
                    st.session_state.selected_agent = agent["key"]
                    st.rerun()

            st.markdown('<div class="team-separator"></div>', unsafe_allow_html=True)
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
                if st.button("↻", key="reload_app", help="Перезагрузить систему", use_container_width=True):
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
                if st.button(" ", key="clear_history", help="Очистить переписку", use_container_width=True):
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
    '<div class="main-brand"><span class="status-orb"></span><span>AI Team</span></div>',
    unsafe_allow_html=True,
)

if st.button("⟲", key="history_button", help="История переписки"):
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

st.markdown(
    '<div class="welcome">'
    '<div class="welcome-mark">' + BRAND_MARK_HTML + '</div>'
    '<h1>Привет, Rufin!</h1>'
    '<p>Твоя AI команда готова помочь</p>'
    '</div>',
    unsafe_allow_html=True,
)

pill_spacer, pill_manager, pill_dev, pill_design, pill_spacer_end = st.columns(
    [0.80, 0.83, 0.78, 1.05, 0.80],
    gap="small",
)
with pill_manager:
    if st.button("●  Управление", key="main_agent_manager", use_container_width=True):
        st.session_state.selected_agent = "manager"
        st.rerun()
with pill_dev:
    if st.button("●  Разработка", key="main_agent_dev", use_container_width=True):
        st.session_state.selected_agent = "dev"
        st.rerun()
with pill_design:
    if st.button("●  Визуальные решения", key="main_agent_design", use_container_width=True):
        st.session_state.selected_agent = "design"
        st.rerun()

for message_index, message in enumerate(st.session_state.messages):
    role = message.get("role", "assistant")
    if role == "user":
        left_space, message_col, avatar_col = st.columns([4.56, 4.55, 0.89], gap="small", vertical_alignment="center")
        with message_col:
            with st.container(key=f"message_user_{message_index}"):
                display_message(message.get("content", ""))
        with avatar_col:
            st.markdown(USER_AVATAR_HTML, unsafe_allow_html=True)
    else:
        avatar_col, message_col, right_space = st.columns([0.85, 4.6, 4.55], gap="small", vertical_alignment="center")
        with avatar_col:
            st.markdown(AI_AVATAR_HTML, unsafe_allow_html=True)
        with message_col:
            with st.container(key=f"message_assistant_{message_index}"):
                display_message(message.get("content", ""))


# ============================================================
# COMPOSER: EXISTING FILE UPLOAD AND MESSAGE FORM, VISUALLY GROUPED
# ============================================================
with st.container(key="composer_bar"):
    plus_col, composer_col = st.columns([0.86, 9.14], vertical_alignment="center")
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
            input_col, send_col = st.columns([7.9, 1.1], vertical_alignment="center")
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
