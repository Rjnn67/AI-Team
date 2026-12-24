import streamlit as st
import importlib

# Внедрение CSS-стилей для выполнения всех ваших пожеланий по дизайну
st.markdown("""
<style>
    /* Основные отступы, чтобы панель и контент не прилипали к краям экрана */
    .main .block-container {
        padding-top: 2.5rem;
        padding-bottom: 2.5rem;
        max-width: 1200px;
        margin: 0 auto;
    }
    
    /* Центрирование блока AI TEAM в округлой рамке */
    .brand-container-wrapper {
        display: flex;
        justify-content: center;
        margin-bottom: 2rem;
        margin-top: 1rem;
    }
    
    .brand {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        background: #f3f0ff;
        border: 1px solid #ddd6fe;
        border-radius: 24px;
        padding: 10px 24px;
        box-shadow: 0 4px 12px rgba(109, 40, 217, 0.05);
    }
    
    .brand-icon {
        width: 32px;
        height: 32px;
        margin-right: 12px;
    }
    
    .brand-title {
        font-size: 20px;
        font-weight: 700;
        color: #4c1d95;
        letter-spacing: 0.5px;
    }
    
    /* Устранение лишних оттенков, приведение индикаторов к единому приятному тону */
    .team-heading {
        text-align: center;
        font-size: 16px;
        color: #6b7280;
        margin-bottom: 1rem;
        font-weight: 500;
    }
    
    /* Стиль для круглой кнопки истории */
    .history-btn-wrapper {
        position: absolute;
        right: 20px;
        top: 20px;
    }
    
    /* Делаем панель управления компактной по высоте, без лишних пустых полей */
    [data-testid="stSidebar"] {
        padding-top: 2rem;
        padding-bottom: 2rem;
        margin: 1.5rem;
        border-radius: 20px;
        border: 1px solid #e5e7eb;
        max-height: 85vh; /* Не на весь экран */
    }
</style>
""", unsafe_allow_html=True)

# Создание верхней панели с AI TEAM по центру и кнопкой истории справа
brand_col_left, brand_col_center, brand_col_right = st.columns([1, 4, 1])

with brand_col_center:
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

# Круглая кнопка истории справа без надписи
with brand_col_right:
    st.markdown('<div style="display: flex; justify-content: flex-end;">', unsafe_allow_html=True)
    if st.button("⏳", key="btn_history_round", help="История"):
        st.session_state.show_history = not st.session_state.get("show_history", False)
    st.markdown('</div>', unsafe_allow_html=True)

st.markdown(
    '<div class="team-heading">Команда</div>',
    unsafe_allow_html=True,
)

# ВЫБОР АГЕНТА
for agent in AGENTS:
    key = agent["key"]
    st.button(
        f"{agent['name']} · {agent['role']}",
        key=f
