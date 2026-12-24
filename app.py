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
# DESIGN
# ============================================================
sidebar_css = """
section[data-testid="stSidebar"] {
    min-width: 310px !important;
    max-width: 310px !important;
    background: transparent !important;
}
"""

if st.session_state.sidebar_collapsed:
    sidebar_css = """
    section[data-testid="stSidebar"] {
        display: none !important;
    }
    """

selected_agent_css = f"""
.st-key-agent_{st.session_state.selected_agent} button {{
    background: linear-gradient(
        125deg,
        #35658e 0%,
        #294d70 52%,
        #243d5d 100%
    ) !important;

    border-color: #9bd7ff !important;

    box-shadow:
        0 0 0 1px rgba(155,215,255,.24),
        0 9px 24px rgba(38,133,190,.25),
        inset 0 1px 0 rgba(255,255,255,.17) !important;
}}
"""

st.markdown(
f"""
<style>

:root {{
    --text: #edf5ff;
    --muted: #a9bdd3;
    --blue: #82caff;
    --teal: #73d9c8;
    --violet: #b4a2ff;
    --coral: #ff91a5;
}}

/* BACKGROUND */

.stApp {{
    background:
        radial-gradient(
            ellipse at 52% 0%,
            rgba(47,116,174,.30),
            transparent 37%
        ),
        radial-gradient(
            ellipse at 91% 72%,
            rgba(125,82,181,.17),
            transparent 31%
        ),
        radial-gradient(
            ellipse at 5% 88%,
            rgba(39,151,145,.15),
            transparent 29%
        ),
        linear-gradient(
            128deg,
            #080f1b 0%,
            #101e30 48%,
            #0a1422 100%
        ) !important;

    color: var(--text) !important;
}}

html, body, [class*="css"] {{
    color: var(--text);
}}

header[data-testid="stHeader"] {{
    background: transparent !important;
}}

[data-testid="stToolbar"] {{
    right: 1rem;
}}

.main .block-container {{
    max-width: 1450px !important;
    padding: 27px 58px 38px !important;
}}


/* ============================================================
   SIDEBAR
============================================================ */

{sidebar_css}

section[data-testid="stSidebar"] > div:first-child {{
    background: transparent !important;
    padding: 16px 10px !important;
}}

[data-testid="stSidebarContent"] {{
    height: calc(100vh - 32px) !important;
    min-height: 0 !important;
    max-height: calc(100vh - 32px) !important;

    display: flex !important;
    align-items: center !important;
    justify-content: center !important;

    overflow: visible !important;
    background: transparent !important;
    padding: 0 !important;
}}

.st-key-sidebar_panel {{
    width: calc(100% - 22px) !important;
    max-width: 270px !important;
    max-height: calc(100vh - 72px) !important;

    overflow-y: auto !important;
    box-sizing: border-box !important;
    margin: 0 auto !important;

    padding: 19px 14px 15px !important;

    border: 1px solid rgba(124,168,210,.38) !important;
    border-radius: 22px !important;

    background:
        radial-gradient(
            circle at 10% 0%,
            rgba(100,177,231,.20),
            transparent 43%
        ),
        linear-gradient(
            155deg,
            #1a304b 0%,
            #14263d 55%,
            #111d30 100%
        ) !important;

    box-shadow:
        0 22px 48px rgba(0,0,0,.40),
        inset 0 1px 0 rgba(255,255,255,.09) !important;
}}

.st-key-sidebar_panel [data-testid="stVerticalBlock"] {{
    gap: .43rem !important;
}}

.st-key-sidebar_panel hr {{
    border-color: rgba(145,174,205,.18) !important;
}}


/* LOGO */

.brand-mark {{
    width: 45px;
    height: 45px;

    display: flex;
    align-items: center;
    justify-content: center;

    border-radius: 14px;
    flex: 0 0 45px;

    background: linear-gradient(
        145deg,
        #3b719c 0%,
        #244a70 57%,
        #1a304d 100%
    );

    border: 1px solid rgba(160,218,250,.78);

    box-shadow:
        0 8px 20px rgba(0,0,0,.30),
        0 0 20px rgba(90,180,235,.20),
        inset 0 1px 0 rgba(255,255,255,.22);
}}

.brand-mark svg {{
    width: 29px;
    height: 29px;
    display: block;
}}

.brand-name {{
    color: #f3f8ff;
    font-size: 17px;
    font-weight: 850;
    letter-spacing: 1.15px;
}}

.st-key-collapse_sidebar button {{
    width: 31px !important;
    min-width: 31px !important;
    height: 31px !important;
    min-height: 31px !important;

    padding: 0 !important;
    border-radius: 50% !important;

    color: #c8e4fa !important;
    background: rgba(111,166,210,.15) !important;
    border: 1px solid rgba(139,190,226,.34) !important;
}}


/* TEAM HEADING */

.team-heading {{
    color: #d8e7f7;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 1.2px;
    text-transform: uppercase;
    margin: 8px 3px 4px;
}}


/* AGENT BUTTONS */

.st-key-agent_manager,
.st-key-agent_dev,
.st-key-agent_design {{
    margin: 2px 0 !important;
}}

.st-key-agent_manager button,
.st-key-agent_dev button,
.st-key-agent_design button {{
    width: 100% !important;
    min-height: 48px !important;
    height: auto !important;

    display: flex !important;
    justify-content: flex-start !important;
    text-align: left !important;

    white-space: pre-line !important;
    line-height: 1.28 !important;

    padding: 8px 12px !important;
    border-radius: 13px !important;

    color: #eef6ff !important;

    background: linear-gradient(
        115deg,
        #263f5d 0%,
        #203650 58%,
        #1a2d45 100%
    ) !important;

    border: 1px solid #496987 !important;

    box-shadow:
        0 4px 0 #0b1522,
        0 7px 15px rgba(0,0,0,.22),
        inset 0 1px 0 rgba(255,255,255,.08) !important;

    font-size: 13px !important;
    font-weight: 650 !important;

    transition:
        transform .18s ease,
        filter .18s ease,
        border-color .18s ease !important;
}}

.st-key-agent_manager button:hover,
.st-key-agent_dev button:hover,
.st-key-agent_design button:hover {{
    transform: translateY(-2px);
    border-color: #9bd7ff !important;
    filter: brightness(1.12);

    box-shadow:
        0 5px 0 #0b1522,
        0 11px 19px rgba(0,0,0,.26),
        0 0 16px rgba(105,190,235,.17) !important;
}}

{selected_agent_css}


/* TEAM STATUS */

.team-status {{
    display: flex;
    align-items: center;
    gap: 9px;

    margin: 8px 2px 5px;
    padding: 7px 2px;

    color: #d0dfef;
    font-size: 12px;
    font-weight: 650;
}}

.heartbeat {{
    width: 42px;
    height: 18px;
    flex: 0 0 42px;
    overflow: visible;
}}

.heartbeat polyline {{
    fill: none;
    stroke: #79d9ed;
    stroke-width: 2.3;
    stroke-linecap: round;
    stroke-linejoin: round;
    stroke-dasharray: 90;
    animation: pulseTrace 2s linear infinite;

    filter: drop-shadow(0 0 4px rgba(119,212,236,.6));
}}

@keyframes pulseTrace {{
    0% {{
        stroke-dashoffset: 90;
        opacity: .5;
    }}

    45% {{
        opacity: 1;
    }}

    100% {{
        stroke-dashoffset: 0;
        opacity: .75;
    }}
}}

.team-dot {{
    width: 7px;
    height: 7px;
    border-radius: 50%;
    margin-left: auto;
    background: #71849a;
}}

.team-dot.ok {{
    background: #72d7aa;
    box-shadow: 0 0 9px rgba(114,215,170,.7);
}}


/* SIDEBAR ACTION BUTTONS */

.st-key-reload_app,
.st-key-clear_history {{
    display: flex !important;
    justify-content: center !important;
}}

.st-key-reload_app button,
.st-key-clear_history button {{
    width: 40px !important;
    min-width: 40px !important;
    height: 36px !important;
    min-height: 36px !important;

    padding: 0 !important;
    border-radius: 11px !important;

    font-size: 18px !important;
    font-weight: 750 !important;

    transition: all .18s ease !important;
}}

.st-key-reload_app button {{
    color: #b5eaff !important;
    background: linear-gradient(145deg,#287d9f,#174c6b) !important;
    border: 1px solid #65c1df !important;

    box-shadow:
        0 4px 0 #0d2637,
        0 7px 13px rgba(0,0,0,.25) !important;
}}

.st-key-clear_history button {{
    color: #ffd6dd !important;
    background: linear-gradient(145deg,#a84e68,#71384f) !important;
    border: 1px solid #e0879c !important;

    box-shadow:
        0 4px 0 #321b29,
        0 7px 13px rgba(0,0,0,.25) !important;
}}

.st-key-reload_app button:hover,
.st-key-clear_history button:hover {{
    transform: translateY(-2px);
    filter: brightness(1.14);
}}


/* ============================================================
   MAIN HEADER
============================================================ */

.main-brand {{
    text-align: center;
    color: #f3f8ff;
    font-size: 28px;
    line-height: 1.2;
    font-weight: 850;
    letter-spacing: 2.7px;
    padding: 7px 0 8px;

    text-shadow: 0 4px 24px rgba(102,177,231,.28);
}}

.st-key-history_button {{
    display: flex !important;
    justify-content: flex-end !important;
}}

.st-key-history_button > div {{
    width: auto !important;
}}

.st-key-history_button button,
.st-key-expand_sidebar button {{
    width: 39px !important;
    min-width: 39px !important;
    height: 39px !important;
    min-height: 39px !important;

    padding: 0 !important;
    border-radius: 50% !important;

    color: #e7f4ff !important;
    font-size: 18px !important;

    background: linear-gradient(
        145deg,
        #39749d,
        #203e5e 72%
    ) !important;

    border: 1px solid #83b8dc !important;

    box-shadow:
        0 4px 0 #0b1725,
        0 8px 16px rgba(0,0,0,.28),
        inset 0 1px 0 rgba(255,255,255,.2) !important;
}}

.st-key-history_button button:hover,
.st-key-expand_sidebar button:hover {{
    transform: translateY(-2px);
    filter: brightness(1.15);
}}

[data-testid="stPopoverBody"] {{
    background: #172b42 !important;
    border: 1px solid #4c6c8b !important;
    border-radius: 15px !important;
}}


/* WELCOME */

.welcome {{
    text-align: center;
    padding: 62px 18px 44px;
    margin: 0 auto 18px;
}}

.welcome h1 {{
    color: #f0f6ff;
    font-size: 29px;
    font-weight: 750;
    margin: 0 0 9px;
}}

.welcome p {{
    color: #afc5dc;
    font-size: 14px;
    margin: 0;
}}


/* MESSAGES */

[data-testid="stChatMessage"] {{
    background: linear-gradient(
        145deg,
        rgba(30,52,78,.97),
        rgba(18,34,53,.99)
    ) !important;

    border: 1px solid #466584 !important;
    border-radius: 17px !important;

    padding: 14px 17px !important;
    margin: 0 0 13px !important;

    box-shadow:
        0 8px 20px rgba(0,0,0,.2),
        inset 0 1px 0 rgba(255,255,255,.05) !important;
}}

[class*="st-key-message_user_"] {{
    background: linear-gradient(
        135deg,
        rgba(39,83,119,.98),
        rgba(25,53,81,.99)
    ) !important;

    border: 1px solid #5b91bb !important;
    border-radius: 16px !important;
    padding: 12px 15px !important;

    box-shadow:
        0 8px 19px rgba(0,0,0,.21),
        inset 0 1px 0 rgba(255,255,255,.07) !important;
}}

[class*="st-key-message_assistant_"] {{
    background: linear-gradient(
        135deg,
        rgba(31,49,72,.99),
        rgba(18,33,52,.99)
    ) !important;

    border: 1px solid #455f7d !important;
    border-radius: 16px !important;
    padding: 12px 15px !important;

    box-shadow:
        0 8px 19px rgba(0,0,0,.19),
        inset 0 1px 0 rgba(255,255,255,.045) !important;
}}

[class*="st-key-message_user_"] p,
[class*="st-key-message_assistant_"] p {{
    color: #edf5ff !important;
}}

[data-testid="stCodeBlock"],
[data-testid="stCodeBlock"] pre,
[data-testid="stCodeBlock"] code {{
    background: #091523 !important;
    color: #e0efff !important;
}}

[data-testid="stCodeBlock"] {{
    border: 1px solid #456889 !important;
    border-radius: 12px !important;
}}


/* ============================================================
   COMPOSER
============================================================ */

.st-key-message_form {{
    padding: 7px 9px !important;
    border: 1px solid #5b83a6 !important;
    border-radius: 19px !important;

    background: linear-gradient(
        115deg,
        #203d5c 0%,
        #192f49 56%,
        #242f4d 100%
    ) !important;

    box-shadow:
        0 5px 0 #0b1724,
        0 11px 25px rgba(0,0,0,.29),
        inset 0 1px 0 rgba(255,255,255,.1) !important;
}}

.st-key-message_form [data-testid="stTextInput"] input {{
    min-height: 40px;
    border: 0 !important;
    color: #f2f7ff !important;
    background: transparent !important;
    box-shadow: none !important;
    font-size: 14px !important;
}}

.st-key-message_form [data-testid="stTextInput"] input::placeholder {{
    color: #b6c9de !important;
}}

.st-key-message_form [data-testid="stTextInput"] label {{
    display: none !important;
}}

.st-key-message_form [data-testid="stFormSubmitButton"] button,
.st-key-add_files_popover button {{
    width: 39px !important;
    min-width: 39px !important;
    height: 39px !important;
    min-height: 39px !important;

    padding: 0 !important;
    border-radius: 50% !important;

    font-size: 20px !important;
    font-weight: 750 !important;

    transition: all .18s ease !important;
}}

.st-key-message_form [data-testid="stFormSubmitButton"] button {{
    color: white !important;
    background: linear-gradient(145deg,#83d0ff,#347eae) !important;
    border: 1px solid #b1e2ff !important;

    box-shadow:
        0 4px 0 #143d5b,
        0 7px 14px rgba(0,0,0,.3),
        inset 0 1px 0 rgba(255,255,255,.25) !important;
}}

.st-key-add_files_popover button {{
    color: #d5fff7 !important;
    background: linear-gradient(145deg,#32958d,#1c5d65) !important;
    border: 1px solid #75d6c8 !important;

    box-shadow:
        0 4px 0 #10353c,
        0 7px 14px rgba(0,0,0,.26) !important;
}}

.st-key-message_form [data-testid="stFormSubmitButton"] button:hover,
.st-key-add_files_popover button:hover {{
    transform: translateY(-2px);
    filter: brightness(1.14);
}}

.stCaption {{
    color: #a9bfd7 !important;
}}


/* RESPONSIVE */

@media (max-width: 900px) {{
    .main .block-container {{
        padding: 18px 18px 26px !important;
    }}

    section[data-testid="stSidebar"] {{
        min-width: 285px !important;
        max-width: 285px !important;
    }}

    [data-testid="stSidebarContent"] {{
        height: calc(100vh - 28px) !important;
        max-height: calc(100vh - 28px) !important;
    }}

    .welcome {{
        padding: 44px 10px 34px;
    }}

    .welcome h1 {{
        font-size: 24px;
    }}
}}

</style>
""",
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
    """Read common text/code formats."""
    suffix = Path(uploaded_file.name).suffix.lower()

    text_extensions = {
        ".txt", ".md", ".py", ".js", ".ts", ".jsx", ".tsx", ".html",
        ".css", ".json", ".csv", ".xml", ".yaml", ".yml", ".sql", ".log",
    }

    if suffix not in text_extensions:
        return (
            f"[Прикреплён файл: {uploaded_file.name}. "
            "Содержимое этого формата автоматически не извлечено.]"
        )

    try:
        raw = uploaded_file.getvalue()
        decoded = raw.decode("utf-8")

    except UnicodeDecodeError:
        decoded = raw.decode("utf-8", errors="replace")

    except Exception as error:
        return f"[Не удалось прочитать {uploaded_file.name}: {error}]"

    return (
        f"\n\n--- Файл: {uploaded_file.name} ---\n"
        f"{decoded[:30000]}\n"
        "--- Конец файла ---"
    )


# ============================================================
# FLOATING SIDEBAR PANEL
# ============================================================
if not st.session_state.sidebar_collapsed:

    with st.sidebar:

        with st.container(key="sidebar_panel"):

            logo_col, title_col, collapse_col = st.columns(
                [0.9, 2.0, 0.55],
                vertical_alignment="center",
            )

            with logo_col:
                st.markdown(
                    '<div class="brand-mark">'
                    '<svg viewBox="0 0 40 40" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">'
                    '<defs><linearGradient id="rStroke" x1="0" y1="0" x2="1" y2="1">'
                    '<stop offset="0" stop-color="#d9f4ff"/>'
                    '<stop offset=".55" stop-color="#8bd5f3"/>'
                    '<stop offset="1" stop-color="#a9a1ff"/>'
                    '</linearGradient></defs>'
                    '<path d="M10 31V9h10.5c6 0 9 2.8 9 7.2 0 4-2.5 6.4-7.2 7l8 7.8h-7.1l-7.5-7.5h-1.2V31z" '
                    'fill="none" stroke="url(#rStroke)" stroke-width="3.3" stroke-linecap="round" stroke-linejoin="round"/>'
                    '<path d="M14.5 13.3h5.8c3.1 0 4.7 1 4.7 3s-1.6 3.1-4.7 3.1h-5.8z" fill="url(#rStroke)" opacity=".9"/>'
                    '<path d="M20.7 23.6 28.4 31" stroke="#75d7c9" stroke-width="2.5" stroke-linecap="round"/>'
                    '</svg></div>',
                    unsafe_allow_html=True,
                )

            with title_col:
                st.markdown(
                    '<div class="brand-name">AI Team</div>',
                    unsafe_allow_html=True,
                )

            with collapse_col:
                if st.button(
                    "‹",
                    key="collapse_sidebar",
                    help="Свернуть панель",
                ):
                    st.session_state.sidebar_collapsed = True
                    st.rerun()

            st.markdown(
                '<div class="team-heading">КОМАНДА</div>',
                unsafe_allow_html=True,
            )

            for agent in AGENTS:
                selected = (
                    st.session_state.selected_agent == agent["key"]
                )

                marker = "●" if selected else "○"

                label = (
                    f'{agent["name"]}   {marker}\n'
                    f'{agent["role"]}'
                )

                if st.button(
                    label,
                    key=f"agent_{agent['key']}",
                    use_container_width=True,
                ):
                    st.session_state.selected_agent = agent["key"]
                    st.rerun()

            all_team_active = (
                st.session_state.last_department == "both"
            )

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
                if st.button(
                    "⟳",
                    key="reload_app",
                    help="Перезагрузить систему",
                    use_container_width=True,
                ):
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
                        st.error(
                            f"Ошибка перезагрузки: "
                            f"{type(error).__name__}: {error}"
                        )

            with clear_col:
                if st.button(
                    "⌫",
                    key="clear_history",
                    help="Очистить переписку",
                    use_container_width=True,
                ):
                    st.session_state.messages = []
                    save_history([])
                    st.rerun()


# ============================================================
# MAIN HEADER
# ============================================================
if st.session_state.sidebar_collapsed:

    expand_col, title_col, history_col = st.columns(
        [0.8, 5, 0.8],
        vertical_alignment="center",
    )

    with expand_col:
        if st.button(
            "›",
            key="expand_sidebar",
            help="Развернуть панель",
        ):
            st.session_state.sidebar_collapsed = False
            st.rerun()

else:
    spacer_col, title_col, history_col = st.columns(
        [0.8, 8.4, 0.8],
        vertical_alignment="center",
    )


with title_col:
    st.markdown(
        '<div class="main-brand">AI TEAM</div>',
        unsafe_allow_html=True,
    )


with history_col:
    with st.popover(
        "◷",
        key="history_button",
        help="История переписки",
    ):
        st.markdown("**История переписки**")

        if st.session_state.messages:

            for index, message in enumerate(
                st.session_state.messages,
                start=1,
            ):
                speaker = (
                    "Вы"
                    if message.get("role") == "user"
                    else "AI Team"
                )

                preview = (
                    str(message.get("content", ""))
                    .strip()
                    .replace("\n", " ")
                )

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
        '<h1>Привет! Твоя AI команда готова помочь</h1>'
        '<p>Поставь задачу менеджеру, программисту или дизайнеру.</p>'
        '</div>',
        unsafe_allow_html=True,
    )

else:

    st.markdown(
        f'<div style="text-align:center;margin:12px 0 22px;'
        f'color:#9eafc7;font-size:13px;">'
        f'Диалог: {current_agent["name"]}</div>',
        unsafe_allow_html=True,
    )


for message_index, message in enumerate(st.session_state.messages):

    role = message.get("role", "assistant")

    if role == "user":

        left_space, message_col = st.columns(
            [3.2, 6.8],
            gap="small",
        )

        with message_col:
            with st.container(key=f"message_user_{message_index}"):
                st.caption("Вы")
                display_message(message.get("content", ""))

    else:

        message_col, right_space = st.columns(
            [6.8, 3.2],
            gap="small",
        )

        with message_col:
            with st.container(
                key=f"message_assistant_{message_index}"
            ):

                if message.get("department"):
                    st.caption(
                        DEPT_LABELS.get(
                            message["department"],
                            message["department"],
                        )
                    )
                else:
                    st.caption("AI Team")

                display_message(message.get("content", ""))


# ============================================================
# COMPOSER
# ============================================================
plus_col, composer_col = st.columns(
    [0.65, 9.35],
    vertical_alignment="bottom",
)

with plus_col:

    with st.popover(
        "＋",
        key="add_files_popover",
        help="Добавить файл",
    ):

        uploaded_files = st.file_uploader(
            "Выбери файлы",
            accept_multiple_files=True,
            key="chat_attachments",
            label_visibility="collapsed",
        )

        if uploaded_files:
            st.caption(
                "Прикреплено: "
                + ", ".join(file.name for file in uploaded_files)
            )


with composer_col:

    with st.form(
        "message_form",
        clear_on_submit=True,
        border=False,
    ):

        input_col, send_col = st.columns(
            [9, 0.65],
            vertical_alignment="center",
        )

        with input_col:
            prompt = st.text_input(
                "Сообщение",
                placeholder=current_agent["placeholder"],
                label_visibility="collapsed",
                key="message_input",
            )

        with send_col:
            submitted = st.form_submit_button(
                "➜",
                help="Отправить",
            )


# ============================================================
# MESSAGE PROCESSING — ORIGINAL LOGIC PRESERVED
# ============================================================
if submitted:

    uploaded_files = (
        st.session_state.get("chat_attachments", []) or []
    )

    clean_prompt = (prompt or "").strip()

    attachment_context = ""

    if uploaded_files:
        for uploaded_file in uploaded_files:
            attachment_context += read_text_attachment(
                uploaded_file
            )

    if clean_prompt or uploaded_files:

        if not clean_prompt:
            clean_prompt = (
                "Изучи прикреплённые файлы и объясни их содержание."
            )

        full_prompt = clean_prompt + attachment_context

        add_to_history(
            "user",
            clean_prompt
            + (
                "\n\nПрикреплены файлы: "
                + ", ".join(f.name for f in uploaded_files)
                if uploaded_files
                else ""
            ),
            status="ok",
        )

        try:
            import manager

            answer, department = manager.ask_manager_with_meta(
                st.session_state.messages[:-1]
                + [
                    {
                        "role": "user",
                        "content": full_prompt,
                    }
                ]
            )

        except Exception as error:
            answer = (
                f"Ошибка: {type(error).__name__}: {error}"
            )
            department = "direct"

        st.session_state.last_department = department

        try:
            import manager

            status = (
                "error"
                if manager.is_error_message(answer)
                else "ok"
            )

        except Exception:
            status = "ok"

        add_to_history(
            "assistant",
            answer,
            department=department,
            status=status,
        )

        st.rerun()
