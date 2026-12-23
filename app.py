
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


# ДИНАМИЧЕСКИЕ ЦВЕТА КАРТОЧЕК

agent_css = ""

for agent in AGENTS:
    key = agent["key"]
    color = agent["color"]
    selected = st.session_state.selected_agent == key

    if selected:
        radio_background = (
            f"radial-gradient(circle, {color} 0 4px, "
            f"#151F35 4.5px 7px, {color} 7.5px 8px, transparent 8.5px)"
        )
        selected_css = f"""
            background-color: #19243A !important;
            box-shadow: 0 0 13px {color}33 !important;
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
        overflow: hidden !important;

        transition: all .2s ease !important;
        {selected_css}
    }}

    /* СВЕТЯЩАЯСЯ L-ОБРАЗНАЯ РАМКА */

    [class*="st-key-select_{key}"] button::before {{
        content: "";
        position: absolute;
        top: 1px;
        left: 1px;
        width: 34%;
        height: 48%;
        border-top: 2px solid {color};
        border-left: 2px solid {color};
        border-top-left-radius: 11px;
        box-shadow:
            -2px -2px 5px {color}88,
            0 0 9px {color}99,
            inset 2px 2px 5px {color}22;
        filter: drop-shadow(0 0 4px {color});
        pointer-events: none;
        z-index: 2;
    }}

    /* СЕРЫЙ ИНДИКАТОР СТАТУСА */

    [class*="st-key-select_{key}"] button::after {{
        content: "";
        position: absolute;
        left: 13px;
        top: 50%;
        transform: translateY(-50%);
        width: 9px;
        height: 9px;
        border-radius: 50%;
        background: #64748B;
        box-shadow: 0 0 5px #64748B66;
        pointer-events: none;
    }}

    [class*="st-key-select_{key}"] button:hover {{
        background-color: #202D45 !important;
        border-color: {color}88 !important;
        filter: brightness(1.08);
    }}

    [class*="st-key-select_{key}"] button:focus {{
        outline: none !important;
        box-shadow:
            0 0 8px {color}66,
            0 0 15px {color}33 !important;
    }}
    """


# ОСНОВНЫЕ СТИЛИ

st.markdown(f"""
<style>

/* ОСНОВНОЙ ФОН */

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


/* ЛОГОТИП AI TEAM */

.brand {{
    display: flex;
    align-items: center;
    gap: 12px;
    width: 100%;
    min-width: 0;
    margin: 0 0 30px;
    padding: 5px 0;
    overflow: visible;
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
        0 0 10px #A855F766,
        0 0 20px #A855F733;
    overflow: hidden;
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

[data-testid="stChatMessage"] {{
    background: #151F35 !important;
    border: 1px solid #293650 !important;
    border-radius: 14px !important;
    padding: 18px !important;
    margin-bottom: 14px !important;
}}

[data-testid="stChatMessage"] p {{
    color: #E2E8F0 !important;
}}


/* ЦВЕТНЫЕ АВАТАРЫ */

[data-testid="stChatMessageAvatarUser"] {{
    background: linear-gradient(145deg, #EC4899, #9333EA) !important;
    border: 1px solid #F9A8D4 !important;
    border-radius: 11px !important;
    box-shadow:
        0 0 8px #EC489966,
        0 0 16px #EC489944 !important;
    overflow: hidden !important;
}}

[data-testid="stChatMessageAvatarAssistant"] {{
    background: linear-gradient(145deg, #A855F7, #4F46E5) !important;
    border: 1px solid #C084FC !important;
    border-radius: 11px !important;
    box-shadow:
        0 0 8px #A855F766,
        0 0 16px #A855F744 !important;
    overflow: hidden !important;
}}

/* ИКОНКИ ВНУТРИ АВАТАРОВ */

[data-testid="stChatMessageAvatarUser"] *,
[data-testid="stChatMessageAvatarAssistant"] * {{
    color: #FFFFFF !important;
    fill: #FFFFFF !important;
    stroke: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
    opacity: 1 !important;
}}

[data-testid="stChatMessageAvatarUser"] svg,
[data-testid="stChatMessageAvatarAssistant"] svg {{
    width: 24px !important;
    height: 24px !important;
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

[data-testid="stChatInput"] button {{
    background: #293650 !important;
    color: #CBD5E1 !important;
    border: 1px solid #35425D !important;
    border-radius: 9px !important;
    transition: all .2s ease !important;
}}

/* ЗЕЛЁНЫЙ LED ПРИ ВВОДЕ ТЕКСТА */

[data-testid="stChatInput"]:has(textarea:not(:placeholder-shown)) button {{
    background: #059669 !important;
    color: #FFFFFF !important;
    border: 1px solid #34D399 !important;
    box-shadow:
        0 0 5px #10B981,
        0 0 12px #10B981,
        0 0 22px #10B98188 !important;
}}

[data-testid="stChatInput"]:has(textarea:not(:placeholder-shown)) button:hover {{
    background: #047857 !important;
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

[data-testid="stVerticalBlock"],
[data-testid="stHorizontalBlock"] {{
    background: transparent !important;
}}

</style>
""", unsafe_allow_html=True)


# ОТОБРАЖЕНИЕ СООБЩЕНИЙ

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


# SIDEBAR

with st.sidebar:

    # ЛОГОТИП AI TEAM

    st.markdown(
        """
        <div class="brand">
            <div class="brand-icon">
                <svg viewBox="0 0 48 48" xmlns="http://www.w3.org/2000/svg">
                    <defs>
                        <linearGradient id="robotFace" x1="0" y1="0" x2="1" y2="1">
                            <stop offset="0%" stop-color="#FFFFFF"/>
                            <stop offset="100%" stop-color="#DDD6FE"/>
                        </linearGradient>
                    </defs>

                    <path d="M24 5V10" stroke="white" stroke-width="3"
                          stroke-linecap="round"/>
                    <circle cx="24" cy="5" r="3" fill="#FDE68A"/>

                    <rect x="7" y="12" width="34" height="29"
                          rx="10" fill="url(#robotFace)"/>

                    <rect x="12" y="19" width="24" height="14"
                          rx="5" fill="#6D28D9"/>

                    <circle cx="18" cy="26" r="3" fill="#67E8F9"/>
                    <circle cx="30" cy="26" r="3" fill="#67E8F9"/>

                    <path d="M19 36H29" stroke="#6D28D9"
                          stroke-width="3" stroke-linecap="round"/>

                    <path d="M7 22H3M41 22H45"
                          stroke="white" stroke-width="3"
                          stroke-linecap="round"/>
                </svg>
            </div>

            <span class="brand-title">AI TEAM</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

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


# ПРИВЕТСТВИЕ

st.markdown(
    """
    <div class="welcome">
        <h1>Команда ИИ</h1>
        <p>Поставьте задачу — команда поможет воплотить её в жизнь.</p>
    </div>
    """,
    unsafe_allow_html=True,
)


# ИСТОРИЯ СООБЩЕНИЙ

for message in st.session_state.messages:

    avatar = (
        ":material/person:"
        if message["role"] == "user"
        else ":material/smart_toy:"
    )

    with st.chat_message(message["role"], avatar=avatar):

        if message.get("role") == "assistant" and message.get("department"):
            st.caption(
                DEPT_LABELS.get(
                    message["department"],
                    message["department"],
                )
            )

        display_message(message["content"])


# ПОЛЕ ВВОДА И ОТПРАВКА

if prompt := st.chat_input(current_agent["placeholder"]):

    st.session_state.messages = append_message(
        st.session_state.messages,
        role="user",
        content=prompt,
        status="ok",
    )

    with st.chat_message("user", avatar=":material/person:"):
        st.markdown(prompt)

    with st.chat_message("assistant", avatar=":material/smart_toy:"):

        with st.spinner("Менеджер обрабатывает задачу..."):

            try:
                import manager

                answer, department = manager.ask_manager_with_meta(
                    st.session_state.messages
                )

            except Exception as error:
                answer = f"Ошибка: {type(error).__name__}: {error}"
                department = "direct"

        st.caption(DEPT_LABELS.get(department, department))
        display_message(answer)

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
