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
        "name": "Менеджер",
        "role": "Управление",
        "color": "#A855F7",
        "placeholder": "Напиши менеджеру...",
    },
    {
        "key": "dev",
        "name": "Программист",
        "role": "Разработка",
        "color": "#3B82F6",
        "placeholder": "Поставь задачу программисту...",
    },
    {
        "key": "design",
        "name": "Дизайнер",
        "role": "Визуальные решения",
        "color": "#10B981",
        "placeholder": "Опиши задачу дизайнеру...",
    },
]

KEY_TO_AGENT = {a["key"]: a for a in AGENTS}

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

if "active_agents" not in st.session_state:
    st.session_state.active_agents = []

if "agent_status" not in st.session_state:
    st.session_state.agent_status = {
        "manager": "ready",
        "dev": "ready",
        "design": "ready",
    }

if "agent_status" not in st.session_state:
    st.session_state.agent_status = {
        "manager": "ready",
        "dev": "ready",
        "design": "ready",
    }


# =====================================================
# SVG АВАТАРЫ
# =====================================================

USER_AVATAR = """
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48">
    <defs>
        <linearGradient id="userGradient" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0%" stop-color="#EC4899"/>
            <stop offset="100%" stop-color="#7C3AED"/>
        </linearGradient>
    </defs>
    <rect width="48" height="48" rx="13" fill="url(#userGradient)"/>
    <circle cx="24" cy="17" r="8" fill="#FFFFFF"/>
    <path d="M9 42c1-9 7-14 15-14s14 5 15 14"
          fill="#FFFFFF"/>
    <circle cx="24" cy="17" r="8" fill="#FCE7F3"/>
    <path d="M16 18c0-6 3-10 8-10s8 4 8 10"
          fill="#FFFFFF"/>
</svg>
"""

AI_AVATAR = """
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48">
    <defs>
        <linearGradient id="aiGradient" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0%" stop-color="#A855F7"/>
            <stop offset="100%" stop-color="#4338CA"/>
        </linearGradient>
    </defs>
    <rect width="48" height="48" rx="13" fill="url(#aiGradient)"/>
    <path d="M24 5v6" stroke="#FFFFFF" stroke-width="2.5"
          stroke-linecap="round"/>
    <circle cx="24" cy="5" r="3" fill="#67E8F9"/>
    <rect x="7" y="12" width="34" height="29" rx="10"
          fill="#F8FAFC"/>
    <rect x="12" y="19" width="24" height="14" rx="5"
          fill="#312E81"/>
    <circle cx="18" cy="26" r="3" fill="#67E8F9"/>
    <circle cx="30" cy="26" r="3" fill="#67E8F9"/>
    <path d="M19 36h10" stroke="#7C3AED" stroke-width="3"
          stroke-linecap="round"/>
    <path d="M7 22H3M41 22h4" stroke="#FFFFFF"
          stroke-width="2.5" stroke-linecap="round"/>
</svg>
"""


# =====================================================
# CSS КАРТОЧЕК АГЕНТОВ
# =====================================================

agent_css = ""

for agent in AGENTS:
    key = agent["key"]
    color = agent["color"]
    selected = st.session_state.selected_agent == key
    status = st.session_state.agent_status.get(key, "ready")

    status_colors = {
        "ready": "#22C55E",
        "working": "#F59E0B",
        "error": "#EF4444",
    }

    status_color = status_colors.get(status, "#EF4444")

    if selected:
        radio_background = (
            f"radial-gradient(circle, {color} 0 4px, "
            f"#151F35 4.5px 7px, {color} 7.5px 8px, transparent 8.5px)"
        )
        selected_css = """
            background-color: #19243A !important;
        """
    else:
        radio_background = (
            "radial-gradient(circle, #151F35 0 5px, "
            "#475569 5.5px 7px, transparent 7.5px)"
        )
        selected_css = ""

    agent_css += f"""
    [class*="st-key-select_{key}"] button {{
        background-color: #151F35 !important;
        background-image: {radio_background};
        background-size: 18px 18px;
        background-position: 43px center;
        background-repeat: no-repeat;

        border: 1px solid #293650 !important;
        border-radius: 12px !important;
        min-height: 72px !important;
        width: 100% !important;
        padding: 12px 12px 12px 70px !important;

        color: #F1F5F9 !important;
        font-size: 14px !important;
        font-weight: 600 !important;
        text-align: left !important;

        white-space: normal !important;
        position: relative !important;
        overflow: visible !important;

        transition: all .2s ease !important;
        {selected_css}
    }}

    /* L-ОБРАЗНОЕ НЕОНОВОЕ СВЕЧЕНИЕ */

    [class*="st-key-select_{key}"] button::before {{
        content: "";
        position: absolute;
        top: 0;
        left: 0;
        width: 34%;
        height: 48%;
        border-top: 2px solid {color};
        border-left: 2px solid {color};
        border-right: none;
        border-bottom: none;
        border-top-left-radius: 11px;
        box-shadow: none !important;
        filter:
            drop-shadow(0 0 4px {color})
            drop-shadow(0 0 9px {color});
        pointer-events: none;
        z-index: 5;
    }}


    /* ИНДИКАТОР СОСТОЯНИЯ */

[class*="st-key-select_{key}"] button::after {{
    content: "";
    position: absolute;
    left: 13px;
    top: 50%;
    transform: translateY(-50%);
    width: 9px;
    height: 9px;
    border-radius: 50%;
    background: {status_color};
    box-shadow: 0 0 7px {status_color},
                0 0 13px {status_color}88;
    pointer-events: none;
    }}

    [class*="st-key-select_{key}"] button:hover {{
        background-color: #202D45 !important;
        border-color: {color} !important;
        filter: brightness(1.1);
    }}

    [class*="st-key-select_{key}"] button:focus {{
        outline: none !important;
        box-shadow:
            0 0 10px {color}66,
            0 0 18px {color}33 !important;
    }}
    """


# =====================================================
# ОСНОВНЫЕ СТИЛИ
# =====================================================

st.markdown(f"""
<style>

.stApp {{
    background: #0B1020 !important;
    color: #E2E8F0 !important;
}}

html, body, [class*="css"] {{
    color: #E2E8F0;
}}

header[data-testid="stHeader"] {{
    background: #0B1020 !important;
}}

.block-container {{
    max-width: 1250px;
    padding-top: 2rem;
    padding-bottom: 7rem;
}}


/* SIDEBAR */

[data-testid="stSidebar"] {{
    background: #10172A !important;
    border-right: 1px solid #293650 !important;
}}

[data-testid="stSidebar"] > div {{
    background: #10172A !important;
}}

[data-testid="stSidebar"] > div:first-child {{
    padding: 28px 18px !important;
}}


/* ЛОГОТИП */

.brand {{
    display: flex;
    align-items: center;
    gap: 12px;
    width: 100%;
    min-width: 0;
    margin: 0 0 30px;
    padding: 5px 0;
}}

.brand-icon {{
    width: 46px;
    height: 46px;
    min-width: 46px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: linear-gradient(145deg, #A855F7, #6D28D9);
    border: 1px solid #C084FC;
    border-radius: 13px;
    box-shadow:
        0 0 12px #A855F766,
        0 0 22px #A855F733;
}}

.brand-icon svg {{
    width: 37px;
    height: 37px;
    display: block;
}}

.brand-title {{
    color: #F8FAFC !important;
    font-size: 19px;
    font-weight: 800;
    letter-spacing: 1px;
    white-space: nowrap;
    line-height: 1.3;
    margin: 0;
}}

.team-heading {{
    color: #F8FAFC;
    font-size: 18px;
    font-weight: 700;
    margin: 28px 0 16px;
}}


/* КАРТОЧКИ АГЕНТОВ */

{agent_css}


/* КНОПКИ SIDEBAR */

.stButton > button {{
    border-radius: 10px !important;
    min-height: 42px !important;
    font-weight: 600 !important;
    transition: all .2s ease !important;
}}


/* ОЧИСТИТЬ */

[data-testid="stSidebar"] [data-testid="stHorizontalBlock"] > div:first-child button {{
    background: #7F1D2D !important;
    color: white !important;
    border: 1px solid #DC3545 !important;
}}


/* ПЕРЕЗАГРУЗКА */

[data-testid="stSidebar"] [data-testid="stHorizontalBlock"] > div:last-child button {{
    background: #1D4ED8 !important;
    color: white !important;
    border: 1px solid #3B82F6 !important;
}}

/* ПРИВЕТСТВИЕ */

.welcome {{
    text-align: center;
    padding: 75px 20px 65px;
}}

.welcome h1 {{
    font-size: 42px;
    font-weight: 700;
    color: #F8FAFC;
    margin-bottom: 12px;
}}

.welcome p {{
    font-size: 16px;
    color: #94A3B8;
}}


/* СООБЩЕНИЯ */

.message-row {{
    display: flex;
    align-items: flex-start;
    gap: 13px;
    margin: 0 0 15px 0;
    width: 100%;
}}

.message-avatar {{
    width: 42px;
    height: 42px;
    min-width: 42px;
    border-radius: 13px;
    overflow: hidden;
    box-shadow: 0 0 12px #A855F744;
    border: 1px solid #A78BFA;
}}

.message-avatar svg {{
    display: block;
    width: 100%;
    height: 100%;
}}

.message-avatar.user {{
    border-color: #F9A8D4;
    box-shadow: 0 0 12px #EC489966;
}}

.message-avatar.ai {{
    border-color: #C084FC;
    box-shadow: 0 0 12px #A855F766;
}}


/* КОНТЕЙНЕР СООБЩЕНИЯ */

[data-testid="stVerticalBlockBorderWrapper"] {{
    background: #151F35 !important;
    border: 1px solid #293650 !important;
    border-radius: 14px !important;
}}

[data-testid="stVerticalBlockBorderWrapper"] p {{
    color: #E2E8F0 !important;
}}


/* БЛОКИ КОДА */

[data-testid="stCodeBlock"],
[data-testid="stCode"],
.stCodeBlock {{
    background: #080F1D !important;
    border: 1px solid #263B5A !important;
    border-radius: 12px !important;
    overflow: hidden !important;
}}

[data-testid="stCodeBlock"] *,
[data-testid="stCode"] *,
.stCodeBlock * {{
    background-color: #080F1D !important;
}}

[data-testid="stCodeBlock"] pre,
[data-testid="stCodeBlock"] code,
[data-testid="stCode"] pre,
[data-testid="stCode"] code {{
    color: #DCE8F8 !important;
}}


/* КНОПКА КОПИРОВАНИЯ */

[data-testid="stCodeBlock"] button,
[data-testid="stCode"] button {{
    background: #14233A !important;
    color: #DCE8F8 !important;
    border: 1px solid #35425D !important;
    border-radius: 7px !important;
}}


/* ПОЛЕ ВВОДА */

[data-testid="stBottom"],
[data-testid="stBottom"] > div {{
    background: #0B1020 !important;
}}

[data-testid="stChatInput"] {{
    background: #151F35 !important;
    border: 1px solid #6D3CC3 !important;
    border-radius: 14px !important;
    box-shadow: 0 0 7px #A855F733 !important;
    transition: all .2s ease !important;
}}

[data-testid="stChatInput"] > div {{
    background: #151F35 !important;
    border-radius: 14px !important;
}}

[data-testid="stChatInput"] textarea {{
    background: transparent !important;
    color: #F1F5F9 !important;
    caret-color: #A855F7 !important;
}}

[data-testid="stChatInput"] textarea::placeholder {{
    color: #94A3B8 !important;
}}

[data-testid="stChatInput"]:focus-within {{
    border-color: #A855F7 !important;
    box-shadow:
        0 0 5px #A855F7,
        0 0 12px #A855F766,
        0 0 22px #A855F733 !important;
}}


/* КНОПКА ОТПРАВКИ */

[data-testid="stChatInput"] [data-testid="stBaseButton-element"],
[data-testid="stChatInputSubmitButton"],
[data-testid="stChatInput"] button[type="submit"] {{
    background-color: #059669 !important;
    background: #059669 !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 12px !important;
    outline: none !important;
    box-shadow: 0 0 12px rgba(16, 185, 129, 0.55) !important;
}}

[data-testid="stChatInput"] [data-testid="stBaseButton-element"] > div,
[data-testid="stChatInputSubmitButton"] > div,
[data-testid="stChatInput"] button[type="submit"] > div {{
    border: none !important;
    outline: none !important;
    box-shadow: none !important;
    background: transparent !important;
}}

[data-testid="stChatInput"] [data-testid="stBaseButton-element"] svg,
[data-testid="stChatInputSubmitButton"] svg,
[data-testid="stChatInput"] button[type="submit"] svg {{
    border: none !important;
    outline: none !important;
    box-shadow: none !important;
    background: transparent !important;
    color: #FFFFFF !important;
    fill: #FFFFFF !important;
}}


/* ЗЕЛЁНОЕ СВЕЧЕНИЕ КОГДА КНОПКА АКТИВНА ИЛИ ЕСТЬ ТЕКСТ */

[data-testid="stBottom"] [data-testid="stChatInput"]:has(textarea:not(:placeholder-shown)) button,
[data-testid="stBottom"] [data-testid="stChatInput"]:has(textarea:not(:placeholder-shown)) [data-testid="stChatInputSubmitButton"],
[data-testid="stBottom"] [data-testid="stChatInput"] button:not([disabled]):not([aria-disabled="true"]),
[data-testid="stBottom"] [data-testid="stChatInputSubmitButton"]:not([disabled]):not([aria-disabled="true"]),
[data-testid="stBottom"] [data-testid="stChatInput"]:focus-within button:not([disabled]):not([aria-disabled="true"]),
[data-testid="stBottom"] [data-testid="stChatInput"]:focus-within [data-testid="stChatInputSubmitButton"]:not([disabled]):not([aria-disabled="true"]) {{
    background: #059669 !important;
    background-color: #059669 !important;
    color: #FFFFFF !important;
    border: 1px solid #34D399 !important;
    box-shadow:
        0 0 5px #10B981,
        0 0 12px #10B981,
        0 0 22px #10B98188 !important;
}}

[data-testid="stBottom"] [data-testid="stChatInput"]:has(textarea:not(:placeholder-shown)) button:hover,
[data-testid="stBottom"] [data-testid="stChatInput"]:has(textarea:not(:placeholder-shown)) [data-testid="stChatInputSubmitButton"]:hover,
[data-testid="stBottom"] [data-testid="stChatInput"] button:not([disabled]):not([aria-disabled="true"]):hover,
[data-testid="stBottom"] [data-testid="stChatInputSubmitButton"]:not([disabled]):not([aria-disabled="true"]):hover {{
    background: #047857 !important;
    background-color: #047857 !important;
    border-color: #6EE7B7 !important;
    box-shadow:
        0 0 7px #10B981,
        0 0 16px #10B981,
        0 0 28px #10B981AA !important;
}}


/* УБИРАЕМ ЛИШНИЕ РАЗДЕЛИТЕЛИ */

hr {{
    display: none !important;
}}

.stCaption {{
    color: #94A3B8 !important;
}}

/* ФИНАЛЬНЫЙ ФИКС КНОПКИ ОТПРАВКИ */

[data-testid="stChatInputSubmitButton"],
[data-testid="stChatInput"] button[type="submit"] {{
    background: #059669 !important;
    border: none !important;
    border-radius: 12px !important;
    box-shadow: 0 0 12px rgba(16, 185, 129, 0.55) !important;
    outline: none !important;
}}

[data-testid="stChatInputSubmitButton"] svg,
[data-testid="stChatInput"] button[type="submit"] svg {{
    border: none !important;
    outline: none !important;
    box-shadow: none !important;
    background: transparent !important;
}}

/* КРУГЛАЯ КНОПКА СВОРАЧИВАНИЯ SIDEBAR */

[data-testid="stSidebarCollapseButton"],
[data-testid="stSidebarCollapsedControl"] {{
    opacity: 1 !important;
    visibility: visible !important;
    display: flex !important;
}}

[data-testid="stSidebarCollapseButton"] button,
[data-testid="stSidebarCollapsedControl"] button {{
    background: linear-gradient(135deg, #A855F7, #6D28D9) !important;
    color: #FFFFFF !important;

    width: 34px !important;
    height: 34px !important;
    min-width: 34px !important;
    min-height: 34px !important;

    padding: 0 !important;
    border: 1px solid #C084FC !important;
    border-radius: 50% !important;

    opacity: 1 !important;
    visibility: visible !important;

    box-shadow:
        0 0 8px #A855F766,
        0 0 14px #A855F744 !important;

    transition: all 0.2s ease !important;
}}

/* ИКОНКА */

[data-testid="stSidebarCollapseButton"] button svg,
[data-testid="stSidebarCollapsedControl"] button svg {{
    color: #FFFFFF !important;
    fill: #FFFFFF !important;
    width: 17px !important;
    height: 17px !important;
}}

/* НАВЕДЕНИЕ */

[data-testid="stSidebarCollapseButton"] button:hover,
[data-testid="stSidebarCollapsedControl"] button:hover {{
    background: linear-gradient(135deg, #C084FC, #7C3AED) !important;
    border-color: #E9D5FF !important;
    box-shadow:
        0 0 10px #A855F7,
        0 0 18px #A855F799 !important;
    transform: scale(1.08);
}}

/* ПРИНУДИТЕЛЬНЫЙ ФИОЛЕТОВЫЙ СТИЛЬ ДЛЯ СВЁРНУТОЙ ПАНЕЛИ */

[data-testid="stSidebarCollapsedControl"] {{
    opacity: 1 !important;
    visibility: visible !important;
}}

[data-testid="stSidebarCollapsedControl"] button,
[data-testid="stSidebarCollapsedControl"] button:hover,
[data-testid="stSidebarCollapsedControl"] button:focus,
[data-testid="stSidebarCollapsedControl"] button:active {{
    background: linear-gradient(135deg, #A855F7, #6D28D9) !important;
    background-color: #7C3AED !important;
    color: #FFFFFF !important;

    border: 1px solid #C084FC !important;
    border-radius: 50% !important;

    width: 34px !important;
    height: 34px !important;
    min-width: 34px !important;
    min-height: 34px !important;

    box-shadow: 0 0 8px #A855F766, 0 0 16px #A855F744 !important;
}}

[data-testid="stSidebarCollapsedControl"] button svg {{
    color: #FFFFFF !important;
    fill: #FFFFFF !important;
    stroke: #FFFFFF !important;
}}

/* КНОПКА ОТКРЫТИЯ СВЁРНУТОЙ ПАНЕЛИ */

[data-testid="stSidebarCollapsedControl"] {{
    background: linear-gradient(135deg, #A855F7, #6D28D9) !important;
    border: 1px solid #C084FC !important;
    border-radius: 50% !important;

    width: 34px !important;
    height: 34px !important;

    min-width: 34px !important;
    min-height: 34px !important;

    opacity: 1 !important;
    visibility: visible !important;

    box-shadow: 0 0 10px #A855F766 !important;
}}

[data-testid="stSidebarCollapsedControl"] button {{
    background: transparent !important;
    border: none !important;
    border-radius: 50% !important;

    width: 34px !important;
    height: 34px !important;

    color: white !important;
    padding: 0 !important;
    box-shadow: none !important;
}}

[data-testid="stSidebarCollapsedControl"] svg {{
    color: white !important;
    fill: white !important;
    stroke: white !important;
}}

[data-testid="stSidebarCollapsedControl"]:hover {{
    background: linear-gradient(135deg, #C084FC, #7C3AED) !important;
    box-shadow: 0 0 16px #A855F7 !important;
}}

/* КНОПКА ОТКРЫТИЯ СВЁРНУТОЙ ПАНЕЛИ */

header [data-testid="stSidebarCollapsedControl"] {{
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
}}

header [data-testid="stSidebarCollapsedControl"] button {{
    background: linear-gradient(135deg, #A855F7, #6D28D9) !important;
    background-color: #7C3AED !important;

    width: 34px !important;
    height: 34px !important;
    min-width: 34px !important;
    min-height: 34px !important;

    border: 1px solid #C084FC !important;
    border-radius: 50% !important;

    color: #FFFFFF !important;
    box-shadow: 0 0 10px #A855F766 !important;
    opacity: 1 !important;
}}

header [data-testid="stSidebarCollapsedControl"] button svg {{
    color: #FFFFFF !important;
    fill: #FFFFFF !important;
    stroke: #FFFFFF !important;
}}

</style>
""", unsafe_allow_html=True)


def render_agent_statuses():
    rules = []

    colors = {
        "ready": "#22C55E",
        "working": "#F59E0B",
        "error": "#EF4444",
    }

    for agent in AGENTS:
        key = agent["key"]
        status = st.session_state.agent_status.get(key, "ready")
        color = colors.get(status, "#EF4444")

        rules.append(f"""
            [class*="st-key-select_{key}"] button::after {{
                background: {color} !important;
                box-shadow: 0 0 7px {color},
                            0 0 13px {color}88 !important;
            }}
        """)

    st.markdown(
        
        "<style>" + "".join(rules) + "</style>",
        unsafe_allow_html=True,
    )


render_agent_statuses()

# =====================================================
# ОТОБРАЖЕНИЕ СООБЩЕНИЙ
# =====================================================

def display_message(content: str):
    parts = re.split(r"(```[\w+-]*\n.*?```)", content, flags=re.S)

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


def render_message(role, content, department=None):
    is_user = role == "user"

    avatar_svg = USER_AVATAR if is_user else AI_AVATAR
    avatar_class = "user" if is_user else "ai"

    avatar_col, message_col = st.columns(
        [0.65, 9.35],
        gap="small",
        vertical_alignment="top",
    )

    with avatar_col:
        st.markdown(
            f"""
            <div class="message-avatar {avatar_class}">
                {avatar_svg}
            </div>
            """,
            unsafe_allow_html=True,
        )

    with message_col:
        with st.container(border=True):
            if department and not is_user:
                st.caption(
                    DEPT_LABELS.get(department, department)
                )

            display_message(content)


# =====================================================
# SIDEBAR
# =====================================================

with st.sidebar:

    # ЛОГОТИП AI TEAM (компактная строка, чтобы парсер Markdown не превращал SVG в код)
    brand_html = (
        '<div class="brand">'
        '<div class="brand-icon">'
        '<svg viewBox="0 0 48 48" xmlns="http://www.w3.org/2000/svg">'
        '<defs><linearGradient id="robotFace" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0%" stop-color="#FFFFFF"/>'
        '<stop offset="100%" stop-color="#DDD6FE"/>'
        '</linearGradient></defs>'
        '<path d="M24 5V10" stroke="white" stroke-width="3" stroke-linecap="round"/>'
        '<circle cx="24" cy="5" r="3" fill="#FDE68A"/>'
        '<rect x="7" y="12" width="34" height="29" rx="10" fill="url(#robotFace)"/>'
        '<rect x="12" y="19" width="24" height="14" rx="5" fill="#6D28D9"/>'
        '<circle cx="18" cy="26" r="3" fill="#67E8F9"/>'
        '<circle cx="30" cy="26" r="3" fill="#67E8F9"/>'
        '<path d="M19 36H29" stroke="#6D28D9" stroke-width="3" stroke-linecap="round"/>'
        '<path d="M7 22H3M41 22H45" stroke="white" stroke-width="3" stroke-linecap="round"/>'
        '</svg>'
        '</div>'
        '<span class="brand-title">AI TEAM</span>'
        '</div>'
    )
    st.markdown(brand_html, unsafe_allow_html=True)

    st.markdown(
        '<div class="team-heading">Команда</div>',
        unsafe_allow_html=True,
    )

    # ВЫБОР АГЕНТА

    for agent in AGENTS:
        key = agent["key"]

        st.button(
            f"{agent['name']} · {agent['role']}",
            key=f"select_{key}",
            use_container_width=True,
            on_click=lambda k=key: setattr(
                st.session_state,
                "selected_agent",
                k,
            ),
        )

    st.write("")

    # КНОПКИ УПРАВЛЕНИЯ

    col1, col2 = st.columns(2)

    with col1:
        if st.button("Очистить", use_container_width=True):
            st.session_state.messages = []
            save_history([])
            st.rerun()

    with col2:
        if st.button("Перезагрузка", use_container_width=True):
            import agents
            import crew
            import manager

            importlib.reload(agents)
            importlib.reload(crew)
            importlib.reload(manager)

            st.rerun()


current_agent = KEY_TO_AGENT[st.session_state.selected_agent]


# =====================================================
# ПРИВЕТСТВИЕ
# =====================================================

st.markdown(
    """
    <div class="welcome">
        <h1>Команда ИИ</h1>
        <p>Поставьте задачу — команда поможет воплотить её в жизнь.</p>
    </div>
    """,
    unsafe_allow_html=True,
)


# =====================================================
# ИСТОРИЯ СООБЩЕНИЙ
# =====================================================

for message in st.session_state.messages:
    render_message(
        role=message["role"],
        content=message["content"],
        department=message.get("department"),
    )


# =====================================================
# ПОЛЕ ВВОДА И ОТПРАВКА
# =====================================================

submission = st.chat_input(
    current_agent["placeholder"],
    accept_file="multiple",
    file_type=["jpg", "jpeg", "png", "webp", "pdf", "txt"],
    max_upload_size=20,
    key="team_chat_input",
)

if submission:
    prompt = submission.text.strip()
    attachments = submission.files

    if prompt or attachments:
        if not prompt:
            prompt = "Проанализируй прикреплённые файлы."

        attachment_names = [uploaded.name for uploaded in attachments]
        user_content = prompt
        if attachment_names:
            user_content += "\n\n📎 Вложения: " + ", ".join(attachment_names)

        st.session_state.agent_status = {
            "manager": "working",
            "dev": "ready",
            "design": "ready",
        }

        render_agent_statuses()

        st.session_state.messages = append_message(
            st.session_state.messages,
            role="user",
            content=user_content,
            status="ok",
        )

        render_message(
            role="user",
            content=user_content,
        )

        with st.spinner("Менеджер обрабатывает задачу..."):
            try:
                import manager

                answer, department = manager.ask_manager_with_meta(
                    st.session_state.messages,
                    attachments=attachments,
                )

            except Exception as error:
                answer = f"Ошибка: {type(error).__name__}: {error}"
                department = "direct"

        import manager

        status = "error" if manager.is_error_message(answer) else "ok"

        if status == "error":
            st.session_state.agent_status["manager"] = "error"
        else:
            st.session_state.agent_status["manager"] = "ready"

            if department in ("programmer", "both"):
                st.session_state.agent_status["dev"] = "ready"

            if department in ("designer", "both"):
                st.session_state.agent_status["design"] = "ready"

        render_agent_statuses()

        render_message(
            role="assistant",
            content=answer,
            department=department,
        )

        st.session_state.messages = append_message(
            st.session_state.messages,
            role="assistant",
            content=answer,
            department=department,
            status=status,
        )

        st.rerun()
