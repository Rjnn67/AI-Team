
import streamlit as st
import importlib

# =====================================================
# НАСТРОЙКИ СТРАНИЦЫ
# =====================================================
st.set_page_config(
    page_title="AI Team",
    page_icon="R",
    layout="wide"
)

# =====================================================
# ДИЗАЙН
# =====================================================
st.markdown("""
<style>
/* Основной фон */
.stApp {
    background:
        radial-gradient(ellipse at 50% 5%, #111d35 0%, #080d19 48%, #060a13 100%);
    color: #e4ebfa;
}

/* Центральная область */
.main .block-container {
    max-width: 1450px !important;
    padding-top: 2.2rem !important;
    padding-bottom: 2rem !important;
    padding-left: 2.5rem !important;
    padding-right: 2.5rem !important;
}

/* Боковая панель: отступы сверху, снизу и слева */
section[data-testid="stSidebar"] {
    background: transparent !important;
    min-width: 285px !important;
    max-width: 285px !important;
    padding: 30px 0 !important;
}

section[data-testid="stSidebar"] > div {
    height: calc(100vh - 60px) !important;
    max-height: calc(100vh - 60px) !important;
    min-height: 0 !important;
    margin: 0 0 0 18px !important;
    border: 1px solid #263653 !important;
    border-radius: 25px !important;
    background: linear-gradient(145deg, #101a2c, #0a1120) !important;
    box-shadow: 0 12px 35px rgba(0, 0, 0, 0.28);
    overflow-y: auto !important;
}

[data-testid="stSidebarContent"] {
    padding: 22px 17px !important;
}

/* Заголовок AI Team */
.brand-title {
    text-align: center;
    font-size: 27px;
    font-weight: 750;
    letter-spacing: 1.5px;
    color: #e5edff;
    margin: 0 0 22px 0;
}

/* Верхняя строка: заголовок по центру, история справа */
.top-header {
    display: flex;
    justify-content: center;
    align-items: center;
    min-height: 55px;
    margin: 0 0 22px 0;
}

.top-title {
    font-size: 25px;
    font-weight: 750;
    letter-spacing: 1.2px;
    color: #e3ebff;
    text-align: center;
}

/* Кнопки */
.stButton > button {
    border: 1px solid #304568 !important;
    border-radius: 15px !important;
    background: linear-gradient(145deg, #17243a, #0c1424) !important;
    color: #dce7ff !important;
    font-weight: 600 !important;
    font-size: 13px !important;
    padding: 8px 12px !important;
    min-height: 38px !important;
    box-shadow:
        0 3px 0 #070c16,
        0 5px 12px rgba(0,0,0,0.25) !important;
    transition: 0.2s ease;
}

.stButton > button:hover {
    border-color: #5796e8 !important;
    background: linear-gradient(145deg, #203653, #111e32) !important;
    transform: translateY(-1px);
}

/* Круглая кнопка истории */
.history-button .stButton > button {
    width: 43px !important;
    height: 43px !important;
    min-height: 43px !important;
    padding: 0 !important;
    border-radius: 50% !important;
    font-size: 19px !important;
}

/* Карточки агентов */
.agent-card .stButton > button {
    width: 100%;
    text-align: left !important;
    min-height: 57px !important;
    border-radius: 16px !important;
    margin-bottom: 7px !important;
    padding: 10px 13px !important;
}

/* Акцент перезагрузки */
.reload-button .stButton > button {
    color: #75b7ff !important;
    border-color: #315b8d !important;
}

/* Акцент очистки */
.clear-button .stButton > button {
    color: #e58b9b !important;
    border-color: #75404f !important;
}

/* Индикаторы */
.status-dot {
    display: inline-block;
    width: 9px;
    height: 9px;
    border-radius: 50%;
    background: #52647f;
    margin-right: 8px;
}

.status-active {
    background: #65a9ed;
    box-shadow: 0 0 9px rgba(101,169,237,.55);
}

.status-team {
    background: #5da987;
    box-shadow: 0 0 9px rgba(93,169,135,.45);
}

/* Статус команды */
.team-status {
    display: flex;
    align-items: center;
    gap: 10px;
    color: #c5d2e8;
    font-size: 13px;
    padding: 15px 5px;
    margin-top: 10px;
    border-top: 1px solid #263653;
}

/* Основной контент */
.chat-area {
    margin-top: 18px;
    padding: 15px 8px;
}

/* Сообщения */
[data-testid="stChatMessage"] {
    background: rgba(16, 27, 46, 0.72) !important;
    border: 1px solid #263a5b !important;
    border-radius: 18px !important;
    padding: 13px !important;
    margin-bottom: 12px !important;
}

/* Поле ввода */
[data-testid="stChatInput"] {
    background: #101a2b !important;
    border: 1px solid #344d73 !important;
    border-radius: 22px !important;
    box-shadow: 0 5px 18px rgba(0,0,0,.22);
}

[data-testid="stChatInput"] textarea {
    color: #e4ebfa !important;
}

/* Кнопка отправки */
[data-testid="stChatInputSubmitButton"] {
    border-radius: 50% !important;
    background: linear-gradient(145deg, #5599ed, #1e4d88) !important;
    border: 1px solid #77b6ff !important;
    box-shadow: 0 3px 0 #102d50, 0 4px 12px #0007 !important;
}

/* Скрываем лишние служебные элементы */
footer {
    visibility: hidden;
}
</style>
""", unsafe_allow_html=True)


# =====================================================
# АГЕНТЫ
# =====================================================
if "AGENTS" not in globals():
    AGENTS = [
        {
            "key": "manager",
            "name": "Менеджер",
            "role": "Управление командой"
        },
        {
            "key": "coder",
            "name": "Программист",
            "role": "Разработка"
        },
        {
            "key": "designer",
            "name": "Дизайнер",
            "role": "Визуальные решения"
        }
    ]

KEY_TO_AGENT = {a["key"]: a for a in AGENTS}

if "messages" not in st.session_state:
    st.session_state.messages = []

if "selected_agent" not in st.session_state:
    st.session_state.selected_agent = "manager"

if "show_history" not in st.session_state:
    st.session_state.show_history = False


# =====================================================
# БОКОВАЯ ПАНЕЛЬ
# =====================================================
with st.sidebar:

    st.markdown(
        '<div class="brand-title">AI TEAM</div>',
        unsafe_allow_html=True
    )

    for agent in AGENTS:
        key = agent["key"]
        selected = st.session_state.selected_agent == key

        dot = "🔵" if selected else "●"
        label = f"{dot}  {agent['name']}\\n{agent['role']}"

        with st.container():
            if st.button(
                label,
                key=f"select_{key}",
                use_container_width=True
            ):
                st.session_state.selected_agent = key
                st.rerun()

    st.markdown(
        '<div class="team-status">'
        '<span style="color:#67b8f2;font-size:22px;">⌁</span>'
        '<span>Команда в порядке</span>'
        '<span class="status-dot status-team"></span>'
        '</div>',
        unsafe_allow_html=True
    )

    st.write("")

    col_reload, col_clear = st.columns(2)

    with col_reload:
        st.markdown('<div class="reload-button">', unsafe_allow_html=True)
        if st.button("↻", key="btn_reload", help="Перезагрузить", use_container_width=True):
            try:
                import agents
                import crew
                import manager
                importlib.reload(agents)
                importlib.reload(crew)
                importlib.reload(manager)
            except Exception as error:
                st.error(f"Ошибка перезагрузки: {error}")
            else:
                st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

    with col_clear:
        st.markdown('<div class="clear-button">', unsafe_allow_html=True)
        if st.button("⌫", key="btn_clear", help="Очистить переписку", use_container_width=True):
            st.session_state.messages = []
            if "save_history" in globals():
                save_history([])
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)


# =====================================================
# ВЕРХНЯЯ ШАПКА
# =====================================================
col_left, col_center, col_right = st.columns([1, 5, 1])

with col_center:
    st.markdown(
        '<div class="top-header">'
        '<div class="top-title">AI TEAM</div>'
        '</div>',
        unsafe_allow_html=True
    )

with col_right:
    st.markdown('<div class="history-button">', unsafe_allow_html=True)
    if st.button("◷", key="btn_history", help="История"):
        st.session_state.show_history = not st.session_state.show_history
        st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)


# =====================================================
# ИСТОРИЯ
# =====================================================
if st.session_state.show_history:
    with st.container(border=True):
        st.markdown("### История переписки")

        if st.session_state.messages:
            for index, message in enumerate(st.session_state.messages):
                role = "Вы" if message["role"] == "user" else "AI Team"
                st.caption(f"{role} · сообщение {index + 1}")
                st.write(message["content"])
        else:
            st.caption("История пока пуста.")


# =====================================================
# ОСНОВНОЙ ЧАТ
# =====================================================
current_agent = KEY_TO_AGENT.get(
    st.session_state.selected_agent,
    AGENTS[0]
)

st.markdown('<div class="chat-area">', unsafe_allow_html=True)

st.markdown(
    f"""
    <div style="text-align:center; margin: 15px 0 28px 0;">
        <h3 style="color:#dce8ff; margin-bottom:7px;">
            Диалог с {current_agent['name']}
        </h3>
        <p style="color:#91a4c4; font-size:13px;">
            {current_agent['role']}
        </p>
    </div>
    """,
    unsafe_allow_html=True
)

# Сообщения
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])


# =====================================================
# ОТПРАВКА СООБЩЕНИЙ
# =====================================================
placeholder_text = current_agent.get(
    "placeholder",
    f"Спросить {current_agent['name']}..."
)

if prompt := st.chat_input(placeholder_text):

    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    with st.spinner("Команда анализирует запрос..."):
        try:
            import manager

            if hasattr(manager, "ask_manager_with_meta"):
                answer, department = manager.ask_manager_with_meta(
                    st.session_state.messages
                )
            else:
                answer = manager.ask_manager(prompt)

        except Exception as error:
            answer = f"Не удалось получить ответ от команды: {error}"

    st.session_state.messages.append({
        "role": "assistant",
        "content": answer
    })

    if "save_history" in globals():
        save_history(st.session_state.messages)

    st.rerun()

st.markdown('</div>', unsafe_allow_html=True)
