import importlib
import re

import streamlit as st

from storage import append_message, load_history, save_history


st.set_page_config(
    page_title="AI Team",
    page_icon="R",
    layout="wide",
)


# =====================================================
# АГЕНТЫ
# =====================================================

AGENTS = [
    {
        "key": "manager",
        "name": "Менеджер",
        "role": "Управление",
        "color": "#8B9CC7",
        "placeholder": "Напиши менеджеру...",
    },
    {
        "key": "dev",
        "name": "Программист",
        "role": "Разработка",
        "color": "#5796E8",
        "placeholder": "Поставь задачу программисту...",
    },
    {
        "key": "design",
        "name": "Дизайнер",
        "role": "Визуальные решения",
        "color": "#55B99A",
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


# =====================================================
# СОСТОЯНИЕ ПРИЛОЖЕНИЯ
# =====================================================

if "messages" not in st.session_state:
    st.session_state.messages = load_history()

if "selected_agent" not in st.session_state:
    st.session_state.selected_agent = "manager"

if "active_agents" not in st.session_state:
    st.session_state.active_agents = []

if "show_history" not in st.session_state:
    st.session_state.show_history = True


# =====================================================
# АВАТАРЫ
# =====================================================

USER_AVATAR = """
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48">
    <defs>
        <linearGradient id="userGradient" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0%" stop-color="#6689C8"/>
            <stop offset="100%" stop-color="#354D79"/>
        </linearGradient>
    </defs>
    <rect width="48" height="48" rx="13" fill="url(#userGradient)"/>
    <circle cx="24" cy="17" r="8" fill="#F4F7FC"/>
    <path d="M9 42c1-9 7-14 15-14s14 5 15 14" fill="#F4F7FC"/>
</svg>
"""

AI_AVATAR = """
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48">
    <defs>
        <linearGradient id="aiGradient" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0%" stop-color="#6386C5"/>
            <stop offset="100%" stop-color="#344D7A"/>
        </linearGradient>
    </defs>
    <rect width="48" height="48" rx="13" fill="url(#aiGradient)"/>
    <path d="M13 35 19 12h6l10 23h-7l-2-6h-7l-1.5 6z"
          fill="#F4F7FC"/>
    <path d="M20 24h5" stroke="#344D7A" stroke-width="2.2"
          stroke-linecap="round"/>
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

    if selected:
        indicator = color
        selected_css = """
            background: #1B2940 !important;
            border-color: #52698F !important;
        """
    else:
        indicator = "#65738B"
        selected_css = ""

    agent_css += f"""
    [class*="st-key-select_{key}"] button {{
        position: relative !important;
        width: 100% !important;
        min-height: 58px !important;
        padding: 10px 12px 10px 39px !important;
        border: 1px solid #2A3850 !important;
        border-radius: 12px !important;
        background: #172236 !important;
        color: #E7EDF7 !important;
        text-align: left !important;
        font-size: 13px !important;
        font-weight: 600 !important;
        white-space: normal !important;
        transition: background .18s ease, border-color .18s ease !important;
        {selected_css}
    }}

    [class*="st-key-select_{key}"] button::before {{
        content: "";
        position: absolute;
        left: 15px;
        top: 50%;
        transform: translateY(-50%);
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background: {indicator};
        box-shadow: 0 0 7px {indicator}66;
    }}

    [class*="st-key-select_{key}"] button:hover {{
        background: #202E45 !important;
        border-color: {color} !important;
    }}
    """


# =====================================================
# ОСНОВНЫЕ СТИЛИ
# =====================================================

st.markdown(
    f"""
    <style>
    :root {{
        --page: #0C1220;
        --panel: #131D2E;
        --panel-soft: #182438;
        --border: #293950;
        --text: #E7EDF7;
        --muted: #91A0B7;
        --blue: #5B91D8;
        --green: #45A987;
    }}

    .stApp {{
        background: var(--page) !important;
        color: var(--text) !important;
    }}

    html, body, [class*="css"] {{
        color: var(--text);
    }}

    header[data-testid="stHeader"] {{
        background: var(--page) !important;
    }}

    /* Основная область: отступы от панели и краёв окна */
    .block-container {{
        max-width: 1240px !important;
        padding: 2.1rem 3.2rem 6rem !important;
    }}

    /* Боковая панель — компактная карточка с отступами */
    section[data-testid="stSidebar"] {{
        min-width: 278px !important;
        max-width: 278px !important;
        background: transparent !important;
        border: none !important;
    }}

    section[data-testid="stSidebar"] > div {{
        background: transparent !important;
    }}

    [data-testid="stSidebarContent"] {{
        height: calc(100vh - 40px) !important;
        min-height: 360px !important;
        margin: 20px 10px !important;
        padding: 19px 15px 16px !important;
        box-sizing: border-box !important;
        overflow-y: auto !important;
        border: 1px solid #293950 !important;
        border-radius: 19px !important;
        background: #131D2E !important;
        box-shadow: 0 12px 32px #03081355 !important;
    }}

    [data-testid="stSidebar"] [data-testid="stVerticalBlock"] {{
        gap: .55rem !important;
    }}

    /* Логотип R */
    .brand {{
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 10px;
        margin: 1px 0 17px;
        padding: 3px 0 13px;
        border-bottom: 1px solid #293950;
    }}

    .brand-mark {{
        width: 38px;
        height: 38px;
        display: flex;
        align-items: center;
        justify-content: center;
        border-radius: 12px;
        color: #F3F6FC;
        font-size: 25px;
        line-height: 1;
        font-weight: 800;
        font-family: Arial, sans-serif;
        background: linear-gradient(145deg, #557CB8, #30496F);
        border: 1px solid #7895C2;
        box-shadow: 0 5px 13px #07101F88, inset 0 1px 0 #FFFFFF33;
    }}

    .brand-title {{
        color: #F0F4FB !important;
        font-size: 16px;
        font-weight: 800;
        letter-spacing: 1.6px;
    }}

    .team-heading {{
        margin: 2px 0 7px;
        color: #DCE5F3;
        font-size: 14px;
        font-weight: 700;
        letter-spacing: .2px;
    }}

    {agent_css}

    /* Кнопки управления в панели */
    [data-testid="stSidebar"] .stButton > button {{
        min-height: 34px !important;
        padding: 5px 8px !important;
        border-radius: 10px !important;
        font-size: 11px !important;
        font-weight: 650 !important;
        transition: filter .18s ease, transform .18s ease !important;
    }}

    [data-testid="stSidebar"] [data-testid="stHorizontalBlock"] > div:first-child button {{
        background: #512D3B !important;
        color: #F7E9ED !important;
        border: 1px solid #98546A !important;
    }}

    [data-testid="stSidebar"] [data-testid="stHorizontalBlock"] > div:last-child button {{
        background: #24466D !important;
        color: #EAF2FC !important;
        border: 1px solid #477BB4 !important;
    }}

    [data-testid="stSidebar"] .stButton > button:hover {{
        filter: brightness(1.15);
        transform: translateY(-1px);
    }}

    /* Шапка: заголовок строго по центру, история отдельно справа */
    .main-header {{
        position: relative;
        display: flex;
        align-items: center;
        justify-content: center;
        min-height: 54px;
        margin: 0 auto 38px;
        width: 100%;
    }}

    .main-header h1 {{
        margin: 0 !important;
        color: #F0F4FB !important;
        font-size: 31px !important;
        line-height: 1.2 !important;
        font-weight: 750 !important;
        letter-spacing: .2px;
        text-align: center;
    }}

    div[class*="st-key-history_toggle"] {{
        position: absolute !important;
        right: 0 !important;
        top: 50% !important;
        transform: translateY(-50%) !important;
        width: 40px !important;
    }}

    div[class*="st-key-history_toggle"] button {{
        width: 38px !important;
        min-width: 38px !important;
        height: 38px !important;
        min-height: 38px !important;
        padding: 0 !important;
        border-radius: 50% !important;
        background: #1A2A41 !important;
        color: #DCE8F8 !important;
        border: 1px solid #3B587C !important;
        font-size: 18px !important;
        box-shadow: 0 4px 12px #02081366, inset 0 1px 0 #FFFFFF18 !important;
    }}

    div[class*="st-key-history_toggle"] button:hover {{
        background: #263C59 !important;
        border-color: #6D91C2 !important;
    }}

    /* Сообщения */
    .message-row {{
        display: flex;
        align-items: flex-start;
        gap: 12px;
        margin: 0 0 15px;
        width: 100%;
    }}

    .message-avatar {{
        width: 38px;
        height: 38px;
        min-width: 38px;
        border-radius: 12px;
        overflow: hidden;
        border: 1px solid #49658C;
        box-shadow: 0 4px 12px #02081366;
    }}

    .message-avatar svg {{
        display: block;
        width: 100%;
        height: 100%;
    }}

    .message-avatar.user {{
        border-color: #6F8FBD;
    }}

    .message-avatar.ai {{
        border-color: #5878A8;
    }}

    [data-testid="stVerticalBlockBorderWrapper"] {{
        background: #172337 !important;
        border: 1px solid #2B3C55 !important;
        border-radius: 14px !important;
    }}

    [data-testid="stVerticalBlockBorderWrapper"] p {{
        color: #E7EDF7 !important;
    }}

    /* Код */
    [data-testid="stCodeBlock"],
    [data-testid="stCode"],
    .stCodeBlock {{
        background: #0A1220 !important;
        border: 1px solid #293D59 !important;
        border-radius: 11px !important;
        overflow: hidden !important;
    }}

    [data-testid="stCodeBlock"] *,
    [data-testid="stCode"] *,
    .stCodeBlock * {{
        background-color: #0A1220 !important;
    }}

    [data-testid="stCodeBlock"] pre,
    [data-testid="stCodeBlock"] code,
    [data-testid="stCode"] pre,
    [data-testid="stCode"] code {{
        color: #DCE8F8 !important;
    }}

    /* Поле ввода */
    [data-testid="stBottom"],
    [data-testid="stBottom"] > div {{
        background: var(--page) !important;
    }}

    [data-testid="stChatInput"] {{
        background: #172337 !important;
        border: 1px solid #3A5273 !important;
        border-radius: 15px !important;
        box-shadow: 0 7px 22px #02081355 !important;
    }}

    [data-testid="stChatInput"] > div {{
        background: #172337 !important;
        border-radius: 15px !important;
    }}

    [data-testid="stChatInput"] textarea {{
        background: transparent !important;
        color: #F0F4FB !important;
        caret-color: #79A4E2 !important;
    }}

    [data-testid="stChatInput"] textarea::placeholder {{
        color: #91A0B7 !important;
    }}

    [data-testid="stChatInput"]:focus-within {{
        border-color: #6B91C7 !important;
        box-shadow: 0 0 0 2px #5B91D822, 0 7px 22px #02081355 !important;
    }}

    [data-testid="stChatInput"] button,
    [data-testid="stChatInputSubmitButton"] {{
        background: #315D91 !important;
        color: #FFFFFF !important;
        border: 1px solid #628BC0 !important;
        border-radius: 50% !important;
        box-shadow: 0 3px 9px #02081377, inset 0 1px 0 #FFFFFF22 !important;
    }}

    [data-testid="stChatInput"] button:hover,
    [data-testid="stChatInputSubmitButton"]:hover {{
        background: #3D70AA !important;
    }}

    hr {{
        display: none !important;
    }}

    .stCaption {{
        color: var(--muted) !important;
    }}

    @media (max-width: 850px) {{
        .block-container {{
            padding: 1.3rem 1rem 5rem !important;
        }}
        .main-header h1 {{
            font-size: 25px !important;
        }}
        section[data-testid="stSidebar"] {{
            min-width: 250px !important;
            max-width: 250px !important;
        }}
    }}
    </style>
    """,
    unsafe_allow_html=True,
)


# =====================================================
# ОТОБРАЖЕНИЕ СООБЩЕНИЙ
# =====================================================

def display_message(content: str):
    parts = re.split(r"(```[\w+-]*\n.*?```)", content, flags=re.S)

    for part in parts:
        if part.startswith("```") and part.endswith("```"):
            match = re.match(r"```([\w+-]*)\n(.*?)```", part, flags=re.S)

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
                st.caption(DEPT_LABELS.get(department, department))

            display_message(content)


# =====================================================
# SIDEBAR
# =====================================================

with st.sidebar:
    st.markdown(
        """
        <div class="brand">
            <div class="brand-mark">R</div>
            <span class="brand-title">AI TEAM</span>
        </div>
        <div class="team-heading">Команда</div>
        """,
        unsafe_allow_html=True,
    )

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


# =====================================================
# ТЕКУЩИЙ АГЕНТ И ШАПКА
# =====================================================

current_agent = KEY_TO_AGENT[st.session_state.selected_agent]

st.markdown(
    '<div class="main-header"><h1>AI TEAM</h1></div>',
    unsafe_allow_html=True,
)

# Кнопка вынесена в отдельный узкий блок и визуально закреплена справа в шапке.
history_spacer, history_button_col = st.columns([18, 1])
with history_button_col:
    if st.button("◷", key="history_toggle", help="Показать или скрыть историю"):
        st.session_state.show_history = not st.session_state.show_history
        st.rerun()


# =====================================================
# ИСТОРИЯ СООБЩЕНИЙ
# =====================================================

if st.session_state.show_history:
    for message in st.session_state.messages:
        render_message(
            role=message["role"],
            content=message["content"],
            department=message.get("department"),
        )


# =====================================================
# ПОЛЕ ВВОДА И ОТПРАВКА
# =====================================================

if prompt := st.chat_input(current_agent["placeholder"]):
    st.session_state.messages = append_message(
        st.session_state.messages,
        role="user",
        content=prompt,
        status="ok",
    )

    render_message(
        role="user",
        content=prompt,
    )

    with st.spinner("Менеджер обрабатывает задачу..."):
        try:
            import manager

            answer, department = manager.ask_manager_with_meta(
                st.session_state.messages
            )

        except Exception as error:
            answer = f"Ошибка: {type(error).__name__}: {error}"
            department = "direct"

    render_message(
        role="assistant",
        content=answer,
        department=department,
    )

    import manager

    status = "error" if manager.is_error_message(answer) else "ok"

    st.session_state.messages = append_message(
        st.session_state.messages,
        role="assistant",
        content=answer,
        department=department,
        status=status,
    )

    st.rerun()
