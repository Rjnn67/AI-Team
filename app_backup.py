
import streamlit as st

st.set_page_config(
    page_title="AI Team",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 AI Team")
st.caption("Твоя команда искусственного интеллекта")

if "messages" not in st.session_state:
    st.session_state.messages = []

st.sidebar.title("Команда")
st.sidebar.write("👔 Менеджер — координация")
st.sidebar.write("💻 Программист — разработка")
st.sidebar.write("🎨 Дизайнер — визуальные концепции")

st.subheader("Чат с менеджером")

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

if prompt := st.chat_input("Поставь задачу менеджеру..."):
    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    with st.chat_message("user"):
        st.write(prompt)

    with st.chat_message("assistant"):
        st.write(
            "Задача получена. Менеджер готов к подключению "
            "ИИ-агентов."
        )

    st.session_state.messages.append({
        "role": "assistant",
        "content": "Задача получена. Менеджер готов к подключению ИИ-агентов."
    })
