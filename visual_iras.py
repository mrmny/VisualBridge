# HU: Vizuális ÍRÁS modul – kép felismerése beszéddel, majd betűről betűre írás magyar ABC kártyákkal
# EN: Visual WRITING module – spoken picture recognition followed by letter-by-letter spelling with Hungarian ABC cards

import json
import re

from visual_abc import HUNGARIAN_ABC, OPTIONAL_FOREIGN_LETTERS

# HU: Két- és háromjegyű magyar betűk sorrendben (leghosszabb egyezés először)
# EN: Multi-character Hungarian graphemes ordered longest-first for tokenization
_MULTI_GRAPHEMES = ("dzs", "cs", "dz", "gy", "ly", "ny", "sz", "ty", "zs")

# HU: Kép + szó gyűjtemény a Vizuális ÍRÁS feladathoz
# EN: Picture + word bank for Visual WRITING
WRITING_ITEMS = [
    {"word": "alma", "emoji": "🍎", "aliases": ["alma", "almát"]},
    {
        "word": "asztal",
        "svg": (
            '<svg viewBox="0 0 120 90" width="96" height="72" aria-hidden="true">'
            '<rect x="12" y="22" width="96" height="14" rx="4" fill="#b45309" stroke="#78350f" stroke-width="3"/>'
            '<rect x="22" y="36" width="10" height="42" rx="2" fill="#92400e"/>'
            '<rect x="88" y="36" width="10" height="42" rx="2" fill="#92400e"/>'
            '<rect x="36" y="36" width="7" height="32" rx="2" fill="#78350f" opacity="0.75"/>'
            '<rect x="77" y="36" width="7" height="32" rx="2" fill="#78350f" opacity="0.75"/>'
            "</svg>"
        ),
        "aliases": ["asztal", "asztalt"],
    },
    {"word": "szék", "emoji": "🪑", "aliases": ["szék", "széket"]},
    {"word": "ló", "emoji": "🐎", "aliases": ["ló", "lovat", "lovacska"]},
    {"word": "tehén", "emoji": "🐄", "aliases": ["tehén", "tehenet", "boci"]},
    {"word": "birka", "emoji": "🐑", "aliases": ["birka", "birkát", "bárány", "juh"]},
    {"word": "kakas", "emoji": "🐓", "aliases": ["kakas", "kakast"]},
    {"word": "tyúk", "emoji": "🐔", "aliases": ["tyúk", "tyúkot"]},
    {"word": "kacsa", "emoji": "🦆", "aliases": ["kacsa", "kacsát"]},
    {"word": "virág", "emoji": "🌸", "aliases": ["virág", "virágot"]},
    {"word": "sapka", "emoji": "🧢", "aliases": ["sapka", "sapkát"]},
    {"word": "kutya", "emoji": "🐶", "aliases": ["kutya", "kutyát", "kutyus"]},
    {"word": "cica", "emoji": "🐱", "aliases": ["cica", "cicát", "macska"]},
    {"word": "béka", "emoji": "🐸", "aliases": ["béka", "békát"]},
    {"word": "hal", "emoji": "🐟", "aliases": ["hal", "halat"]},
    {"word": "ház", "emoji": "🏠", "aliases": ["ház", "házat"]},
    {"word": "nap", "emoji": "☀️", "aliases": ["nap", "napot", "napocska"]},
    {"word": "hold", "emoji": "🌙", "aliases": ["hold", "holdat"]},
    {"word": "fa", "emoji": "🌳", "aliases": ["fa", "fát"]},
    {"word": "autó", "emoji": "🚗", "aliases": ["autó", "autót", "kocsi"]},
    {"word": "hajó", "emoji": "⛵", "aliases": ["hajó", "hajót"]},
    {"word": "banán", "emoji": "🍌", "aliases": ["banán", "banánt"]},
    {"word": "körte", "emoji": "🍐", "aliases": ["körte", "körtét"]},
    {"word": "citrom", "emoji": "🍋", "aliases": ["citrom", "citromot"]},
    {"word": "eper", "emoji": "🍓", "aliases": ["eper", "epret"]},
    {"word": "kenyér", "emoji": "🍞", "aliases": ["kenyér", "kenyeret"]},
    {"word": "sajt", "emoji": "🧀", "aliases": ["sajt", "sajtot"]},
    {"word": "labda", "emoji": "⚽", "aliases": ["labda", "labdát"]},
    {"word": "lufi", "emoji": "🎈", "aliases": ["lufi", "lufit"]},
    {"word": "csillag", "emoji": "⭐", "aliases": ["csillag", "csillagot"]},
]


def tokenize_hungarian_word(word: str) -> list[str]:
    """
    HU: Magyar szót betűkártyák sorozatává bont (figyelembe véve a többjegyű betűket: Cs, Dz, Dzs, Gy, Ly, Ny, Sz, Ty, Zs).
    EN: Tokenizes a Hungarian word into Hungarian ABC letter cards (handling digraphs/trigraphs).
    """
    low = word.strip().lower()
    tokens: list[str] = []
    i = 0
    while i < len(low):
        matched = None
        for g in _MULTI_GRAPHEMES:
            if low.startswith(g, i):
                matched = g
                break
        if matched:
            tokens.append(matched.capitalize())
            i += len(matched)
        else:
            tokens.append(low[i].upper())
            i += 1
    return tokens


def evaluate_spelling_step(entered: list[str], target: list[str]) -> dict:
    """
    HU: Kiértékeli a jelenleg beírt betűsorozatot a célbetűkhöz képest.
        Visszaadja az állapotot (`status`: 'empty' | 'progress' | 'wrong_last' | 'check_earlier' | 'complete'),
        az első hibás pozíciót (`first_wrong_index`), és a magyar visszajelző szöveget (`message`).
    EN: Evaluates the current entered letter list against target letters and returns status and Hungarian feedback.
    """
    if not entered:
        return {
            "status": "empty",
            "first_wrong_index": -1,
            "message": "Nyomd meg sorrendben az ABC kártyákat!",
        }

    norm_entered = [e.strip().lower() for e in entered]
    norm_target = [t.strip().lower() for t in target]

    first_wrong = -1
    for idx, ch in enumerate(norm_entered):
        if idx >= len(norm_target) or ch != norm_target[idx]:
            first_wrong = idx
            break

    if first_wrong == -1:
        if len(norm_entered) == len(norm_target):
            return {
                "status": "complete",
                "first_wrong_index": -1,
                "message": "Tökéletes, telitalálat!",
            }
        return {
            "status": "progress",
            "first_wrong_index": -1,
            "message": "Helyes, következő betű!",
        }

    if first_wrong == len(norm_entered) - 1:
        return {
            "status": "wrong_last",
            "first_wrong_index": first_wrong,
            "message": "Jól gondold meg!",
        }

    return {
        "status": "check_earlier",
        "first_wrong_index": first_wrong,
        "message": "Légyszíves, ellenőrizd le!",
    }


def match_spoken_word(transcript: str, item: dict) -> bool:
    """
    HU: Ellenőrzi, hogy a felismert beszéd megfelel-e a képen látható szónak.
    EN: Checks whether the recognized speech transcript matches the pictured word.
    """
    cleaned = re.sub(r"[^\w\sáéíóöőúüű]", " ", transcript.lower(), flags=re.UNICODE)
    norm = " ".join(cleaned.split())
    if not norm:
        return False

    accepted = {item["word"].lower()}
    for alias in item.get("aliases", []):
        accepted.add(alias.lower())

    if norm in accepted:
        return True
    return any(tok in accepted for tok in norm.split())


def render_visual_iras_html(speech_rate: float = 1.0) -> str:
    """
    HU: Létrehozza a Vizuális ÍRÁS interaktív HTML/CSS/JS felületét.
        1. lépés: Megmutat egy képet, a gyerek kimondja (mikrofon vagy tartalék gomb) -> "Gratulálok, valóban az van a képen!"
        2. lépés: Alatta megjelennek a ______ mezők, ahova az ABC kártyákkal betűről betűre beírható a szó,
                  valós idejű visszajelzéssel és Töröl gombbal.
    EN: Generates the interactive HTML/CSS/JS UI for Visual WRITING.
    """
    safe_rate = max(0.5, min(2.0, float(speech_rate)))
    enriched_items = [
        {
            **item,
            "letters": tokenize_hungarian_word(item["word"]),
        }
        for item in WRITING_ITEMS
    ]
    keyboard_letters = [
        item["upper"]
        for item in HUNGARIAN_ABC
        if item["upper"] not in OPTIONAL_FOREIGN_LETTERS
    ]

    items_json = json.dumps(enriched_items, ensure_ascii=False)
    keyboard_json = json.dumps(keyboard_letters, ensure_ascii=False)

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
    --warn: #d97706;
    --danger: #dc2626;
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

  .stat-pill {{
    font-weight: 800;
    font-size: 0.95rem;
    padding: 6px 14px;
    border-radius: 999px;
    background: #fef3c7;
    color: #b45309;
    border: 1px solid #fde68a;
  }}

  .heard-pill {{
    font-size: 0.86rem;
    color: #475569;
    background: #f1f5f9;
    padding: 5px 12px;
    border-radius: 999px;
    border: 1px solid #cbd5e1;
  }}

  .feedback-banner {{
    font-weight: 800;
    font-size: 1rem;
    padding: 8px 16px;
    border-radius: 999px;
    border: 1.5px solid #86efac;
    background: #dcfce7;
    color: #15803d;
    min-height: 38px;
    display: inline-flex;
    align-items: center;
    gap: 6px;
  }}

  .feedback-banner.info {{
    background: #eff6ff;
    color: #1d4ed8;
    border-color: #93c5fd;
  }}

  .feedback-banner.warn {{
    background: #fef3c7;
    color: #b45309;
    border-color: #fcd34d;
  }}

  .feedback-banner.danger {{
    background: #fee2e2;
    color: #b91c1c;
    border-color: #fca5a5;
  }}

  /* Picture stage */
  .stage-card {{
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
    padding: 18px 22px;
    background: linear-gradient(135deg, #fffbeb 0%, #fef3c7 100%);
    border: 2px solid #fde68a;
    border-radius: 18px;
    margin-bottom: 16px;
  }}

  .picture-wrap {{
    display: flex;
    align-items: center;
    gap: 18px;
  }}

  .picture-frame {{
    width: 118px;
    height: 118px;
    border-radius: 20px;
    background: #ffffff;
    border: 3px solid var(--accent);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 4.5rem;
    box-shadow: 0 6px 16px rgba(245, 158, 11, 0.2);
    user-select: none;
  }}

  .stage-title {{
    font-size: 1.18rem;
    font-weight: 800;
    color: #78350f;
  }}

  .stage-sub {{
    font-size: 0.92rem;
    color: #92400e;
    margin-top: 4px;
  }}

  .controls-group {{
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    align-items: center;
  }}

  .action-btn {{
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 10px 16px;
    border-radius: 12px;
    border: none;
    font-size: 0.95rem;
    font-weight: 700;
    cursor: pointer;
    transition: transform 0.15s ease, box-shadow 0.15s ease;
  }}

  .action-btn:active {{
    transform: scale(0.97);
  }}

  .btn-mic {{
    background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
    color: #ffffff;
    box-shadow: 0 4px 10px rgba(239, 68, 68, 0.25);
  }}

  .btn-mic.listening {{
    background: linear-gradient(135deg, #16a34a 0%, #15803d 100%);
    box-shadow: 0 0 0 4px rgba(22, 163, 74, 0.25);
    animation: pulse-mic 1.4s infinite;
  }}

  .btn-confirm {{
    background: linear-gradient(135deg, #3b82f6 0%, #1d4ed8 100%);
    color: #ffffff;
    box-shadow: 0 4px 10px rgba(59, 130, 246, 0.25);
  }}

  .btn-secondary {{
    background: #ffffff;
    color: #1e293b;
    border: 1.5px solid #cbd5e1;
  }}

  @keyframes pulse-mic {{
    0%, 100% {{ box-shadow: 0 0 0 3px rgba(22, 163, 74, 0.28); }}
    50% {{ box-shadow: 0 0 0 9px rgba(22, 163, 74, 0.08); }}
  }}

  /* Spelling workspace (unlocked after speaking the word) */
  .writing-workspace {{
    background: #ffffff;
    border: 2px solid #cbd5e1;
    border-radius: 18px;
    padding: 18px;
    box-shadow: 0 4px 14px rgba(15, 23, 42, 0.05);
  }}

  .writing-workspace.locked {{
    opacity: 0.45;
    pointer-events: none;
  }}

  .slots-bar {{
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    padding: 14px 16px;
    background: #f8fafc;
    border: 1.5px solid #e2e8f0;
    border-radius: 14px;
    margin-bottom: 16px;
  }}

  .slots-row {{
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
    align-items: center;
  }}

  .letter-slot {{
    min-width: 56px;
    height: 62px;
    padding: 0 10px;
    border-radius: 12px;
    border-bottom: 4px solid #64748b;
    background: #ffffff;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1.85rem;
    font-weight: 900;
    color: #0f172a;
    box-shadow: 0 2px 6px rgba(15, 23, 42, 0.07);
  }}

  .letter-slot.active-slot {{
    border-bottom-color: var(--primary);
    box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.2);
  }}

  .letter-slot.correct {{
    background: #dcfce7;
    border-bottom-color: var(--success);
    color: #15803d;
  }}

  .letter-slot.wrong {{
    background: #fee2e2;
    border-bottom-color: var(--danger);
    color: #b91c1c;
    animation: shake-x 0.35s ease;
  }}

  @keyframes shake-x {{
    0%, 100% {{ transform: translateX(0); }}
    25% {{ transform: translateX(-5px); }}
    75% {{ transform: translateX(5px); }}
  }}

  .btn-delete {{
    background: linear-gradient(135deg, #f97316 0%, #ea580c 100%);
    color: #ffffff;
    box-shadow: 0 4px 10px rgba(249, 115, 22, 0.25);
  }}

  .btn-next-word {{
    background: linear-gradient(135deg, #16a34a 0%, #15803d 100%);
    color: #ffffff;
    box-shadow: 0 4px 10px rgba(22, 163, 74, 0.25);
  }}

  /* Hungarian ABC cards keyboard */
  .abc-keyboard {{
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(64px, 1fr));
    gap: 8px;
  }}

  .abc-key {{
    height: 54px;
    border-radius: 12px;
    border: 2px solid #cbd5e1;
    background: linear-gradient(180deg, #ffffff 0%, #f1f5f9 100%);
    color: #1e293b;
    font-size: 1.2rem;
    font-weight: 800;
    cursor: pointer;
    box-shadow: 0 3px 0 #cbd5e1;
    transition: transform 0.1s ease, background 0.15s ease, border-color 0.15s ease;
  }}

  .abc-key:hover {{
    border-color: var(--primary);
    background: #eff6ff;
    transform: translateY(-2px);
  }}

  .abc-key:active {{
    transform: translateY(1px);
    box-shadow: 0 1px 0 #cbd5e1;
  }}

  .confetti-piece {{
    position: fixed;
    width: 10px;
    height: 10px;
    border-radius: 2px;
    pointer-events: none;
    z-index: 9999;
    animation: confetti-drop 1.3s ease-out forwards;
  }}

  @keyframes confetti-drop {{
    0% {{ opacity: 1; transform: translateY(0) rotate(0deg); }}
    100% {{ opacity: 0; transform: translateY(160px) rotate(360deg); }}
  }}

  @media (prefers-reduced-motion: reduce) {{
    .action-btn, .abc-key {{
      transition: none !important;
      animation: none !important;
    }}
    .confetti-piece {{ display: none !important; }}
  }}
</style>
</head>
<body>
  <!-- Score, mic transcript & live feedback -->
  <div class="status-row">
    <div style="display:flex; align-items:center; gap:10px; flex-wrap:wrap;">
      <span class="stat-pill" id="score-pill">⭐ 0 szó leírva</span>
      <span class="heard-pill" id="heard-pill">🎤 Még nem hallgatok</span>
    </div>
    <div class="feedback-banner info" id="feedback-banner" aria-live="polite">
      👀 Nézd meg a képet, és mondd ki hangosan, mi van rajta!
    </div>
  </div>

  <!-- Step 1: Picture & Speech Recognition -->
  <div class="stage-card">
    <div class="picture-wrap">
      <div class="picture-frame" id="picture-frame">🍎</div>
      <div>
        <div class="stage-title" id="stage-title">Mit látsz a képen?</div>
        <div class="stage-sub" id="stage-sub">Mondd ki a mikrofont használva (vagy nyomd meg a gombot), aztán írjuk le együtt!</div>
      </div>
    </div>
    <div class="controls-group">
      <button type="button" class="action-btn btn-mic" id="btn-mic">🎙️ Mikrofon indítása</button>
      <button type="button" class="action-btn btn-confirm" id="btn-spoken">✨ Kimondtam / Megvan!</button>
      <button type="button" class="action-btn btn-secondary" id="btn-hint">🔊 Súgó</button>
      <button type="button" class="action-btn btn-secondary" id="btn-skip">⏭️ Másik kép</button>
      <button type="button" class="action-btn btn-secondary" id="btn-mute">🔔 Hang: Be</button>
    </div>
  </div>

  <!-- Step 2: ______ slots + Delete + Hungarian ABC card keyboard -->
  <div class="writing-workspace locked" id="writing-workspace">
    <div class="slots-bar">
      <div class="slots-row" id="slots-row" aria-label="Betűhelyek"></div>
      <div class="controls-group">
        <button type="button" class="action-btn btn-delete" id="btn-delete">⌫ Töröl</button>
        <button type="button" class="action-btn btn-secondary" id="btn-clear">🗑️ Újra</button>
        <button type="button" class="action-btn btn-next-word" id="btn-next-word" style="display:none;">➡️ Következő kép</button>
      </div>
    </div>
    <div class="abc-keyboard" id="abc-keyboard" aria-label="Magyar ABC kártyák"></div>
  </div>

<script>
  const ITEMS = {items_json};
  const KEYBOARD = {keyboard_json};
  const SPEECH_RATE = {safe_rate};

  let order = [];
  let orderPos = 0;
  let currentItem = null;
  let stage = 'speak'; // 'speak' | 'spell' | 'done'
  let entered = [];
  let score = 0;
  let soundEnabled = true;
  let isListening = false;
  let recognition = null;

  const scorePillEl = document.getElementById('score-pill');
  const heardPillEl = document.getElementById('heard-pill');
  const feedbackBannerEl = document.getElementById('feedback-banner');
  const pictureFrameEl = document.getElementById('picture-frame');
  const stageTitleEl = document.getElementById('stage-title');
  const stageSubEl = document.getElementById('stage-sub');
  const workspaceEl = document.getElementById('writing-workspace');
  const slotsRowEl = document.getElementById('slots-row');
  const keyboardEl = document.getElementById('abc-keyboard');
  const btnMic = document.getElementById('btn-mic');
  const btnSpoken = document.getElementById('btn-spoken');
  const btnHint = document.getElementById('btn-hint');
  const btnSkip = document.getElementById('btn-skip');
  const btnMute = document.getElementById('btn-mute');
  const btnDelete = document.getElementById('btn-delete');
  const btnClear = document.getElementById('btn-clear');
  const btnNextWord = document.getElementById('btn-next-word');

  function shuffleOrder() {{
    order = ITEMS.map((_, idx) => idx);
    for (let i = order.length - 1; i > 0; i--) {{
      const j = Math.floor(Math.random() * (i + 1));
      [order[i], order[j]] = [order[j], order[i]];
    }}
    orderPos = 0;
  }}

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

  function getSpeechRecognitionCtor() {{
    try {{
      if (window.parent && (window.parent.SpeechRecognition || window.parent.webkitSpeechRecognition)) {{
        return window.parent.SpeechRecognition || window.parent.webkitSpeechRecognition;
      }}
    }} catch (e) {{}}
    return window.SpeechRecognition || window.webkitSpeechRecognition || null;
  }}

  function setFeedback(text, kind) {{
    feedbackBannerEl.className = 'feedback-banner ' + (kind || '');
    feedbackBannerEl.textContent = text;
  }}

  function spawnConfetti() {{
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    const rect = pictureFrameEl.getBoundingClientRect();
    const colors = ['#f59e0b', '#3b82f6', '#22c55e', '#ec4899', '#8b5cf6'];
    for (let i = 0; i < 16; i++) {{
      const p = document.createElement('div');
      p.className = 'confetti-piece';
      p.style.left = (rect.left + rect.width / 2 + (Math.random() - 0.5) * 140) + 'px';
      p.style.top = (rect.top + rect.height / 2 + (Math.random() - 0.5) * 40) + 'px';
      p.style.background = colors[i % colors.length];
      document.body.appendChild(p);
      setTimeout(() => p.remove(), 1350);
    }}
  }}

  function evaluateEntered() {{
    const target = currentItem.letters;
    if (entered.length === 0) {{
      return {{ status: 'empty', firstWrong: -1, msg: 'Írd le alul a betűkártyákkal, mi van a képen!' }};
    }}
    let firstWrong = -1;
    for (let i = 0; i < entered.length; i++) {{
      if (entered[i].toLowerCase() !== target[i].toLowerCase()) {{
        firstWrong = i;
        break;
      }}
    }}
    if (firstWrong === -1) {{
      if (entered.length === target.length) {{
        return {{ status: 'complete', firstWrong: -1, msg: '🎉 Tökéletes, telitalálat!' }};
      }}
      return {{ status: 'progress', firstWrong: -1, msg: '✅ Helyes, következő betű!' }};
    }}
    if (firstWrong === entered.length - 1) {{
      return {{ status: 'wrong_last', firstWrong, msg: '🤔 Jól gondold meg!' }};
    }}
    return {{ status: 'check_earlier', firstWrong, msg: '🔎 Légyszíves, ellenőrizd le!' }};
  }}

  function renderSlots() {{
    const target = currentItem.letters;
    const evalRes = evaluateEntered();
    slotsRowEl.innerHTML = '';

    target.forEach((_, idx) => {{
      const slot = document.createElement('div');
      slot.className = 'letter-slot';
      if (idx < entered.length) {{
        slot.textContent = entered[idx].toUpperCase();
        if (evalRes.firstWrong === -1 || idx < evalRes.firstWrong) {{
          slot.classList.add('correct');
        }} else {{
          slot.classList.add('wrong');
        }}
      }} else {{
        slot.textContent = '_';
        if (stage === 'spell' && idx === entered.length) {{
          slot.classList.add('active-slot');
        }}
      }}
      slotsRowEl.appendChild(slot);
    }});
  }}

  function buildKeyboard() {{
    keyboardEl.innerHTML = '';
    KEYBOARD.forEach(letter => {{
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'abc-key';
      btn.textContent = letter.toUpperCase();
      btn.addEventListener('click', () => onPressLetter(letter));
      keyboardEl.appendChild(btn);
    }});
  }}

  function loadNextPicture() {{
    if (orderPos >= order.length) {{
      shuffleOrder();
    }}
    currentItem = ITEMS[order[orderPos++]];
    stage = 'speak';
    entered = [];

    if (currentItem.svg) {{
      pictureFrameEl.innerHTML = currentItem.svg;
    }} else {{
      pictureFrameEl.textContent = currentItem.emoji;
    }}

    stageTitleEl.textContent = 'Mit látsz a képen?';
    stageSubEl.textContent = 'Mondd ki hangosan, aztán írjuk le együtt a betűkártyákkal!';
    workspaceEl.classList.add('locked');
    btnSpoken.disabled = false;
    btnNextWord.style.display = 'none';
    setFeedback('👀 Nézd meg a képet, és mondd ki, mi van rajta!', 'info');
    renderSlots();
  }}

  function unlockSpellingStage() {{
    if (stage !== 'speak') return;
    stage = 'spell';
    workspaceEl.classList.remove('locked');
    btnSpoken.disabled = true;
    stageTitleEl.textContent = `Írjuk le: „${{currentItem.word}}”`;
    stageSubEl.textContent = 'Nyomd meg sorrendben az ABC kártyákat!';
    const praise = `Gratulálok, valóban ${{currentItem.word}} van a képen!`;
    setFeedback(`🎉 ${{praise}}`, '');
    speakHu(praise);
    renderSlots();
  }}

  function onPressLetter(letter) {{
    if (stage !== 'spell') return;
    if (entered.length >= currentItem.letters.length) return;

    entered.push(letter);
    const evalRes = evaluateEntered();
    renderSlots();

    if (evalRes.status === 'complete') {{
      stage = 'done';
      score++;
      scorePillEl.textContent = `⭐ ${{score}} szó leírva`;
      setFeedback(`🎉 Tökéletes, telitalálat! (${{currentItem.word.toUpperCase()}})`, '');
      speakHu(`${{currentItem.word}}. Tökéletes, telitalálat!`);
      spawnConfetti();
      btnNextWord.style.display = 'inline-flex';
    }} else if (evalRes.status === 'progress') {{
      setFeedback('✅ Helyes, következő betű!', '');
      speakHu('Helyes, következő betű!');
    }} else if (evalRes.status === 'wrong_last') {{
      setFeedback('🤔 Jól gondold meg!', 'warn');
      speakHu('Jól gondold meg!');
    }} else {{
      setFeedback('🔎 Légyszíves, ellenőrizd le!', 'danger');
      speakHu('Légyszíves, ellenőrizd le!');
    }}
  }}

  function onDeleteLast() {{
    if (stage !== 'spell' || entered.length === 0) return;
    entered.pop();
    const evalRes = evaluateEntered();
    renderSlots();

    if (evalRes.status === 'empty') {{
      setFeedback('Nyomd meg sorrendben az ABC kártyákat!', 'info');
    }} else if (evalRes.status === 'progress') {{
      setFeedback('✅ Helyes, következő betű!', '');
    }} else {{
      setFeedback('🔎 Légyszíves, ellenőrizd le!', 'warn');
    }}
  }}

  function matchesSpokenWord(transcript, item) {{
    const norm = transcript
      .toLowerCase()
      .replace(/[^\\w\\sáéíóöőúüű]/g, ' ')
      .replace(/\\s+/g, ' ')
      .trim();
    if (!norm) return false;
    const accepted = [item.word.toLowerCase(), ...(item.aliases || []).map(a => a.toLowerCase())];
    if (accepted.includes(norm)) return true;
    return norm.split(' ').some(tok => accepted.includes(tok));
  }}

  function startMic() {{
    const SpeechRec = getSpeechRecognitionCtor();
    if (!SpeechRec) {{
      heardPillEl.textContent = '⚠️ A böngésző nem támogatja a mikrofont – használd a „Kimondtam / Megvan!” gombot!';
      return;
    }}
    if (isListening && recognition) {{
      isListening = false;
      recognition.stop();
      btnMic.classList.remove('listening');
      btnMic.textContent = '🎙️ Mikrofon indítása';
      heardPillEl.textContent = '🎤 Mikrofon szünetel';
      return;
    }}

    recognition = new SpeechRec();
    recognition.lang = 'hu-HU';
    recognition.continuous = true;
    recognition.interimResults = true;

    recognition.onstart = () => {{
      isListening = true;
      btnMic.classList.add('listening');
      btnMic.textContent = '🟢 Hallgatlak... (Leállítás)';
      heardPillEl.textContent = '🎤 Figyelek, mondd ki mit látsz!';
    }};

    recognition.onresult = (event) => {{
      if (stage !== 'speak' || !currentItem) return;
      for (let i = event.resultIndex; i < event.results.length; i++) {{
        const transcript = event.results[i][0].transcript;
        heardPillEl.textContent = `🎤 Ezt hallottam: „${{transcript.trim()}}”`;
        if (matchesSpokenWord(transcript, currentItem)) {{
          unlockSpellingStage();
          break;
        }}
      }}
    }};

    recognition.onerror = (event) => {{
      const err = event.error || 'unknown';
      if (err === 'not-allowed' || err === 'service-not-allowed' || err === 'audio-capture') {{
        isListening = false;
        btnMic.classList.remove('listening');
        btnMic.textContent = '🎙️ Mikrofon indítása';
        heardPillEl.textContent = '⚠️ Mikrofon nem elérhető – használd a „Kimondtam / Megvan!” gombot!';
      }} else if (err === 'no-speech') {{
        heardPillEl.textContent = '🎤 Nem hallottam beszédet, próbáld hangosabban!';
      }} else if (err !== 'aborted') {{
        heardPillEl.textContent = `⚠️ Hangfelismerési hiba (${{err}})`;
      }}
    }};

    recognition.onend = () => {{
      if (isListening) {{
        try {{ recognition.start(); }} catch (e) {{}}
      }} else {{
        btnMic.classList.remove('listening');
        btnMic.textContent = '🎙️ Mikrofon indítása';
      }}
    }};

    try {{
      recognition.start();
    }} catch (e) {{
      heardPillEl.textContent = '⚠️ Nem sikerült elindítani a mikrofont.';
    }}
  }}

  btnMic.addEventListener('click', startMic);
  btnSpoken.addEventListener('click', unlockSpellingStage);
  btnHint.addEventListener('click', () => {{
    if (currentItem) speakHu(currentItem.word);
  }});
  btnSkip.addEventListener('click', loadNextPicture);
  btnMute.addEventListener('click', () => {{
    soundEnabled = !soundEnabled;
    btnMute.textContent = soundEnabled ? '🔔 Hang: Be' : '🔕 Hang: Ki';
    if (!soundEnabled) {{
      const synth = getSpeechSynthesis();
      if (synth) synth.cancel();
    }}
  }});
  btnDelete.addEventListener('click', onDeleteLast);
  btnClear.addEventListener('click', () => {{
    if (stage !== 'spell') return;
    entered = [];
    renderSlots();
    setFeedback('Nyomd meg sorrendben az ABC kártyákat!', 'info');
  }});
  btnNextWord.addEventListener('click', loadNextPicture);

  document.addEventListener('keydown', (e) => {{
    if (e.key === 'Backspace' && stage === 'spell') {{
      e.preventDefault();
      onDeleteLast();
    }}
  }});

  shuffleOrder();
  buildKeyboard();
  loadNextPicture();
</script>
</body>
</html>
"""
