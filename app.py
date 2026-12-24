!pip install -q streamlit
import streamlit as st
import importlib

# =====================================================
# СТИЛИЗАЦИЯ И ИСПРАВЛЕНИЕ РАССТОЯНИЙ (CSS)
# =====================================================
st.markdown("""
<style>
    /* Настройка отступов страницы, чтобы контент не прилипал к краям */
    .main .block-container {
        padding-top: 3rem !important;
        padding-bottom: 3rem !important;
        max-width: 1100px;
        margin: 0 auto;
    }
    
    /* AI TEAM в закругленной ячейке по центру */
    .brand-container-wrapper {
        display: flex;
        justify-content: center;
        margin-top: 1.5rem;
        margin-bottom: 2rem;
    }
    
    .brand {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        background: #f5f3ff;
        border: 2px solid #ddd6fe;
        border-radius: 30px;
        padding: 12px 28px;
        box-shadow: 0 4px 15px rgba(109, 40, 217, 0.08);
    }
    
    .brand-icon {
        width: 36px;
        height: 36px;
        margin-right: 14px;
        display: flex;
        align-items: center;
    }
    
    .brand-title {
        font-size: 22px;
        font-weight: 800;
        color: #5b21b6;
        letter-spacing: 1px;
    }
    
    /* Убираем лишние мелкие блеклые шрифты и приводим индикаторы к одному тону */
    .team-heading {
        text-align: center;
        font-size: 15px;
        color: #4f46e5;
        margin-bottom: 2rem;
        font-weight: 600;
        letter-spacing: 0.5px;
    }
    
    /* Компактная панель управления (не на всю высоту, с отступами сверху/снизу и сбоку) */
    [data-testid="stSidebar"] {
        padding: 20px !important;
        margin-top: 5vh !important;
        margin-bottom: 5vh !important;
        margin-left: 20px !important;
        border-radius: 24px !important;
        border: 1px solid #e5e7eb !important;
        background-color: #fafafa !important;
        max-height: 80vh !important; 
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.03);
    }
    
    /* Уменьшение размера кнопок в панели, чтобы они не казались слишком огромными */
    .stButton > button {
        font-size: 14px !important;
        padding: 6px 12px !important;
        border-radius: 12px !important;
        transition: all 0.2s;
    }
</style>
""", unsafe_allow_html=True)

# =====================================================
# ВЕРХНЯЯ ШАПКА: КРУГЛЫЙ AI TEAM И ИСТОРИЯ
# =====================================================
col_left, col_center, col_right = st.columns([1, 4, 1])

with col_center:
    brand_html = (
        '<div class="brand-container-wrapper">'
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
        '</div>'
    )
    st.markdown(brand_html, unsafe_allow_html=True)

# Круглая кнопка истории справа отдельно (без надписи внутри)
with col_right:
    st.markdown('<div style="display: flex; justify-content: flex-end; margin-top: 25px;">', unsafe_allow_html=True)
    if st.button("⏳", key="btn_history_round", help="История"):
        if "show_history" not in st.session_state:
            st.session_state.show_history = False
        st.session_state.show_history = not st.session_state.show_history
    st.markdown('</div>', unsafe_allow_html=True)

st.markdown(
    '<div class="team-heading">Команда работает в едином ритме</div>',
    unsafe_allow_html=True,
)

# =====================================================
# СЛУЖЕБНЫЙ ИНИЦИАЛИЗАТОР (ДЛЯ ИСПРАВЛЕНИЯ ОШИБОК)
# =====================================================
if "messages" not in st.session_state:
    st.session_state.messages = []
if "selected_agent" not in st.session_state:
    st.session_state.selected_agent = AGENTS[0]["key"] if 'AGENTS' in globals() else "manager"

# =====================================================
# ВЫБОР АГЕНТА В КОМПАКТНОМ БОКОВОМ МЕНЮ
# =====================================================
with st.sidebar:
    st.markdown("<h3 style='text-align: center; color: #4f46e5; margin-bottom: 10px;'>Панель</h3>", unsafe_allow_html=True)
    
    if 'AGENTS' in globals():
        for agent in AGENTS:
            key = agent["key"]
            if st.button(
                f"👤 {agent['name']} · {agent['role']}",
                key=f"select_{key}",
                use_container_width=True
            ):
                st.session_state.selected_agent = key

    st.markdown("<hr style='margin: 15px 0;'/>", unsafe_allow_html=True)

    # КНОПКИ УПРАВЛЕНИЯ ВЫДЕЛЕННОГО ЦВЕТА С ОТСТУПАМИ
    col_clear, col_reload = st.columns(2)
    
    with col_clear:
        # Выделенный цвет для очистки (красный оттенок)
        if st.button("🗑️ Очистить", key="btn_clear_history", use_container_width=True):
            st.session_state.messages = []
            if 'save_history' in globals():
                save_history([])
            st.rerun()
            
    with col_reload:
        # Выделенный цвет для перезагрузки (сине-фиолетовый оттенок)
        if st.button("🔄 Сброс", key="btn_reload_modules", use_container_width=True):
            try:
                import agents
                import crew
                import manager
                importlib.reload(agents)
                importlib.reload(crew)
                importlib.reload(manager)
            except Exception:
                pass
            st.rerun()

# =====================================================
# ПРИВЕТСТВИЕ И РАБОЧАЯ ОБЛАСТЬ
# =====================================================
current_agent = None
if 'KEY_TO_AGENT' in globals() and st.session_state.selected_agent in KEY_TO_AGENT:
    current_agent = KEY_TO_AGENT[st.session_state.selected_agent]
else:
    current_agent = {"name": "Ассистент", "placeholder": "Введите вашу задачу здесь..."}

st.markdown(
    """
    <div class="welcome" style="text-align: center; margin-bottom: 2rem;">
        <h2 style="color: #1f2937; font-weight: 700;">Интерактивный Ассистент</h2>
        <p style="color: #4b5563; font-size: 15px;">Поставьте задачу вашей команде ИИ ниже.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# Отображение сообщений
if 'render_message' in globals():
    for message in st.session_state.messages:
        render_message(
            role=message["role"],
            content=message["content"],
            department=message.get("department"),
        )

# Поле ввода задачи
if prompt := st.chat_input(current_agent.get("placeholder", "Введите задачу...")):
    if 'append_message' in globals():
        st.session_state.messages = append_message(
            st.session_state.messages,
            role="user",
            content=prompt,
            status="ok",
        )
    else:
        st.session_state.messages.append({"role": "user", "content": prompt})

    if 'render_message' in globals():
        render_message(role="user", content=prompt)

    with st.spinner("Обработка задачи агентами..."):
        try:
            import manager
            if hasattr(manager, 'ask_manager_with_meta'):
                answer, department = manager.ask_manager_with_meta(st.session_state.messages)
            else:
                answer, department = "Задача принята к исполнению.", "direct"
        except Exception as error:
            answer = f"Ошибка: {type(error).__name__}: {error}"
            department = "direct"

    if 'render_message' in globals():
        render_message(role="assistant", content=answer, department=department)

    if 'append_message' in globals():
        st.session_state.messages = append_message(
            st.session_state.messages,
            role="assistant",
            content=answer,
            department=department,
            status="ok"
        )
    else:
        st.session_state.messages.append({"role": "assistant", "content": answer, "department": department})
        
    st.rerun()
