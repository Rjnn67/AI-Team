import streamlit as st
import streamlit.components.v1 as components
import inspect

st.set_page_config(page_title="AI Team", layout="wide", initial_sidebar_state="collapsed")

# Убираем стандартные отступы/шапку Streamlit, чтобы окно приложения занимало экран
st.markdown(
    "<style>"
    "#MainMenu,header,footer{visibility:hidden;height:0;}"
    ".stApp{background:#070b14!important;}"
    ".block-container{padding:0!important;max-width:100%!important;}"
    "iframe{display:block;border:none;width:100%;}"
    "</style>",
    unsafe_allow_html=True,
)

# Безопасное подключение твоих модулей агентов (не ломает приложение, если сигнатуры другие)
def ask_backend(role, message):
    for mod_name, fn_names in [
        ("manager", ["ask", "chat", "process", "handle_message", "get_response", "run"]),
        ("agents", ["ask", "chat", "process", "handle_message", "get_response", "run"]),
        ("gemini_client", ["ask", "chat", "generate", "get_response", "send_message"]),
        ("gemini_llm", ["ask", "chat", "generate", "get_response"]),
    ]:
        try:
            mod = __import__(mod_name)
            for fn_name in fn_names:
                fn = getattr(mod, fn_name, None)
                if callable(fn):
                    sig = inspect.signature(fn)
                    params = list(sig.parameters)
                    try:
                        if len(params) >= 2:
                            res = fn(role, message)
                        elif len(params) == 1:
                            res = fn(message)
                        else:
                            res = fn()
                        if res:
                            return str(res)
                    except Exception:
                        continue
        except Exception:
            continue
    return f"Принято! Роль: {role}. Запрос: «{message}» передан команде AI."

HTML = """
<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<style>
  :root{
    --bg:#070b14;
    --panel:#0b1120;
    --panel-2:#0e1628;
    --stroke:rgba(120,160,255,.18);
    --stroke-strong:rgba(120,160,255,.35);
    --text:#e8eefc;
    --muted:#8ea0c4;
    --accent:#63b3ff;
    --accent-soft:rgba(99,179,255,.14);
    --danger:#ff6b7a;
    --danger-soft:rgba(255,107,122,.14);
  }
  *{box-sizing:border-box;}
  html,body{
    height:100%;margin:0;
    background:radial-gradient(1200px 700px at 70% 10%, #0d1830 0%, #070b14 55%, #05070d 100%);
    color:var(--text);
    font-family:'Segoe UI',system-ui,-apple-system,sans-serif;
    overflow:hidden;
  }
  .app{
    height:100vh;padding:22px 26px;
    display:flex;align-items:center;gap:26px;
  }
  .sidebar{
    width:262px;flex:0 0 262px;
    height:auto;align-self:center;
    background:linear-gradient(180deg,var(--panel) 0%, var(--panel-2) 100%);
    border:1px solid var(--stroke);
    border-radius:20px;
    padding:16px 14px;
    display:flex;flex-direction:column;gap:0;
    box-shadow:0 20px 50px rgba(0,0,0,.45);
  }
  .brand-row{display:flex;align-items:center;gap:10px;padding:2px 4px 14px;}
  .brand-logo{
    width:36px;height:36px;display:grid;place-items:center;
    font-size:21px;font-weight:800;color:#a9c6ff;border-radius:10px;
    background:linear-gradient(145deg,#12203c,#0a1222);border:1px solid var(--stroke);
  }
  .brand-name{font-size:17px;font-weight:600;}
  .collapse-btn{
    margin-left:auto;width:28px;height:28px;border-radius:50%;
    border:1px solid var(--stroke);background:rgba(99,179,255,.08);
    color:#9db8ee;display:grid;place-items:center;cursor:pointer;font-size:13px;
  }
  .role-list{display:flex;flex-direction:column;gap:9px;}
  .role{
    display:flex;align-items:center;gap:10px;padding:10px 11px;
    border-radius:13px;border:1px solid var(--stroke);
    background:rgba(12,20,36,.6);cursor:pointer;transition:.2s;
  }
  .role.active{
    border-color:rgba(99,179,255,.55);
    background:linear-gradient(90deg,rgba(99,179,255,.18),rgba(99,179,255,.05));
    box-shadow:0 0 18px rgba(99,179,255,.16);
  }
  .role-icon{
    width:31px;height:31px;border-radius:9px;display:grid;place-items:center;
    background:rgba(99,179,255,.12);color:#8fb4ff;font-size:14px;flex:0 0 31px;
  }
  .role-text{flex:1;min-width:0;}
  .role-title{font-size:13px;font-weight:600;}
  .role-sub{font-size:10.5px;color:var(--muted);margin-top:1px;}
  .role-dot{
    width:7px;height:7px;border-radius:50%;
    background:rgba(142,160,196,.35);flex:0 0 7px;
  }
  .role.active .role-dot{background:var(--accent);box-shadow:0 0 8px var(--accent);}
  .status-row{
    margin-top:14px;padding-top:12px;border-top:1px solid var(--stroke);
    display:flex;align-items:center;gap:9px;font-size:12.5px;color:#b6c6e6;
  }
  .status-pulse{width:9px;height:9px;border-radius:50%;background:var(--accent);box-shadow:0 0 8px var(--accent);flex:0 0 9px;}
  .status-dot{margin-left:auto;width:8px;height:8px;border-radius:50%;background:var(--accent);box-shadow:0 0 8px var(--accent);}
  .side-actions{margin-top:12px;display:flex;gap:9px;}
  .side-btn{
    flex:1;height:32px;border-radius:10px;border:1px solid var(--stroke);
    background:rgba(12,20,36,.6);display:grid;place-items:center;
    cursor:pointer;font-size:14px;transition:.2s;
  }
  .side-btn.reload{
    color:var(--accent);border-color:rgba(99,179,255,.45);background:var(--accent-soft);
  }
  .side-btn.trash{
    color:var(--danger);border-color:rgba(255,107,122,.45);background:var(--danger-soft);
  }
  .main{
    flex:1;min-width:0;height:100%;
    display:flex;flex-direction:column;gap:20px;padding:4px 0;
  }
  .topbar{
    position:relative;display:flex;align-items:center;justify-content:center;
    padding:0 60px;min-height:42px;
  }
  .topbar .title{display:flex;align-items:center;gap:9px;font-size:16px;font-weight:600;}
  .topbar .title .dot{width:9px;height:9px;border-radius:50%;background:var(--accent);box-shadow:0 0 8px var(--accent);}
  .history-btn{
    position:absolute;right:0;top:50%;transform:translateY(-50%);
    width:34px;height:34px;border-radius:50%;
    border:1px solid var(--stroke-strong);
    background:rgba(99,179,255,.10);color:#a9c6ff;
    display:grid;place-items:center;cursor:pointer;font-size:14px;
  }
  .hero{
    flex:1;min-height:0;border:1px solid var(--stroke);border-radius:20px;
    background:linear-gradient(180deg,rgba(13,22,40,.85),rgba(9,15,28,.85));
    display:flex;flex-direction:column;align-items:center;justify-content:center;
    gap:12px;padding:24px;text-align:center;box-shadow:0 20px 50px rgba(0,0,0,.35);
    overflow:auto;
  }
  .hero-logo{
    width:52px;height:52px;border-radius:14px;display:grid;place-items:center;
    font-size:28px;font-weight:800;color:#a9c6ff;
    background:linear-gradient(145deg,#12203c,#0a1222);border:1px solid var(--stroke);
  }
  .hero h1{margin:0;font-size:24px;font-weight:700;}
  .hero p{margin:0;color:var(--muted);font-size:13.5px;}
  .tabs{display:flex;gap:9px;margin-top:6px;flex-wrap:wrap;justify-content:center;}
  .tab{
    display:flex;align-items:center;gap:7px;padding:8px 14px;border-radius:999px;
    border:1px solid var(--stroke);background:rgba(12,20,36,.6);
    color:#c7d6f2;font-size:12.5px;cursor:pointer;
  }
  .tab.active{border-color:rgba(99,179,255,.55);background:rgba(99,179,255,.14);color:#eaf1ff;}
  .tab .d{width:7px;height:7px;border-radius:50%;background:rgba(142,160,196,.5);}
  .tab.active .d{background:var(--accent);box-shadow:0 0 8px var(--accent);}
  .chat-log{width:100%;max-width:680px;display:flex;flex-direction:column;gap:10px;margin-top:12px;text-align:left;}
  .msg{display:flex;gap:10px;align-items:flex-end;}
  .msg.user{justify-content:flex-end;}
  .bubble{
    padding:10px 14px;border-radius:14px;font-size:13px;line-height:1.4;max-width:75%;
    border:1px solid var(--stroke);background:rgba(14,22,40,.85);
  }
  .msg.user .bubble{background:rgba(99,179,255,.16);border-color:rgba(99,179,255,.4);}
  .composer{display:flex;align-items:center;gap:12px;padding:4px 2px 2px;}
  .composer-btn{
    width:34px;height:34px;flex:0 0 34px;border-radius:50%;
    border:1px solid var(--stroke-strong);background:rgba(99,179,255,.10);
    color:#a9c6ff;display:grid;place-items:center;cursor:pointer;font-size:15px;
  }
  .composer-btn.send{color:#eaf1ff;background:rgba(99,179,255,.28);border-color:rgba(99,179,255,.6);}
  .composer input{
    flex:1;height:40px;border-radius:13px;border:1px solid var(--stroke);
    background:rgba(10,17,32,.8);color:var(--text);padding:0 14px;font-size:13.5px;outline:none;
  }
</style>
</head>
<body>
<div class="app">
  <aside class="sidebar">
    <div class="brand-row">
      <div class="brand-logo">R</div>
      <div class="brand-name">AI Team</div>
      <button class="collapse-btn" title="Свернуть">‹</button>
    </div>
    <div class="role-list">
      <div class="role active" data-role="Менеджер">
        <div class="role-icon">👤</div>
        <div class="role-text">
          <div class="role-title">Менеджер</div>
          <div class="role-sub">Координация команды</div>
        </div>
        <div class="role-dot"></div>
      </div>
      <div class="role" data-role="Программист">
        <div class="role-icon">‹/›</div>
        <div class="role-text">
          <div class="role-title">Программист</div>
          <div class="role-sub">Управление разработкой</div>
        </div>
        <div class="role-dot"></div>
      </div>
      <div class="role" data-role="Дизайнер">
        <div class="role-icon">🎨</div>
        <div class="role-text">
          <div class="role-title">Дизайнер</div>
          <div class="role-sub">Визуальные решения</div>
        </div>
        <div class="role-dot"></div>
      </div>
    </div>
    <div class="status-row">
      <div class="status-pulse"></div>
      <div>Команда в порядке</div>
      <div class="status-dot"></div>
    </div>
    <div class="side-actions">
      <button class="side-btn reload" id="reloadBtn" title="Перезагрузка">⟳</button>
      <button class="side-btn trash" id="trashBtn" title="Корзина">🗑</button>
    </div>
  </aside>

  <main class="main">
    <div class="topbar">
      <div class="title"><span class="dot"></span>AI Team</div>
      <button class="history-btn" id="historyBtn" title="История">↺</button>
    </div>

    <section class="hero">
      <div class="hero-logo">R</div>
      <h1>Привет, Rufin!</h1>
      <p>Твоя AI команда готова помочь</p>
      <div class="tabs">
        <div class="tab active"><span class="d"></span>Управление</div>
        <div class="tab"><span class="d"></span>Разработка</div>
        <div class="tab"><span class="d"></span>Визуальные решения</div>
      </div>
      <div class="chat-log" id="chatLog"></div>
    </section>

    <div class="composer">
      <button class="composer-btn" id="addBtn" title="Добавить файл">+</button>
      <input type="text" id="msgInput" placeholder="Написать сообщение...">
      <button class="composer-btn send" id="sendBtn" title="Отправить">➤</button>
    </div>
  </main>
</div>

<script>
  const chatLog = document.getElementById('chatLog');
  const input = document.getElementById('msgInput');
  let currentRole = 'Менеджер';

  document.querySelectorAll('.role').forEach(el => {
    el.addEventListener('click', () => {
      document.querySelectorAll('.role').forEach(r => r.classList.remove('active'));
      el.classList.add('active');
      currentRole = el.dataset.role;
    });
  });

  document.querySelectorAll('.tab').forEach(el => {
    el.addEventListener('click', () => {
      document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
      el.classList.add('active');
    });
  });

  function addMsg(text, isUser) {
    const wrap = document.createElement('div');
    wrap.className = 'msg' + (isUser ? ' user' : '');
    const b = document.createElement('div');
    b.className = 'bubble';
    b.textContent = text;
    wrap.appendChild(b);
    chatLog.appendChild(wrap);
    chatLog.scrollTop = chatLog.scrollHeight;
  }

  function send() {
    const text = input.value.trim();
    if (!text) return;
    addMsg(text, true);
    input.value = '';
    setTimeout(() => addMsg('Отлично! Роль «' + currentRole + '» приняла задачу: ' + text, false), 300);
  }

  document.getElementById('sendBtn').addEventListener('click', send);
  input.addEventListener('keydown', e => { if (e.key === 'Enter') send(); });
  document.getElementById('reloadBtn').addEventListener('click', () => location.reload());
  document.getElementById('trashBtn').addEventListener('click', () => { chatLog.innerHTML = ''; });
  document.getElementById('historyBtn').addEventListener('click', () => addMsg('История диалога открыта.', false));
  document.getElementById('addBtn').addEventListener('click', () => addMsg('Файл прикреплён.', false));
</script>
</body>
</html>
"""

components.html(HTML, height=920, scrolling=False)
