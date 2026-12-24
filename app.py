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
