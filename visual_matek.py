# HU: Vizuális MATEK modul – 4 alapművelet (0–20/100) és interaktív 10×10 / 20×20 szorzótábla
# EN: Visual MATH module – 4 basic operations (0–20/100) and interactive 10×10 / 20×20 multiplication table

import json
import random

PRAISE_MESSAGES = [
    "Ügyes vagy!",
    "Szuper!",
    "Csodás!",
    "Nagyszerű!",
    "Fantasztikus!",
    "Bravó!",
    "Nagyon jó!",
    "Büszke vagyok rád!",
    "Telitalálat!",
    "Matekbajnok vagy!",
]


def generate_math_problem(
    operation: str,
    max_val: int = 20,
    table_size: int = 10,
) -> dict:
    """
    HU: Létrehoz egy érvényes matematika feladatot a megadott művelethez és tartományhoz.
        - Összeadás ('add'): 0 <= a, b és a + b <= max_val
        - Kivonás ('sub'): 0 <= b <= a <= max_val (az eredmény mindig >= 0)
        - Szorzás ('mul'): 1 <= a, b <= table_size
        - Osztás ('div'): pontos egész osztás, 0 <= eredmény és a <= max_val, b >= 1
    EN: Generates a valid math problem for the given operation and range.
    """
    safe_max = max(1, int(max_val))
    safe_table = max(2, min(20, int(table_size)))

    if operation == "add":
        a = random.randint(0, safe_max)
        b = random.randint(0, safe_max - a)
        return {"op": "add", "symbol": "+", "a": a, "b": b, "answer": a + b}

    if operation == "sub":
        a = random.randint(0, safe_max)
        b = random.randint(0, a)
        return {"op": "sub", "symbol": "−", "a": a, "b": b, "answer": a - b}

    if operation == "mul":
        a = random.randint(1, safe_table)
        b = random.randint(1, safe_table)
        return {"op": "mul", "symbol": "×", "a": a, "b": b, "answer": a * b}

    if operation == "div":
        max_divisor = max(1, min(10, safe_max))
        b = random.randint(1, max_divisor)
        max_q = safe_max // b
        q = random.randint(0, max_q)
        a = b * q
        return {"op": "div", "symbol": "÷", "a": a, "b": b, "answer": q}

    raise ValueError(f"Unsupported operation: {operation}")


def check_math_answer(user_input: str, expected: int) -> bool:
    """
    HU: Ellenőrzi, hogy a beírt válasz megegyezik-e a várt egész számmal.
    EN: Checks whether the user's input string matches the expected integer answer.
    """
    cleaned = str(user_input).strip()
    if not cleaned:
        return False
    try:
        return int(cleaned) == int(expected)
    except ValueError:
        return False


def render_visual_matek_html(
    speech_rate: float = 1.0,
    max_val: int = 20,
    table_size: int = 10,
) -> str:
    """
    HU: Létrehozza a Vizuális MATEK interaktív HTML/CSS/JS felületét:
        - Felső műveletválasztó menüsor (Összeadás, Kivonás, Szorzás, Osztás)
        - Összeadás/Kivonás/Osztás: 0–max_val (20..100), kivonásnál minimum 0, opcionális vizuális pötty-súgó
        - Szorzás: interaktív 10×10 (bővíthető 20×20) szorzótábla kivilágított sor/oszlop sorszámokkal
    EN: Generates the interactive HTML/CSS/JS UI for Visual Math.
    """
    safe_rate = max(0.5, min(2.0, float(speech_rate)))
    safe_max = max(5, min(100, int(max_val)))
    safe_table = max(5, min(20, int(table_size)))
    praises_json = json.dumps(PRAISE_MESSAGES, ensure_ascii=False)

    return f"""
<!DOCTYPE html>
<html lang="hu">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<style>
  :root {{
    --primary: #2563eb;
    --accent: #f59e0b;
    --success: #16a34a;
    --error: #dc2626;
    --text-main: #0f172a;
    --text-muted: #475569;
  }}

  * {{
    box-sizing: border-box;
  }}

  body {{
    margin: 0;
    padding: 8px 4px 28px 4px;
    font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
    background: transparent;
    color: var(--text-main);
  }}

  /* Top operation menu bar */
  .top-menu-bar {{
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
    align-items: center;
    padding: 12px 16px;
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 16px;
    box-shadow: 0 2px 8px rgba(15, 23, 42, 0.05);
    margin-bottom: 14px;
  }}

  .menu-label {{
    font-size: 0.9rem;
    font-weight: 700;
    color: var(--text-muted);
    margin-right: 4px;
  }}

  .op-btn {{
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 9px 16px;
    border-radius: 999px;
    border: 2px solid #cbd5e1;
    background: #f8fafc;
    color: var(--text-main);
    font-size: 0.95rem;
    font-weight: 700;
    cursor: pointer;
    transition: transform 0.15s ease, background 0.15s ease, border-color 0.15s ease;
  }}

  .op-btn:hover {{
    transform: translateY(-1px);
  }}

  .op-btn.active {{
    border-color: var(--primary);
    background: var(--primary);
    color: #ffffff;
    box-shadow: 0 4px 12px rgba(37, 99, 235, 0.25);
  }}

  /* Status & motivation bar */
  .status-row {{
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    padding: 10px 16px;
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 14px;
    margin-bottom: 14px;
  }}

  .badges-group {{
    display: flex;
    align-items: center;
    gap: 10px;
    flex-wrap: wrap;
  }}

  .stat-pill {{
    font-weight: 800;
    font-size: 0.95rem;
    padding: 6px 12px;
    border-radius: 999px;
    background: #fef3c7;
    color: #b45309;
    border: 1px solid #fde68a;
  }}

  .streak-pill {{
    background: #ffedd5;
    color: #c2410c;
    border-color: #fed7aa;
  }}

  .praise-banner {{
    font-weight: 800;
    font-size: 1rem;
    color: #15803d;
    background: #dcfce7;
    border: 1px solid #86efac;
    padding: 6px 14px;
    border-radius: 999px;
    min-height: 36px;
    display: inline-flex;
    align-items: center;
    gap: 6px;
  }}

  .praise-banner.try-again {{
    color: #b45309;
    background: #fef3c7;
    border-color: #fcd34d;
  }}

  /* Question & answer card */
  .problem-card {{
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 14px;
    padding: 18px 22px;
    background: linear-gradient(135deg, #eff6ff 0%, #dbeafe 100%);
    border: 2px solid #93c5fd;
    border-radius: 18px;
    margin-bottom: 16px;
  }}

  .equation-box {{
    display: flex;
    align-items: center;
    gap: 12px;
    flex-wrap: wrap;
  }}

  .equation-text {{
    font-size: 2.1rem;
    font-weight: 900;
    color: #1e3a8a;
    letter-spacing: 0.02em;
  }}

  .answer-input {{
    width: 110px;
    height: 54px;
    font-size: 1.8rem;
    font-weight: 800;
    text-align: center;
    border-radius: 14px;
    border: 3px solid var(--primary);
    background: #ffffff;
    color: var(--text-main);
    outline: none;
  }}

  .answer-input:focus {{
    box-shadow: 0 0 0 4px rgba(37, 99, 235, 0.2);
  }}

  .answer-input.shake {{
    animation: shake-x 0.35s ease;
    border-color: var(--error);
  }}

  @keyframes shake-x {{
    0%, 100% {{ transform: translateX(0); }}
    25% {{ transform: translateX(-6px); }}
    75% {{ transform: translateX(6px); }}
  }}

  .controls-group {{
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    align-items: center;
  }}

  .btn-action {{
    padding: 11px 18px;
    border-radius: 12px;
    border: none;
    font-size: 0.96rem;
    font-weight: 700;
    cursor: pointer;
    transition: transform 0.15s ease;
  }}

  .btn-action:active {{
    transform: scale(0.97);
  }}

  .btn-check {{
    background: linear-gradient(135deg, #16a34a 0%, #15803d 100%);
    color: #ffffff;
    box-shadow: 0 4px 10px rgba(22, 163, 74, 0.25);
  }}

  .btn-secondary {{
    background: #ffffff;
    color: #1e293b;
    border: 1.5px solid #cbd5e1;
  }}

  /* Visual dots helper for 1st graders (add/sub/div) */
  .visual-helper {{
    background: #ffffff;
    border: 1.5px solid #e2e8f0;
    border-radius: 16px;
    padding: 14px 18px;
    margin-bottom: 14px;
    display: none;
  }}

  .visual-helper.visible {{
    display: block;
  }}

  .dots-row {{
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
    align-items: center;
    margin-top: 8px;
  }}

  .dot {{
    width: 18px;
    height: 18px;
    border-radius: 50%;
    display: inline-block;
  }}

  .dot-a {{ background: #3b82f6; }}
  .dot-b {{ background: #f59e0b; }}
  .dot-crossed {{ background: #cbd5e1; text-decoration: line-through; opacity: 0.55; }}

  /* Interactive multiplication table */
  .mul-table-wrap {{
    overflow-x: auto;
    background: #ffffff;
    border: 1.5px solid #cbd5e1;
    border-radius: 16px;
    padding: 12px;
    box-shadow: 0 4px 12px rgba(15, 23, 42, 0.05);
  }}

  .mul-table {{
    border-collapse: separate;
    border-spacing: 3px;
    margin: 0 auto;
    user-select: none;
  }}

  .mul-table th,
  .mul-table td {{
    min-width: 36px;
    height: 36px;
    text-align: center;
    font-weight: 800;
    font-size: 0.92rem;
    border-radius: 8px;
    transition: background 0.15s ease, transform 0.15s ease;
  }}

  .mul-table th {{
    background: #f1f5f9;
    color: #334155;
    border: 1.5px solid #cbd5e1;
  }}

  .mul-table th.corner {{
    background: #e2e8f0;
    color: #1e293b;
  }}

  /* Lit up row & column headers */
  .mul-table th.lit-header {{
    background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%);
    color: #ffffff;
    border-color: #b45309;
    transform: scale(1.08);
    box-shadow: 0 2px 8px rgba(245, 158, 11, 0.45);
  }}

  .mul-table td {{
    background: #f8fafc;
    color: #94a3b8;
    border: 1px solid #e2e8f0;
  }}

  .mul-table td.lit-path {{
    background: #fef3c7;
    border-color: #fcd34d;
    color: #b45309;
  }}

  .mul-table td.lit-target {{
    background: #fffbeb;
    border: 2.5px solid #f59e0b;
    color: #b45309;
    font-size: 1.05rem;
    box-shadow: 0 0 0 3px rgba(245, 158, 11, 0.25);
    animation: target-pulse 1.5s infinite;
  }}

  .mul-table td.solved {{
    background: #dcfce7;
    border: 1.5px solid #86efac;
    color: #15803d;
  }}

  @keyframes target-pulse {{
    0%, 100% {{ transform: scale(1); }}
    50% {{ transform: scale(1.06); }}
  }}

  .confetti-piece {{
    position: fixed;
    width: 10px;
    height: 10px;
    border-radius: 2px;
    pointer-events: none;
    z-index: 9999;
    animation: confetti-drop 1.2s ease-out forwards;
  }}

  @keyframes confetti-drop {{
    0% {{ opacity: 1; transform: translateY(0) rotate(0deg); }}
    100% {{ opacity: 0; transform: translateY(150px) rotate(360deg); }}
  }}

  @media (prefers-reduced-motion: reduce) {{
    .op-btn, .btn-action, .mul-table th, .mul-table td {{
      transition: none !important;
      animation: none !important;
    }}
    .confetti-piece {{ display: none !important; }}
  }}
</style>
</head>
<body>
  <!-- Operation selector bar -->
  <div class="top-menu-bar" role="toolbar" aria-label="Műveletek">
    <span class="menu-label">Válassz műveletet:</span>
    <button type="button" class="op-btn active" data-op="add" aria-pressed="true">➕ Összeadás</button>
    <button type="button" class="op-btn" data-op="sub" aria-pressed="false">➖ Kivonás</button>
    <button type="button" class="op-btn" data-op="mul" aria-pressed="false">✖️ Szorzás (Szorzótábla)</button>
    <button type="button" class="op-btn" data-op="div" aria-pressed="false">➗ Osztás</button>
  </div>

  <!-- Score, streak & praise -->
  <div class="status-row">
    <div class="badges-group">
      <span class="stat-pill" id="star-pill">⭐ 0 pont</span>
      <span class="stat-pill streak-pill" id="streak-pill">🔥 0 sorozat</span>
    </div>
    <div class="praise-banner" id="praise-banner" aria-live="polite">
      🌟 Számoljunk együtt!
    </div>
  </div>

  <!-- Current problem & input -->
  <div class="problem-card">
    <div class="equation-box">
      <span class="equation-text" id="equation-text">0 + 0 =</span>
      <input
        type="number"
        inputmode="numeric"
        min="0"
        class="answer-input"
        id="answer-input"
        aria-label="Írd be a választ"
        placeholder="?"
      />
    </div>
    <div class="controls-group">
      <button type="button" class="btn-action btn-check" id="btn-check">✅ Ellenőrzés</button>
      <button type="button" class="btn-action btn-secondary" id="btn-hint">💡 Segítség</button>
      <button type="button" class="btn-action btn-secondary" id="btn-next">⏭️ Másik feladat</button>
      <button type="button" class="btn-action btn-secondary" id="btn-mute">🔔 Hang: Be</button>
    </div>
  </div>

  <!-- Visual counting helper for add/sub/div -->
  <div class="visual-helper" id="visual-helper">
    <div style="font-weight: 700; color: #334155;" id="helper-title">Számolási segítség:</div>
    <div class="dots-row" id="dots-row"></div>
  </div>

  <!-- Interactive multiplication table (visible in mul mode) -->
  <div class="mul-table-wrap" id="mul-table-wrap" style="display: none;">
    <table class="mul-table" id="mul-table" aria-label="Szorzótábla"></table>
  </div>

<script>
  const MAX_VAL = {safe_max};
  const TABLE_SIZE = {safe_table};
  const SPEECH_RATE = {safe_rate};
  const PRAISES = {praises_json};

  let currentOp = 'add';
  let currentProblem = null;
  let score = 0;
  let streak = 0;
  let praiseIdx = 0;
  let soundEnabled = true;
  let showHint = false;
  let solvedMulCells = new Set();

  const opButtons = document.querySelectorAll('.op-btn');
  const equationTextEl = document.getElementById('equation-text');
  const answerInputEl = document.getElementById('answer-input');
  const starPillEl = document.getElementById('star-pill');
  const streakPillEl = document.getElementById('streak-pill');
  const praiseBannerEl = document.getElementById('praise-banner');
  const visualHelperEl = document.getElementById('visual-helper');
  const helperTitleEl = document.getElementById('helper-title');
  const dotsRowEl = document.getElementById('dots-row');
  const mulTableWrapEl = document.getElementById('mul-table-wrap');
  const mulTableEl = document.getElementById('mul-table');
  const btnCheck = document.getElementById('btn-check');
  const btnHint = document.getElementById('btn-hint');
  const btnNext = document.getElementById('btn-next');
  const btnMute = document.getElementById('btn-mute');

  function getSpeechSynthesis() {{
    try {{
      if (window.parent && window.parent.speechSynthesis) return window.parent.speechSynthesis;
    }} catch (e) {{}}
    return window.speechSynthesis || null;
  }}

  function speakHu(text) {{
    const synth = getSpeechSynthesis();
    if (!soundEnabled || !synth) return;
    synth.cancel();
    const utter = new SpeechSynthesisUtterance(text);
    utter.lang = 'hu-HU';
    utter.rate = SPEECH_RATE;
    const voices = synth.getVoices();
    const huVoice = voices.find(v => v.lang.toLowerCase().startsWith('hu'));
    if (huVoice) utter.voice = huVoice;
    synth.speak(utter);
  }}

  function randInt(min, max) {{
    return Math.floor(Math.random() * (max - min + 1)) + min;
  }}

  function spawnConfetti() {{
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    const rect = equationTextEl.getBoundingClientRect();
    const colors = ['#f59e0b', '#3b82f6', '#22c55e', '#ec4899', '#8b5cf6'];
    for (let i = 0; i < 12; i++) {{
      const p = document.createElement('div');
      p.className = 'confetti-piece';
      p.style.left = (rect.left + rect.width / 2 + (Math.random() - 0.5) * 100) + 'px';
      p.style.top = (rect.top + (Math.random() - 0.5) * 20) + 'px';
      p.style.background = colors[i % colors.length];
      document.body.appendChild(p);
      setTimeout(() => p.remove(), 1250);
    }}
  }}

  function generateProblem() {{
    showHint = false;
    visualHelperEl.classList.remove('visible');

    if (currentOp === 'add') {{
      const a = randInt(0, MAX_VAL);
      const b = randInt(0, MAX_VAL - a);
      currentProblem = {{ op: 'add', symbol: '+', a, b, answer: a + b }};
    }} else if (currentOp === 'sub') {{
      const a = randInt(0, MAX_VAL);
      const b = randInt(0, a);
      currentProblem = {{ op: 'sub', symbol: '−', a, b, answer: a - b }};
    }} else if (currentOp === 'div') {{
      const maxDiv = Math.max(1, Math.min(10, MAX_VAL));
      const b = randInt(1, maxDiv);
      const maxQ = Math.floor(MAX_VAL / b);
      const q = randInt(0, maxQ);
      currentProblem = {{ op: 'div', symbol: '÷', a: b * q, b, answer: q }};
    }} else {{
      // Multiplication table: pick an unsolved cell if available
      const candidates = [];
      for (let r = 1; r <= TABLE_SIZE; r++) {{
        for (let c = 1; c <= TABLE_SIZE; c++) {{
          if (!solvedMulCells.has(`${{r}}x${{c}}`)) {{
            candidates.push([r, c]);
          }}
        }}
      }}
      if (candidates.length === 0) {{
        solvedMulCells.clear();
        for (let r = 1; r <= TABLE_SIZE; r++) {{
          for (let c = 1; c <= TABLE_SIZE; c++) candidates.push([r, c]);
        }}
      }}
      const [a, b] = candidates[Math.floor(Math.random() * candidates.length)];
      currentProblem = {{ op: 'mul', symbol: '×', a, b, answer: a * b }};
    }}

    equationTextEl.textContent = `${{currentProblem.a}} ${{currentProblem.symbol}} ${{currentProblem.b}} =`;
    answerInputEl.value = '';
    answerInputEl.focus();

    if (currentOp === 'mul') {{
      mulTableWrapEl.style.display = 'block';
      renderMulTable();
    }} else {{
      mulTableWrapEl.style.display = 'none';
    }}
  }}

  function renderMulTable() {{
    const targetR = currentProblem ? currentProblem.a : -1;
    const targetC = currentProblem ? currentProblem.b : -1;

    let html = '<thead><tr><th class="corner">×</th>';
    for (let c = 1; c <= TABLE_SIZE; c++) {{
      const lit = c === targetC ? 'lit-header' : '';
      html += `<th class="${{lit}}">${{c}}</th>`;
    }}
    html += '</tr></thead><tbody>';

    for (let r = 1; r <= TABLE_SIZE; r++) {{
      const rowLit = r === targetR ? 'lit-header' : '';
      html += `<tr><th class="${{rowLit}}">${{r}}</th>`;
      for (let c = 1; c <= TABLE_SIZE; c++) {{
        const key = `${{r}}x${{c}}`;
        const isSolved = solvedMulCells.has(key);
        const isTarget = r === targetR && c === targetC;
        const isPath = !isTarget && ((r === targetR && c < targetC) || (c === targetC && r < targetR));

        let cls = '';
        let cellText = '·';
        if (isTarget) {{
          cls = 'lit-target';
          cellText = isSolved ? String(r * c) : '?';
        }} else if (isSolved) {{
          cls = 'solved';
          cellText = String(r * c);
        }} else if (isPath) {{
          cls = 'lit-path';
        }}
        html += `<td class="${{cls}}">${{cellText}}</td>`;
      }}
      html += '</tr>';
    }}
    html += '</tbody>';
    mulTableEl.innerHTML = html;
  }}

  function renderVisualHint() {{
    if (!currentProblem) return;
    if (currentOp === 'mul') {{
      praiseBannerEl.classList.remove('try-again');
      praiseBannerEl.textContent = `💡 Nézd a sárga sorszámokat: ${{currentProblem.a}}. sor és ${{currentProblem.b}}. oszlop találkozása!`;
      return;
    }}

    showHint = !showHint;
    if (!showHint) {{
      visualHelperEl.classList.remove('visible');
      return;
    }}

    dotsRowEl.innerHTML = '';
    const {{ a, b, op }} = currentProblem;
    if (a + b > 40) {{
      helperTitleEl.textContent = `Tipp: számolj ${{a}}-tól ${{op === 'add' ? 'előre' : 'vissza'}} ${{b}}-t!`;
      visualHelperEl.classList.add('visible');
      return;
    }}

    if (op === 'add') {{
      helperTitleEl.textContent = `Kék (${{a}}) + Sárga (${{b}}) pötty összesen:`;
      for (let i = 0; i < a; i++) dotsRowEl.innerHTML += '<span class="dot dot-a"></span>';
      for (let i = 0; i < b; i++) dotsRowEl.innerHTML += '<span class="dot dot-b"></span>';
    }} else if (op === 'sub') {{
      helperTitleEl.textContent = `${{a}} pöttyből elvettünk ${{b}}-t, mennyi maradt?`;
      for (let i = 0; i < a - b; i++) dotsRowEl.innerHTML += '<span class="dot dot-a"></span>';
      for (let i = 0; i < b; i++) dotsRowEl.innerHTML += '<span class="dot dot-crossed"></span>';
    }} else if (op === 'div') {{
      helperTitleEl.textContent = `${{a}} pötty elosztva ${{b}} egyenlő csoportba:`;
      for (let i = 0; i < a; i++) dotsRowEl.innerHTML += '<span class="dot dot-a"></span>';
    }}
    visualHelperEl.classList.add('visible');
  }}

  function checkAnswer() {{
    if (!currentProblem) return;
    const raw = answerInputEl.value.trim();
    if (raw === '') return;

    const val = Number(raw);
    if (Number.isInteger(val) && val === currentProblem.answer) {{
      score++;
      streak++;
      starPillEl.textContent = `⭐ ${{score}} pont`;
      streakPillEl.textContent = `🔥 ${{streak}} sorozat`;

      if (currentOp === 'mul') {{
        solvedMulCells.add(`${{currentProblem.a}}x${{currentProblem.b}}`);
        renderMulTable();
      }}

      const praise = PRAISES[praiseIdx % PRAISES.length];
      praiseIdx++;
      praiseBannerEl.classList.remove('try-again');
      praiseBannerEl.textContent = `🎉 ${{currentProblem.a}} ${{currentProblem.symbol}} ${{currentProblem.b}} = ${{currentProblem.answer}}! ${{praise}}`;
      speakHu(praise);
      spawnConfetti();

      setTimeout(generateProblem, currentOp === 'mul' ? 950 : 650);
    }} else {{
      streak = 0;
      streakPillEl.textContent = `🔥 0 sorozat`;
      praiseBannerEl.classList.add('try-again');
      praiseBannerEl.textContent = '🤔 Majdnem! Próbáld meg még egyszer!';
      answerInputEl.classList.remove('shake');
      void answerInputEl.offsetWidth;
      answerInputEl.classList.add('shake');
      answerInputEl.select();
    }}
  }}

  opButtons.forEach(btn => {{
    btn.addEventListener('click', () => {{
      currentOp = btn.dataset.op;
      opButtons.forEach(b => {{
        const active = b === btn;
        b.classList.toggle('active', active);
        b.setAttribute('aria-pressed', String(active));
      }});
      praiseBannerEl.classList.remove('try-again');
      praiseBannerEl.textContent = currentOp === 'mul'
        ? `✖️ Szorzótábla (${{TABLE_SIZE}}×${{TABLE_SIZE}}): keresd a sárga kereszteződést!`
        : `🌟 Számoljunk 0 és ${{MAX_VAL}} között!`;
      generateProblem();
    }});
  }});

  btnCheck.addEventListener('click', checkAnswer);
  btnNext.addEventListener('click', generateProblem);
  btnHint.addEventListener('click', renderVisualHint);
  btnMute.addEventListener('click', () => {{
    soundEnabled = !soundEnabled;
    btnMute.textContent = soundEnabled ? '🔔 Hang: Be' : '🔕 Hang: Ki';
    if (!soundEnabled) {{
      const synth = getSpeechSynthesis();
      if (synth) synth.cancel();
    }}
  }});
  answerInputEl.addEventListener('keydown', (e) => {{
    if (e.key === 'Enter') checkAnswer();
  }});

  generateProblem();
</script>
</body>
</html>
"""
