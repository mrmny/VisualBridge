# HU: Vizuális ABC modul – 44 betűs magyar ábécé, beszédfelismerés-illesztés és interaktív kártyafordító felület
# EN: Visual ABC module – 44-letter Hungarian alphabet, speech-matching helpers, and interactive card-flip UI

import json
import re

# HU: A teljes 44 betűs magyar ábécé sorrendben, az elfogadott kiejtett/felismert alakokkal
# EN: The full 44-letter Hungarian alphabet in order, with accepted spoken/recognized forms
HUNGARIAN_ABC = [
    {"upper": "A", "lower": "a", "accepted": ["a", "aa", "ah"]},
    {"upper": "Á", "lower": "á", "accepted": ["á", "áá"]},
    {"upper": "B", "lower": "b", "accepted": ["b", "bé", "be", "bö"]},
    {"upper": "C", "lower": "c", "accepted": ["c", "cé", "ce", "cö"]},
    {"upper": "Cs", "lower": "cs", "accepted": ["cs", "csé", "cse", "cseh", "csö"]},
    {"upper": "D", "lower": "d", "accepted": ["d", "dé", "de", "dö"]},
    {"upper": "Dz", "lower": "dz", "accepted": ["dz", "dzé", "dze", "dzö"]},
    {"upper": "Dzs", "lower": "dzs", "accepted": ["dzs", "dzsé", "dzse", "dzsö"]},
    {"upper": "E", "lower": "e", "accepted": ["e", "ee", "eh"]},
    {"upper": "É", "lower": "é", "accepted": ["é", "éé"]},
    {"upper": "F", "lower": "f", "accepted": ["f", "ef", "eff", "fő"]},
    {"upper": "G", "lower": "g", "accepted": ["g", "gé", "ge", "gö"]},
    {"upper": "Gy", "lower": "gy", "accepted": ["gy", "gyé", "gye", "gyö"]},
    {"upper": "H", "lower": "h", "accepted": ["h", "há", "ha", "hö"]},
    {"upper": "I", "lower": "i", "accepted": ["i", "ii"]},
    {"upper": "Í", "lower": "í", "accepted": ["í", "íí"]},
    {"upper": "J", "lower": "j", "accepted": ["j", "jé", "je", "jö"]},
    {"upper": "K", "lower": "k", "accepted": ["k", "ká", "ka", "kö"]},
    {"upper": "L", "lower": "l", "accepted": ["l", "el", "ell", "lö"]},
    {"upper": "Ly", "lower": "ly", "accepted": ["ly", "elipszilon", "ellipszilon", "ely"]},
    {"upper": "M", "lower": "m", "accepted": ["m", "em", "emm", "mö"]},
    {"upper": "N", "lower": "n", "accepted": ["n", "en", "enn", "nő"]},
    {"upper": "Ny", "lower": "ny", "accepted": ["ny", "eny", "enny", "nyö"]},
    {"upper": "O", "lower": "o", "accepted": ["o", "oo"]},
    {"upper": "Ó", "lower": "ó", "accepted": ["ó", "óó"]},
    {"upper": "Ö", "lower": "ö", "accepted": ["ö", "öö"]},
    {"upper": "Ő", "lower": "ő", "accepted": ["ő", "őő"]},
    {"upper": "P", "lower": "p", "accepted": ["p", "pé", "pe", "pö"]},
    {"upper": "Q", "lower": "q", "accepted": ["q", "kú", "ku", "kju"]},
    {"upper": "R", "lower": "r", "accepted": ["r", "er", "err", "rö"]},
    {"upper": "S", "lower": "s", "accepted": ["s", "es", "ess", "sö"]},
    {"upper": "Sz", "lower": "sz", "accepted": ["sz", "esz", "essz", "szö"]},
    {"upper": "T", "lower": "t", "accepted": ["t", "té", "te", "tö"]},
    {"upper": "Ty", "lower": "ty", "accepted": ["ty", "tyé", "tye", "työ"]},
    {"upper": "U", "lower": "u", "accepted": ["u", "uu"]},
    {"upper": "Ú", "lower": "ú", "accepted": ["ú", "úú"]},
    {"upper": "Ü", "lower": "ü", "accepted": ["ü", "üü"]},
    {"upper": "Ű", "lower": "ű", "accepted": ["ű", "űű"]},
    {"upper": "V", "lower": "v", "accepted": ["v", "vé", "ve", "vö"]},
    {"upper": "W", "lower": "w", "accepted": ["w", "dupla vé", "duplavé", "dupla ve"]},
    {"upper": "X", "lower": "x", "accepted": ["x", "iksz", "ix", "eksz", "ex"]},
    {"upper": "Y", "lower": "y", "accepted": ["y", "ipszilon", "ypsilon", "öpszilon", "üpszilon"]},
    {"upper": "Z", "lower": "z", "accepted": ["z", "zé", "ze", "zö"]},
    {"upper": "Zs", "lower": "zs", "accepted": ["zs", "zsé", "zse", "zsö"]},
]

# HU: Dicsérő és motiváló mondatok a gyereknek
# EN: Praise and motivating phrases for the child
PRAISE_MESSAGES = [
    "Ügyes vagy!",
    "Szuper!",
    "Csodás!",
    "Nagyszerű!",
    "Fantasztikus!",
    "Bravó!",
    "Nagyon jó!",
    "Büszke vagyok rád!",
    "Remekül mondtad!",
    "Csillagos ötös!",
]

MILESTONE_MESSAGES = {
    10: "Már 10 betű megvan! Csak így tovább!",
    22: "Félúton jársz, szuper ügyes vagy!",
    35: "Már majdnem az egész ábécé kész! Hajrá!",
    44: "Gratulálok! Mind a 44 betűt kimondtad! Igazi ABC-bajnok vagy!",
}

OPTIONAL_FOREIGN_LETTERS = ("Q", "W", "X", "Y")

# HU: Kezdőbetűs szavak és képek (emojik) a Szótanulás módhoz (nem mindig ugyanaz jelenik meg)
# EN: Word pools with emojis per Hungarian letter for the Word Learning mode
LETTER_WORDS = {
    "A": [{"emoji": "🍎", "word": "alma"}, {"emoji": "🪑", "word": "asztal"}, {"emoji": "🚗", "word": "autó"}],
    "Á": [{"emoji": "🛏️", "word": "ágy"}, {"emoji": "🌿", "word": "ág"}, {"emoji": "🐾", "word": "állat"}],
    "B": [{"emoji": "🐸", "word": "béka"}, {"emoji": "🍌", "word": "banán"}, {"emoji": "🐞", "word": "bogár"}],
    "C": [{"emoji": "🍋", "word": "citrom"}, {"emoji": "🐱", "word": "cica"}, {"emoji": "🍬", "word": "cukor"}],
    "Cs": [{"emoji": "🍫", "word": "csoki"}, {"emoji": "⭐", "word": "csillag"}, {"emoji": "🥾", "word": "csizma"}],
    "D": [{"emoji": "🥁", "word": "dob"}, {"emoji": "🦕", "word": "dínó"}, {"emoji": "🥜", "word": "dió"}],
    "Dzs": [{"emoji": "🌴", "word": "dzsungel"}, {"emoji": "🥋", "word": "dzsúdó"}, {"emoji": "🥤", "word": "dzsúsz"}],
    "E": [{"emoji": "🐭", "word": "egér"}, {"emoji": "☂️", "word": "esernyő"}, {"emoji": "🍓", "word": "eper"}],
    "É": [{"emoji": "🌙", "word": "éjszaka"}, {"emoji": "🍰", "word": "édes"}, {"emoji": "🧭", "word": "észak"}],
    "F": [{"emoji": "🌳", "word": "fa"}, {"emoji": "🍦", "word": "fagyi"}, {"emoji": "🐺", "word": "farkas"}],
    "G": [{"emoji": "🍄", "word": "gomba"}, {"emoji": "🦢", "word": "gólya"}, {"emoji": "⚽", "word": "golyó"}],
    "Gy": [{"emoji": "🕯️", "word": "gyertya"}, {"emoji": "💍", "word": "gyűrű"}, {"emoji": "🦎", "word": "gyík"}],
    "H": [{"emoji": "🏠", "word": "ház"}, {"emoji": "⛄", "word": "hóember"}, {"emoji": "🐟", "word": "hal"}],
    "I": [{"emoji": "🏫", "word": "iskola"}, {"emoji": "🥛", "word": "ital"}, {"emoji": "✏️", "word": "irka"}],
    "Í": [{"emoji": "🏹", "word": "íj"}, {"emoji": "📝", "word": "írás"}, {"emoji": "💎", "word": "írisz"}],
    "J": [{"emoji": "🧊", "word": "jég"}, {"emoji": "🐑", "word": "juh"}, {"emoji": "🧸", "word": "játék"}],
    "K": [{"emoji": "🐶", "word": "kutya"}, {"emoji": "👑", "word": "korona"}, {"emoji": "🍐", "word": "körte"}],
    "L": [{"emoji": "🐎", "word": "ló"}, {"emoji": "🎈", "word": "lufi"}, {"emoji": "🦆", "word": "lúd"}],
    "Ly": [{"emoji": "🕳️", "word": "lyuk"}, {"emoji": "🧀", "word": "lyukas"}, {"emoji": "📎", "word": "lyukasztó"}],
    "M": [{"emoji": "🐒", "word": "majom"}, {"emoji": "🍯", "word": "méz"}, {"emoji": "🐿️", "word": "mókus"}],
    "N": [{"emoji": "☀️", "word": "nap"}, {"emoji": "🍊", "word": "narancs"}, {"emoji": "👵", "word": "néni"}],
    "Ny": [{"emoji": "🐰", "word": "nyúl"}, {"emoji": "🌻", "word": "nyár"}, {"emoji": "🧣", "word": "nyak"}],
    "O": [{"emoji": "🦁", "word": "oroszlán"}, {"emoji": "👃", "word": "orr"}, {"emoji": "🫒", "word": "olaj"}],
    "Ó": [{"emoji": "⌚", "word": "óra"}, {"emoji": "🧸", "word": "óvoda"}, {"emoji": "🌊", "word": "óceán"}],
    "Ö": [{"emoji": "🤗", "word": "ölelés"}, {"emoji": "🦺", "word": "öv"}, {"emoji": "5️⃣", "word": "öt"}],
    "Ő": [{"emoji": "🦌", "word": "őz"}, {"emoji": "🍂", "word": "ősz"}, {"emoji": "🛡️", "word": "őr"}],
    "P": [{"emoji": "🦋", "word": "pillangó"}, {"emoji": "🍅", "word": "paradicsom"}, {"emoji": "🍕", "word": "pizza"}],
    "Q": [{"emoji": "🏍️", "word": "quad"}, {"emoji": "👑", "word": "queen"}],
    "R": [{"emoji": "🦊", "word": "róka"}, {"emoji": "🚀", "word": "rakéta"}, {"emoji": "🌹", "word": "rózsa"}],
    "S": [{"emoji": "🦔", "word": "sün"}, {"emoji": "🧀", "word": "sajt"}, {"emoji": "🧣", "word": "sál"}],
    "Sz": [{"emoji": "🍇", "word": "szőlő"}, {"emoji": "❤️", "word": "szív"}, {"emoji": "👁️", "word": "szem"}],
    "T": [{"emoji": "🐢", "word": "teknős"}, {"emoji": "🍰", "word": "torta"}, {"emoji": "🐯", "word": "tigris"}],
    "Ty": [{"emoji": "🐔", "word": "tyúk"}, {"emoji": "🥚", "word": "tyúktojás"}],
    "U": [{"emoji": "🛣️", "word": "utca"}, {"emoji": "☝️", "word": "ujj"}, {"emoji": "🦘", "word": "ugrás"}],
    "Ú": [{"emoji": "🛣️", "word": "út"}, {"emoji": "📰", "word": "újság"}, {"emoji": "🏊", "word": "úszás"}],
    "Ü": [{"emoji": "🍾", "word": "üveg"}, {"emoji": "🎉", "word": "ünnep"}, {"emoji": "🪑", "word": "ülés"}],
    "Ű": [{"emoji": "🚀", "word": "űrhajó"}, {"emoji": "👾", "word": "űrlény"}, {"emoji": "🌌", "word": "űr"}],
    "V": [{"emoji": "🚂", "word": "vonat"}, {"emoji": "🌺", "word": "virág"}, {"emoji": "💧", "word": "víz"}],
    "W": [{"emoji": "🧇", "word": "waffle"}, {"emoji": "📶", "word": "wifi"}],
    "X": [{"emoji": "🎼", "word": "xilofon"}, {"emoji": "🩻", "word": "x-ray"}],
    "Y": [{"emoji": "⛵", "word": "yacht"}, {"emoji": "🧘", "word": "yoga"}],
    "Z": [{"emoji": "🎵", "word": "zene"}, {"emoji": "🦓", "word": "zebra"}, {"emoji": "🚩", "word": "zászló"}],
    "Zs": [{"emoji": "🦒", "word": "zsiráf"}, {"emoji": "🥖", "word": "zsemle"}, {"emoji": "🎒", "word": "zsák"}],
}


def get_active_alphabet(
    include_q: bool = False,
    include_w: bool = False,
    include_x: bool = False,
    include_y: bool = False,
) -> list[dict]:
    """
    HU: Visszaadja az aktív magyar ábécét a választható idegen betűk (Q, W, X, Y) szűrésével.
    EN: Returns the active Hungarian alphabet filtered by optional Q, W, X, Y flags.
    """
    flags = {
        "Q": include_q,
        "W": include_w,
        "X": include_x,
        "Y": include_y,
    }
    return [
        {**item, "words": LETTER_WORDS.get(item["upper"], [])}
        for item in HUNGARIAN_ABC
        if item["upper"] not in flags or flags[item["upper"]]
    ]


def normalize_transcript(text: str) -> str:
    """
    HU: Kisbetűssé alakítja és eltávolítja az írásjeleket a felismert szövegből.
    EN: Lowercases and strips punctuation from a recognized speech transcript.
    """
    cleaned = re.sub(r"[^\w\sáéíóöőúüű]", " ", text.lower(), flags=re.UNICODE)
    return " ".join(cleaned.split())


def match_spoken_letter(transcript: str, target_letter: dict) -> bool:
    """
    HU: Ellenőrzi, hogy a felismert beszéd megfelel-e a célbetűnek.
    EN: Checks whether the recognized speech transcript matches the target letter.
    """
    norm = normalize_transcript(transcript)
    if not norm:
        return False

    accepted = [a.lower() for a in target_letter.get("accepted", [])]
    if norm in accepted:
        return True

    tokens = norm.split()
    return any(tok in accepted for tok in tokens)


def render_visual_abc_html(
    speech_rate: float = 1.0,
    include_q: bool = False,
    include_w: bool = False,
    include_x: bool = False,
    include_y: bool = False,
) -> str:
    """
    HU: Létrehozza a Vizuális ABC interaktív HTML/CSS/JS felületét.
        - Felül választható menüsor (Betűtanulás és Szótanulás módok)
        - Több sorban lefordított kártyák, alatta ABC sorrendben a betűk
        - Kimondásra (mikrofon vagy tartalék gomb) lehulló vakolat animációval megfordul a kártya,
          majd jöhet a következő betű dicsérettel és motivációval.
    EN: Generates the interactive HTML/CSS/JS UI for Visual ABC.
    """
    active_letters = get_active_alphabet(
        include_q=include_q,
        include_w=include_w,
        include_x=include_x,
        include_y=include_y,
    )
    letters_json = json.dumps(active_letters, ensure_ascii=False)
    praises_json = json.dumps(PRAISE_MESSAGES, ensure_ascii=False)
    total_count = len(active_letters)
    dynamic_milestones = {
        10: "Már 10 betű megvan! Csak így tovább!",
        max(11, total_count // 2): "Félúton jársz, szuper ügyes vagy!",
        max(12, total_count - 5): "Már majdnem az egész ábécé kész! Hajrá!",
        total_count: f"Gratulálok! Mind a(z) {total_count} betűt kimondtad! Igazi ABC-bajnok vagy!",
    }
    milestones_json = json.dumps(dynamic_milestones, ensure_ascii=False)
    safe_rate = max(0.5, min(2.0, float(speech_rate)))

    return f"""
<!DOCTYPE html>
<html lang="hu">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<style>
  :root {{
    --bg-surface: #f8fafc;
    --card-border: #cbd5e1;
    --plaster-base: #e7dfd3;
    --plaster-speck: #d6cbbd;
    --active-ring: #f59e0b;
    --done-bg: linear-gradient(135deg, #ffffff 0%, #eff6ff 100%);
    --done-border: #3b82f6;
    --text-main: #0f172a;
    --text-muted: #475569;
    --primary: #2563eb;
    --success: #16a34a;
  }}

  * {{
    box-sizing: border-box;
  }}

  body {{
    margin: 0;
    padding: 8px 4px 24px 4px;
    font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
    background: transparent;
    color: var(--text-main);
  }}

  /* Top mode menu bar */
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

  .mode-btn {{
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 10px 18px;
    border-radius: 999px;
    border: 2px solid #cbd5e1;
    background: #f8fafc;
    color: var(--text-main);
    font-size: 0.98rem;
    font-weight: 700;
    cursor: pointer;
    transition: transform 0.15s ease, filter 0.15s ease, background 0.15s ease, border-color 0.15s ease;
  }}

  .mode-btn.active {{
    border-color: var(--primary);
    background: var(--primary);
    color: #ffffff;
    box-shadow: 0 4px 12px rgba(37, 99, 235, 0.25);
  }}

  .mode-btn:hover {{
    transform: translateY(-1px);
    filter: brightness(1.05);
  }}

  /* Control & motivation bar */
  .control-panel {{
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 12px;
    padding: 14px 18px;
    background: linear-gradient(135deg, #fffbeb 0%, #fef3c7 100%);
    border: 2px solid #fde68a;
    border-radius: 16px;
    margin-bottom: 14px;
  }}

  .target-callout {{
    display: flex;
    align-items: center;
    gap: 12px;
    flex-wrap: wrap;
  }}

  .target-badge {{
    display: inline-flex;
    align-items: center;
    justify-content: center;
    min-width: 56px;
    height: 56px;
    padding: 0 14px;
    border-radius: 14px;
    background: #ffffff;
    border: 3px solid var(--active-ring);
    font-size: 1.7rem;
    font-weight: 800;
    color: #b45309;
    box-shadow: 0 4px 10px rgba(245, 158, 11, 0.2);
  }}

  .target-text {{
    font-size: 1.05rem;
    font-weight: 700;
    color: #78350f;
  }}

  .target-sub {{
    font-size: 0.88rem;
    color: #92400e;
    margin-top: 2px;
  }}

  .actions-group {{
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    align-items: center;
  }}

  .action-btn {{
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 10px 15px;
    border-radius: 12px;
    border: none;
    font-size: 0.95rem;
    font-weight: 700;
    cursor: pointer;
    transition: transform 0.15s ease, box-shadow 0.15s ease, background 0.15s ease;
  }}

  .action-btn:active {{
    transform: scale(0.97);
  }}

  .btn-mic {{
    background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
    color: #ffffff;
    box-shadow: 0 4px 12px rgba(239, 68, 68, 0.28);
  }}

  .btn-mic.listening {{
    background: linear-gradient(135deg, #16a34a 0%, #15803d 100%);
    box-shadow: 0 0 0 4px rgba(22, 163, 74, 0.25);
    animation: pulse-mic 1.4s infinite;
  }}

  .btn-reveal {{
    background: linear-gradient(135deg, #3b82f6 0%, #1d4ed8 100%);
    color: #ffffff;
    box-shadow: 0 4px 10px rgba(59, 130, 246, 0.25);
  }}

  .btn-hint {{
    background: #ffffff;
    color: #1e293b;
    border: 1.5px solid #cbd5e1;
  }}

  .btn-reset {{
    background: #f1f5f9;
    color: #475569;
    border: 1.5px solid #cbd5e1;
  }}

  @keyframes pulse-mic {{
    0%, 100% {{ box-shadow: 0 0 0 3px rgba(22, 163, 74, 0.28); }}
    50% {{ box-shadow: 0 0 0 9px rgba(22, 163, 74, 0.08); }}
  }}

  /* Progress & Praise row */
  .status-row {{
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    margin-bottom: 16px;
    padding: 10px 14px;
    background: #ffffff;
    border-radius: 14px;
    border: 1px solid #e2e8f0;
  }}

  .progress-wrap {{
    display: flex;
    align-items: center;
    gap: 10px;
    flex: 1 1 240px;
  }}

  .progress-bar-bg {{
    flex: 1;
    height: 14px;
    background: #e2e8f0;
    border-radius: 999px;
    overflow: hidden;
  }}

  .progress-bar-fill {{
    height: 100%;
    width: 0%;
    background: linear-gradient(90deg, #f59e0b 0%, #22c55e 100%);
    border-radius: 999px;
    transition: width 0.4s ease;
  }}

  .star-count {{
    font-weight: 800;
    font-size: 1rem;
    color: #b45309;
    white-space: nowrap;
  }}

  .praise-banner {{
    font-weight: 800;
    font-size: 1.05rem;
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

  .heard-pill {{
    font-size: 0.85rem;
    color: #475569;
    background: #f1f5f9;
    padding: 5px 12px;
    border-radius: 999px;
    border: 1px solid #cbd5e1;
  }}

  /* Cards grid */
  .abc-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(104px, 1fr));
    gap: 16px 12px;
    padding: 8px 2px;
  }}

  .card-slot {{
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 6px;
    position: relative;
  }}

  .card-perspective {{
    width: 100%;
    aspect-ratio: 4 / 5;
    perspective: 900px;
    position: relative;
  }}

  .card-inner {{
    width: 100%;
    height: 100%;
    position: relative;
    transform-style: preserve-3d;
    transition: transform 0.7s cubic-bezier(0.22, 1, 0.36, 1);
  }}

  .card-slot.flipped .card-inner {{
    transform: rotateY(180deg);
  }}

  .card-face {{
    position: absolute;
    inset: 0;
    backface-visibility: hidden;
    -webkit-backface-visibility: hidden;
    border-radius: 14px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    user-select: none;
  }}

  /* Face-down plaster card */
  .card-front {{
    background:
      radial-gradient(circle at 22% 28%, rgba(255,255,255,0.45) 0%, transparent 40%),
      radial-gradient(circle at 78% 74%, rgba(180,160,135,0.28) 0%, transparent 45%),
      repeating-linear-gradient(45deg, var(--plaster-base) 0px, var(--plaster-base) 8px, #dfd5c7 8px, #dfd5c7 16px);
    border: 2.5px solid #c7b9a5;
    box-shadow: 0 5px 12px rgba(15, 23, 42, 0.10), inset 0 2px 4px rgba(255,255,255,0.6);
    color: #8c7a64;
    font-size: 1.7rem;
    font-weight: 800;
  }}

  .card-slot.active .card-front {{
    border: 3.5px solid var(--active-ring);
    box-shadow: 0 0 0 4px rgba(245, 158, 11, 0.25), 0 8px 18px rgba(245, 158, 11, 0.25);
    animation: active-bob 1.8s ease-in-out infinite;
    cursor: pointer;
  }}

  @keyframes active-bob {{
    0%, 100% {{ transform: translateY(0px); }}
    50% {{ transform: translateY(-4px); }}
  }}

  /* Face-up revealed card (uppercase + lowercase letter only) */
  .card-back {{
    transform: rotateY(180deg);
    background: var(--done-bg);
    border: 2.5px solid var(--done-border);
    box-shadow: 0 6px 14px rgba(37, 99, 235, 0.16);
    color: #1e3a8a;
    padding: 6px;
  }}

  .revealed-letters {{
    display: flex;
    align-items: baseline;
    justify-content: center;
    gap: 6px;
    font-size: 2.05rem;
    font-weight: 900;
    line-height: 1.1;
    letter-spacing: -0.02em;
  }}

  .revealed-lower {{
    font-size: 1.75rem;
    font-weight: 700;
    color: #2563eb;
  }}

  .revealed-star {{
    position: absolute;
    top: 6px;
    right: 8px;
    font-size: 0.9rem;
  }}

  .revealed-word-emoji {{
    font-size: 1.85rem;
    line-height: 1.1;
    margin-top: 2px;
  }}

  .revealed-word-label {{
    font-size: 0.85rem;
    font-weight: 800;
    color: #0f172a;
    background: #dbeafe;
    padding: 2px 8px;
    border-radius: 999px;
    margin-top: 4px;
    max-width: 100%;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
  }}

  /* Letter label underneath each card in ABC order */
  .letter-under {{
    font-size: 1.15rem;
    font-weight: 800;
    padding: 3px 12px;
    border-radius: 10px;
    background: #f1f5f9;
    color: #334155;
    border: 1.5px solid #cbd5e1;
    min-width: 44px;
    text-align: center;
    transition: all 0.2s ease;
  }}

  .card-slot.active .letter-under {{
    background: #fef3c7;
    color: #b45309;
    border-color: var(--active-ring);
    transform: scale(1.1);
    box-shadow: 0 2px 8px rgba(245, 158, 11, 0.25);
  }}

  .card-slot.flipped .letter-under {{
    background: #dcfce7;
    color: #15803d;
    border-color: #86efac;
  }}

  /* Plaster crumble particles ("lehullik a vakolat") */
  .plaster-layer {{
    position: absolute;
    inset: 0;
    pointer-events: none;
    overflow: visible;
    z-index: 10;
  }}

  .plaster-chunk {{
    position: absolute;
    background: #dfd5c7;
    border: 1px solid #bfa98e;
    border-radius: 3px;
    opacity: 0;
  }}

  .card-slot.crumbling .plaster-chunk {{
    animation: plaster-fall 0.85s cubic-bezier(0.3, 0.7, 0.4, 1) forwards;
  }}

  @keyframes plaster-fall {{
    0% {{
      opacity: 1;
      transform: translate(0, 0) rotate(0deg) scale(1);
    }}
    100% {{
      opacity: 0;
      transform: translate(var(--dx, 0px), var(--dy, 90px)) rotate(var(--rot, 120deg)) scale(0.4);
    }}
  }}

  /* Celebration confetti */
  .confetti-piece {{
    position: fixed;
    width: 10px;
    height: 10px;
    border-radius: 2px;
    pointer-events: none;
    z-index: 9999;
    animation: confetti-drop 1.4s ease-out forwards;
  }}

  @keyframes confetti-drop {{
    0% {{ opacity: 1; transform: translateY(0) rotate(0deg); }}
    100% {{ opacity: 0; transform: translateY(160px) rotate(360deg); }}
  }}

  @media (prefers-reduced-motion: reduce) {{
    .card-inner,
    .progress-bar-fill,
    .action-btn,
    .mode-btn {{
      transition: none !important;
      animation: none !important;
    }}
    .card-slot.active .card-front {{
      animation: none !important;
    }}
    .card-slot.crumbling .plaster-chunk,
    .confetti-piece {{
      display: none !important;
    }}
  }}
</style>
</head>
<body>
  <!-- Top menu bar with selectable buttons -->
  <div class="top-menu-bar" role="toolbar" aria-label="Vizuális ABC módok">
    <span class="menu-label">Mit szeretnél csinálni?</span>
    <button type="button" class="mode-btn active" aria-pressed="true" id="btn-mode-letters">
      🔤 Betűtanulás (Mondd ki a betűt!)
    </button>
    <button type="button" class="mode-btn" aria-pressed="false" id="btn-mode-words">
      🖼️ Szótanulás (Kezdőbetűs szavak)
    </button>
  </div>

  <!-- Active letter callout & microphone/fallback controls -->
  <div class="control-panel">
    <div class="target-callout">
      <div class="target-badge" id="target-badge">A</div>
      <div>
        <div class="target-text" id="target-prompt">Mondd ki hangosan: „A”</div>
        <div class="target-sub" id="target-sub">Ha kimondod, lehullik a vakolat és megfordul a kártya!</div>
      </div>
    </div>
    <div class="actions-group">
      <button type="button" class="action-btn btn-mic" id="btn-mic">
        🎙️ Mikrofon indítása
      </button>
      <button type="button" class="action-btn btn-reveal" id="btn-reveal" title="Ha a mikrofon nem hallja, kattints ide!">
        ✨ Kimondtam / Mutasd!
      </button>
      <button type="button" class="action-btn btn-hint" id="btn-hint" title="Hallgasd meg a betűt">
        🔊 Súgó
      </button>
      <button type="button" class="action-btn btn-hint" id="btn-mute" title="Dicséret hang ki/be">
        🔔 Hang: Be
      </button>
      <button type="button" class="action-btn btn-reset" id="btn-reset">
        🔄 Újrakezdés
      </button>
    </div>
  </div>

  <!-- Progress bar, star counter, speech transcript & praise banner -->
  <div class="status-row">
    <div class="progress-wrap">
      <span class="star-count" id="star-count">⭐ 0 / {total_count}</span>
      <div class="progress-bar-bg" aria-label="Haladás">
        <div class="progress-bar-fill" id="progress-fill"></div>
      </div>
    </div>
    <span class="heard-pill" id="heard-pill">🎤 Még nem hallgatok</span>
    <div class="praise-banner" id="praise-banner" aria-live="polite">
      🌟 Kezdjük az A betűvel!
    </div>
  </div>

  <!-- Multi-row face-down cards with ABC letters underneath -->
  <div class="abc-grid" id="abc-grid"></div>

<script>
  const ALL_LETTERS = {letters_json};
  let LETTERS = ALL_LETTERS;
  const PRAISES = {praises_json};
  const MILESTONES = {milestones_json};
  const SPEECH_RATE = {safe_rate};

  let currentMode = 'letters'; // 'letters' | 'words'
  let pickedWords = [];
  let currentIndex = 0;
  let flippedSet = new Set();
  let soundEnabled = true;
  let isListening = false;
  let recognition = null;
  let praiseIdx = 0;

  function syncLettersForMode() {{
    LETTERS = currentMode === 'words'
      ? ALL_LETTERS.filter(item => item.upper !== 'Dz')
      : ALL_LETTERS;
  }}

  const btnModeLetters = document.getElementById('btn-mode-letters');
  const btnModeWords = document.getElementById('btn-mode-words');

  const gridEl = document.getElementById('abc-grid');
  const targetBadgeEl = document.getElementById('target-badge');
  const targetPromptEl = document.getElementById('target-prompt');
  const targetSubEl = document.getElementById('target-sub');
  const starCountEl = document.getElementById('star-count');
  const progressFillEl = document.getElementById('progress-fill');
  const praiseBannerEl = document.getElementById('praise-banner');
  const heardPillEl = document.getElementById('heard-pill');
  const btnMic = document.getElementById('btn-mic');
  const btnReveal = document.getElementById('btn-reveal');
  const btnHint = document.getElementById('btn-hint');
  const btnMute = document.getElementById('btn-mute');
  const btnReset = document.getElementById('btn-reset');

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

  function normalizeTranscript(txt) {{
    return txt
      .toLowerCase()
      .replace(/[^\\w\\sáéíóöőúüű]/g, ' ')
      .replace(/\\s+/g, ' ')
      .trim();
  }}

  function pickRandomWords() {{
    pickedWords = LETTERS.map(item => {{
      const pool = item.words || [];
      if (!pool.length) return {{ emoji: '🔤', word: item.upper }};
      return pool[Math.floor(Math.random() * pool.length)];
    }});
  }}

  function matchesTarget(transcript, targetObj, idx) {{
    const norm = normalizeTranscript(transcript);
    if (!norm) return false;
    const accepted = targetObj.accepted.map(a => a.toLowerCase());
    if (currentMode === 'words' && pickedWords[idx]) {{
      accepted.push(pickedWords[idx].word.toLowerCase());
    }}
    if (accepted.includes(norm)) return true;
    return norm.split(' ').some(tok => accepted.includes(tok));
  }}

  function spawnConfetti(anchorEl) {{
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    const rect = anchorEl.getBoundingClientRect();
    const colors = ['#f59e0b', '#3b82f6', '#22c55e', '#ec4899', '#8b5cf6'];
    for (let i = 0; i < 12; i++) {{
      const piece = document.createElement('div');
      piece.className = 'confetti-piece';
      piece.style.left = (rect.left + rect.width / 2 + (Math.random() - 0.5) * 60) + 'px';
      piece.style.top = (rect.top + rect.height / 2 + (Math.random() - 0.5) * 30) + 'px';
      piece.style.background = colors[i % colors.length];
      document.body.appendChild(piece);
      setTimeout(() => piece.remove(), 1450);
    }}
  }}

  function buildGrid() {{
    gridEl.innerHTML = '';
    LETTERS.forEach((item, idx) => {{
      const slot = document.createElement('div');
      slot.className = 'card-slot';
      slot.id = 'slot-' + idx;

      const plasterChunks = Array.from({{ length: 8 }}, (_, k) => {{
        const left = 10 + (k % 4) * 22;
        const top = 12 + Math.floor(k / 4) * 40;
        const w = 14 + (k % 3) * 4;
        const h = 10 + (k % 2) * 5;
        const dx = ((k % 2 === 0 ? -1 : 1) * (12 + k * 4)) + 'px';
        const dy = (70 + k * 8) + 'px';
        const rot = ((k % 2 === 0 ? -1 : 1) * (60 + k * 25)) + 'deg';
        return `<span class="plaster-chunk" style="left:${{left}}%;top:${{top}}%;width:${{w}}px;height:${{h}}px;--dx:${{dx}};--dy:${{dy}};--rot:${{rot}};"></span>`;
      }}).join('');

      const wordInfo = pickedWords[idx] || {{ emoji: '🔤', word: item.upper }};
      const backContent = currentMode === 'words'
        ? `
            <span class="revealed-star">⭐</span>
            <div class="revealed-word-emoji">${{wordInfo.emoji}}</div>
            <div class="revealed-word-label">${{wordInfo.word}}</div>
            <div class="revealed-letters" style="font-size: 1.25rem; margin-top: 3px;">
              <span>${{item.upper}}</span>
              <span class="revealed-lower" style="font-size: 1.1rem;">${{item.lower}}</span>
            </div>
          `
        : `
            <span class="revealed-star">⭐</span>
            <div class="revealed-letters">
              <span>${{item.upper}}</span>
              <span class="revealed-lower">${{item.lower}}</span>
            </div>
          `;

      slot.innerHTML = `
        <div class="card-perspective">
          <div class="plaster-layer">${{plasterChunks}}</div>
          <div class="card-inner">
            <div class="card-face card-front" aria-label="Lefordított kártya: ${{item.upper}}">
              ?
            </div>
            <div class="card-face card-back">
              ${{backContent}}
            </div>
          </div>
        </div>
        <div class="letter-under">${{item.upper}}</div>
      `;

      slot.querySelector('.card-front').addEventListener('click', () => {{
        if (idx === currentIndex && !flippedSet.has(idx)) {{
          flipCurrentCard();
        }}
      }});

      gridEl.appendChild(slot);
    }});
    updateUIState();
  }}

  function updateUIState() {{
    LETTERS.forEach((_, idx) => {{
      const slot = document.getElementById('slot-' + idx);
      if (!slot) return;
      slot.classList.toggle('flipped', flippedSet.has(idx));
      slot.classList.toggle('active', idx === currentIndex && !flippedSet.has(idx));
    }});

    const doneCount = flippedSet.size;
    starCountEl.textContent = `⭐ ${{doneCount}} / ${{LETTERS.length}}`;
    progressFillEl.style.width = `${{(doneCount / LETTERS.length) * 100}}%`;

    if (currentIndex < LETTERS.length) {{
      const cur = LETTERS[currentIndex];
      targetBadgeEl.textContent = cur.upper;
      if (currentMode === 'words') {{
        targetPromptEl.textContent = `Mondd ki a betűt: „${{cur.upper}}”`;
        targetSubEl.textContent = 'Ha kimondod, lehullik a vakolat és előbújik egy kép és szó!';
      }} else {{
        targetPromptEl.textContent = `Mondd ki hangosan: „${{cur.upper}}”`;
        targetSubEl.textContent = 'Ha kimondod, lehullik a vakolat és megfordul a kártya!';
      }}
      btnReveal.disabled = false;
      btnHint.disabled = false;
    }} else {{
      targetBadgeEl.textContent = '🏆';
      targetPromptEl.textContent = 'Minden betűt kimondtál!';
      targetSubEl.textContent = 'Igazi ABC-bajnok vagy! Nyomd meg az Újrakezdést, ha újra játszanál.';
      btnReveal.disabled = true;
      btnHint.disabled = true;
    }}
  }}

  function flipCurrentCard() {{
    if (currentIndex >= LETTERS.length || flippedSet.has(currentIndex)) return;

    const idx = currentIndex;
    const slot = document.getElementById('slot-' + idx);
    flippedSet.add(idx);

    if (slot) {{
      slot.classList.add('crumbling');
      spawnConfetti(slot);
    }}

    const doneCount = flippedSet.size;
    let praise = PRAISES[praiseIdx % PRAISES.length];
    praiseIdx++;
    if (MILESTONES[String(doneCount)]) {{
      praise = MILESTONES[String(doneCount)];
    }}

    if (currentMode === 'words' && pickedWords[idx]) {{
      const spokenWord = pickedWords[idx].word;
      const capWord = spokenWord.charAt(0).toUpperCase() + spokenWord.slice(1);
      praiseBannerEl.textContent = `🎉 ${{capWord}}! ${{praise}}`;
      speakHu(`${{spokenWord}}. ${{praise}}`);
    }} else {{
      praiseBannerEl.textContent = `🎉 ${{praise}}`;
      speakHu(praise);
    }}

    currentIndex++;
    updateUIState();
  }}

  function getSpeechRecognitionCtor() {{
    try {{
      if (window.parent && (window.parent.SpeechRecognition || window.parent.webkitSpeechRecognition)) {{
        return window.parent.SpeechRecognition || window.parent.webkitSpeechRecognition;
      }}
    }} catch (e) {{}}
    return window.SpeechRecognition || window.webkitSpeechRecognition || null;
  }}

  function startMic() {{
    const SpeechRec = getSpeechRecognitionCtor();
    if (!SpeechRec) {{
      heardPillEl.textContent = '⚠️ A böngésző nem támogatja a mikrofont (Chrome/Edge ajánlott) – használd a „Kimondtam / Mutasd!” gombot!';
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
      heardPillEl.textContent = '🎤 Figyelek, mondd a betűt!';
    }};

    recognition.onresult = (event) => {{
      if (currentIndex >= LETTERS.length) return;
      const cur = LETTERS[currentIndex];
      for (let i = event.resultIndex; i < event.results.length; i++) {{
        const transcript = event.results[i][0].transcript;
        heardPillEl.textContent = `🎤 Ezt hallottam: „${{transcript.trim()}}”`;
        if (matchesTarget(transcript, cur, currentIndex)) {{
          flipCurrentCard();
          break;
        }}
      }}
    }};

    recognition.onerror = (event) => {{
      const err = event.error || 'unknown';
      if (err === 'not-allowed' || err === 'service-not-allowed') {{
        isListening = false;
        btnMic.classList.remove('listening');
        btnMic.textContent = '🎙️ Mikrofon indítása';
        heardPillEl.textContent = '⚠️ Mikrofon engedély megtagadva – engedélyezd a böngészőben, vagy használd a „Kimondtam / Mutasd!” gombot!';
      }} else if (err === 'audio-capture') {{
        isListening = false;
        btnMic.classList.remove('listening');
        btnMic.textContent = '🎙️ Mikrofon indítása';
        heardPillEl.textContent = '⚠️ Nem található mikrofon eszköz – használd a „Kimondtam / Mutasd!” gombot!';
      }} else if (err === 'network') {{
        heardPillEl.textContent = '⚠️ Hálózati hiba a hangfelismerésnél (Chrome/Edge online beszédfelismerés szükséges).';
      }} else if (err === 'no-speech') {{
        heardPillEl.textContent = '🎤 Nem hallottam beszédet, próbáld hangosabban!';
      }} else if (err !== 'aborted') {{
        heardPillEl.textContent = `⚠️ Hangfelismerési hiba (${{err}}) – használd a „Kimondtam / Mutasd!” gombot!`;
      }}
    }};

    recognition.onend = () => {{
      if (isListening && currentIndex < LETTERS.length) {{
        try {{ recognition.start(); }} catch (e) {{}}
      }} else {{
        isListening = false;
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

  function switchMode(newMode) {{
    currentMode = newMode;
    syncLettersForMode();
    btnModeLetters.classList.toggle('active', newMode === 'letters');
    btnModeLetters.setAttribute('aria-pressed', String(newMode === 'letters'));
    btnModeWords.classList.toggle('active', newMode === 'words');
    btnModeWords.setAttribute('aria-pressed', String(newMode === 'words'));
    currentIndex = 0;
    flippedSet = new Set();
    pickRandomWords();
    praiseBannerEl.textContent = newMode === 'words'
      ? '🖼️ Szótanulás: kezdjük az A betűvel!'
      : '🌟 Kezdjük az A betűvel!';
    buildGrid();
  }}

  btnModeLetters.addEventListener('click', () => switchMode('letters'));
  btnModeWords.addEventListener('click', () => switchMode('words'));

  btnMic.addEventListener('click', startMic);
  btnReveal.addEventListener('click', flipCurrentCard);
  btnHint.addEventListener('click', () => {{
    if (currentIndex < LETTERS.length) {{
      speakHu(LETTERS[currentIndex].upper);
    }}
  }});
  btnMute.addEventListener('click', () => {{
    soundEnabled = !soundEnabled;
    btnMute.textContent = soundEnabled ? '🔔 Hang: Be' : '🔕 Hang: Ki';
    if (!soundEnabled) {{
      const synth = getSpeechSynthesis();
      if (synth) synth.cancel();
    }}
  }});
  btnReset.addEventListener('click', () => {{
    currentIndex = 0;
    flippedSet = new Set();
    pickRandomWords();
    praiseBannerEl.textContent = '🌟 Kezdjük elölről az A betűvel!';
    heardPillEl.textContent = isListening ? '🎤 Figyelek, mondd a betűt!' : '🎤 Még nem hallgatok';
    buildGrid();
  }});

  pickRandomWords();
  buildGrid();
</script>
</body>
</html>
"""
