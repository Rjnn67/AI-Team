<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<title>AI Team</title>
<style>
  :root{
    --bg:#070b14;
    --panel:#0b1120;
    --panel-2:#0e1628;
    --stroke:rgba(120,160,255,.18);
    --stroke-strong:rgba(120,160,255,.35);
    --text:#e8eefc;
    --muted:#8ea0c4;
    --accent:#4d8dff;
    --accent-soft:rgba(77,141,255,.15);
    --danger:#ff5a6e;
    --danger-soft:rgba(255,90,110,.12);
  }

  *{box-sizing:border-box;}

  html,body{
    height:100%;
    margin:0;
    background:radial-gradient(1200px 700px at 70% 10%, #0d1830 0%, #070b14 55%, #05070d 100%);
    color:var(--text);
    font-family:'Segoe UI',system-ui,-apple-system,sans-serif;
    overflow:hidden;
  }

  /* ===== ВНЕШНЯЯ РАМКА С ОТСТУПАМИ ОТ КРАЁВ ===== */
  .app{
    height:100vh;
    padding:22px;
    display:flex;
    align-items:center;      /* панель по центру по вертикали */
    gap:26px;
  }

  /* ===== ПАНЕЛЬ УПРАВЛЕНИЯ: компактная, по центру, без пустого поля ===== */
  .sidebar{
    width:276px;
    flex:0 0 276px;
    height:auto;             /* не растянута сверху донизу */
    align-self:center;       /* ближе к центру, не прилипает к сторонам */
    background:linear-gradient(180deg,var(--panel) 0%, var(--panel-2) 100%);
    border:1px solid var(--stroke);
    border-radius:22px;
    padding:18px 16px;       /* компактные внутренние отступы */
    display:flex;
    flex-direction:column;
    gap:0;
    box-shadow:0 20px 50px rgba(0,0,0,.45);
  }

  .brand-row{
    display:flex;
    align-items:center;
    gap:12px;
    padding:2px 4px 16px;
  }
  .brand-logo{
    width:40px;height:40px;
    display:grid;place-items:center;
    font-size:24px;font-weight:800;
    color:#a9c6ff;
    border-radius:12px;
    background:linear-gradient(145deg,#12203c,#0a1222);
    border:1px solid var(--stroke);
  }
  .brand-name{font-size:18px;font-weight:600;}
  .collapse-btn{
    margin-left:auto;
    width:32px;height:32px;
    border-radius:50%;
    border:1px solid var(--stroke);
    background:rgba(77,141,255,.08);
    color:#9db8ee;
    display:grid;place-items:center;
    cursor:pointer;
    font-size:14px;
    transition:.2s;
  }
  .collapse-btn:hover{background:rgba(77,141,255,.18);}

  .role-list{display:flex;flex-direction:column;gap:10px;}

  .role{
    display:flex;
    align-items:center;
    gap:12px;
    padding:12px 12px;
    border-radius:14px;
    border:1px solid var(--stroke);
    background:rgba(12,20,36,.6);
    cursor:pointer;
    transition:.2s;
  }
  .role:hover{border-color:var(--stroke-strong);}
  .role.active{
    border-color:rgba(77,141,255,.55);
    background:linear-gradient(90deg,rgba(77,141,255,.18),rgba(77,141,255,.05));
    box-shadow:0 0 22px rgba(77,141,255,.18);
  }
  .role-icon{
    width:34px;height:34px;border-radius:10px;
    display:grid;place-items:center;
    background:rgba(77,141,255,.12);
    color:#8fb4ff;
    font-size:15px;
    flex:0 0 34px;
  }
  .role-text{flex:1;min-width:0;}
  .role-title{font-size:13.5px;font-weight:600;}
  .role-sub{font-size:11px;color:var(--muted);margin-top:2px;}
  .role-dot{
    width:8px;height:8px;border-radius:50%;
    background:rgba(142,160,196,.35);
    flex:0 0 8px;
  }
  .role.active .role-dot{
    background:var(--accent);
    box-shadow:0 0 10px var(--accent);
  }

  /* ===== СТАТУС ===== */
  .status-row{
    margin-top:16px;
    padding-top:14px;
    border-top:1px solid var(--stroke);
    display:flex;
    align-items:center;
    gap:10px;
    font-size:13px;
    color:#b6c6e6;
  }
  .status-pulse{
    width:11px;height:11px;border-radius:50%;
    background:var(--accent);
    box-shadow:0 0 10px var(--accent);
    flex:0 0 11px;
  }
  .status-dot{
    margin-left:auto;
    width:9px;height:9px;border-radius:50%;
    background:var(--accent);
    box-shadow:0 0 10px var(--accent);
  }

  /* ===== КНОПКИ ПЕРЕЗАГРУЗКА / КОРЗИНА ===== */
  .side-actions{
    margin-top:14px;
    display:flex;
    gap:10px;
  }
  .side-btn{
    flex:1;
    height:38px;
    border-radius:12px;
    border:1px solid var(--stroke);
    background:rgba(12,20,36,.6);
    display:grid;place-items:center;
    cursor:pointer;
    font-size:15px;
    transition:.2s;
  }
  .side-btn.reload{
    color:var(--accent);
    border-color:rgba(77,141,255,.4);
    background:var(--accent-soft);
  }
  .side-btn.reload:hover{background:rgba(77,141,255,.25);}
  .side-btn.trash{
    color:var(--danger);
    border-color:rgba(255,90,110,.4);
    background:var(--danger-soft);
  }
  .side-btn.trash:hover{background:rgba(255,90,110,.22);}

  /* ===== ОСНОВНАЯ ОБЛАСТЬ ===== */
  .main{
    flex:1;
    min-width:0;
    height:100%;
    display:flex;
    flex-direction:column;
    gap:22px;
    padding:4px 0;
  }

  .topbar{
    position:relative;
    display:flex;
    align-items:center;
    justify-content:center;
    padding:0 70px;
    min-height:46px;
  }
  .topbar .title{
    display:flex;
    align-items:center;
    gap:10px;
    font-size:16px;
    font-weight:600;
  }
  .topbar .title .dot{
    width:10px;height:10px;border-radius:50%;
    background:var(--accent);
    box-shadow:0 0 10px var(--accent);
  }

  .history-btn{
    position:absolute;
    right:0;
    top:50%;
    transform:translateY(-50%);
    width:40px;height:40px;
    border-radius:50%;
    border:1px solid var(--stroke-strong);
    background:rgba(77,141,255,.10);
    color:#a9c6ff;
    display:grid;place-items:center;
    cursor:pointer;
    font-size:15px;
    transition:.2s;
  }
  .history-btn:hover{background:rgba(77,141,255,.22);}

  .hero{
    flex:1;
    min-height:0;
    border:1px solid var(--stroke);
    border-radius:22px;
    background:linear-gradient(180deg,rgba(13,22,40,.85),rgba(9,15,28,.85));
    display:flex;
    flex-direction:column;
    align-items:center;
    justify-content:center;
    gap:14px;
    padding:26px;
    text-align:center;
    box-shadow:0 20px 50px rgba(0,0,0,.35);
  }
  .hero-logo{
    width:58px;height:58px;border-radius:16px;
    display:grid;place-items:center;
    font-size:30px;font-weight:800;
    color:#a9c6ff;
    background:linear-gradient(145deg,#12203c,#0a1222);
    border:1px solid var(--stroke);
  }
  .hero h1{margin:0;font-size:26px;font-weight:700;}
  .hero p{margin:0;color:var(--muted);font-size:14px;}

  .tabs{
    display:flex;gap:10px;margin-top:8px;flex-wrap:wrap;justify-content:center;
  }
  .tab{
    display:flex;align-items:center;gap:8px;
    padding:9px 16px;
    border-radius:999px;
    border:1px solid var(--stroke);
    background:rgba(12,20,36,.6);
    color:#c7d6f2;
    font-size:13px;
    cursor:pointer;
    transition:.2s;
  }
  .tab .d{width:8px;height:8px;border-radius:50%;background:rgba(142,160,196,.5);}
  .tab.active{
    border-color:rgba(77,141,255,.55);
    background:rgba(77,141,255,.14);
    color:#eaf1ff;
  }
  .tab.active .d{background:var(--accent);box-shadow:0 0 8px var(--accent);}

  .composer{
    display:flex;
    align-items:center;
    gap:14px;
    padding:4px 2px 2px;
  }
  .composer-btn{
    width:40px;height:40px;
    flex:0 0 40px;
    border-radius:50%;
    border:1px solid var(--stroke-strong);
    background:rgba(77,141,255,.10);
    color:#a9c6ff;
    display:grid;place-items:center;
    cursor:pointer;
    font-size:16px;
    transition:.2s;
  }
  .composer-btn:hover{background:rgba(77,141,255,.22);}
  .composer-btn.send{
    color:#eaf1ff;
    background:rgba(77,141,255,.28);
    border-color:rgba(77,141,255,.6);
  }

  .composer input{
    flex:1;
    height:44px;
    border-radius:14px;
    border:1px solid var(--stroke);
    background:rgba(10,17,32,.8);
    color:var(--text);
    padding:0 16px;
    font-size:14px;
    outline:none;
    transition:.2s;
  }
  .composer input::placeholder{color:var(--muted);}
  .composer input:focus{border-color:rgba(77,141,255,.55);}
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
        <div class="role active">
          <div class="role-icon">👤</div>
          <div class="role-text">
            <div class="role-title">Менеджер</div>
            <div class="role-sub">Координация команды</div>
          </div>
          <div class="role-dot"></div>
        </div>

        <div class="role">
          <div class="role-icon">‹/›</div>
          <div class="role-text">
            <div class="role-title">Программист</div>
            <div class="role-sub">Управление разработкой</div>
          </div>
          <div class="role-dot"></div>
        </div>

        <div class="role">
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
        <button class="side-btn reload" title="Перезагрузка">⟳</button>
        <button class="side-btn trash" title="Корзина">🗑</button>
      </div>
    </aside>

    <main class="main">

      <div class="topbar">
        <div class="title">
          <span class="dot"></span>
          AI Team
        </div>
        <button class="history-btn" title="История">↺</button>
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
      </section>

      <div class="composer">
        <button class="composer-btn" title="Добавить файл">+</button>
        <input type="text" placeholder="Написать сообщение...">
        <button class="composer-btn send" title="Отправить">➤</button>
      </div>

    </main>
  </div>
</body>
</html>
