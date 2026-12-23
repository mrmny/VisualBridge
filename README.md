# VisualBridge – Vizuális Akadálymentesítő Asszisztens / Visual Accessibility Assistant

![Python 3.10+](assets/badges/Python-3.10+.svg)
![Streamlit](assets/badges/Streamlit-App.svg)
![Gemini](assets/badges/Gemini-3.5-flash-lite.svg)
[![License: AGPLv3+](assets/badges/License-AGPLv3+.svg)](LICENSE.md)
[![Licenc: AGPLv3+](assets/badges/Licenc-AGPLv3+.svg)](LICENC.md)

---

## Language / Nyelv

- [English](#english-documentation)
- [Magyar](#magyar-dokumentáció)

---

## English Documentation

**VisualBridge** is a visual accessibility application designed to support the education of children with Autism Spectrum Disorder (ASD), speech impairments, and special educational needs (SEN / SNI). By translating complex text into Easy-to-Read Communication (simplified sentences) and mapping them to standardized visual pictograms, VisualBridge builds a bridge of understanding for non-verbal and visual learners.

### Core Features

1. **Text Simplification Agent (Gemini-powered)**: Uses the Google Agent Development Kit (ADK) with the `gemini-3.5-flash-lite` model to convert complex paragraphs into simple, chronological sentences (conforming to Easy-to-Read standards). *(Note: the project was originally completed on 2026/06/23 using `gemini-3.5-flash`, which has since become unavailable.)*
2. **MCP Server Integration**: Includes a local Model Context Protocol (MCP) server exposing tools for pictogram mapping and quiz generation.
3. **Security & Safety Guardrails**: Robust safety filters (hate speech, harassment, etc.) configured directly on the Gemini model via the ADK.
4. **ARASAAC API Integration & Caching**: Direct API integration with the ARASAAC symbol repository, backed by a local JSON cache (`arasaac_cache.json`) to minimize external calls.
5. **Interactive Comprehension Quizzes**: Generates 3-option visual quizzes (1 correct answer, 2 distractors) to test child understanding, featuring celebratory screen animations.
6. **Native Text-to-Speech (TTS)**: Web Speech API integration for English and Hungarian voices.
7. **Bilingual Localization (i18n)**: Fully localized interface in English and Hungarian managed dynamically via `.po` files.
8. **Agent CLI**: A command-line interface (`cli.py`) allowing quick terminal-based testing and usage of the ADK agent.
9. **Visual ABC (Hungarian only)**: Playful Hungarian alphabet module with `Betűtanulás` (letter learning) and `Szótanulás` (initial-letter words) modes, optional `Q, W, X, Y` toggles, speech recognition, plaster-crumble card flips, and spoken praise.
10. **Visual WRITING (Hungarian only)**: Picture-recognition and spelling module where the child speaks what is in the picture, then spells the word letter-by-letter into `______` slots using Hungarian ABC cards with instant feedback and delete support.
11. **Visual MATH (Hungarian only)**: 4 basic operations (addition, non-negative subtraction, exact division, visual dot helper) configurable from 0–20 up to 100, plus an interactive 10×10 / 20×20 multiplication table trainer.

---

### Architecture & System Design

```mermaid
graph TD
    User[Teacher / Parent] -->|Input Text & Quiz Setup| App[Streamlit Interface - app.py]
    CLI[Agent CLI - cli.py] -->|CLI Inputs| Agent[VisualBridge Agent - agents.py]
    App -->|Dynamic Locale Selection| Trans[Translation Manager - i18n.py]
    App -->|Raw text| Agent

    subgraph Google Agent Development Kit ADK
        Agent -->|1. simplify_text| GeminiSimp[Gemini 3.5 Flash-Lite + Safety]
        GeminiSimp -->|Simplified Sentences| Agent
        Agent -->|2. extract_keywords| GeminiMap[Gemini 3.5 Flash-Lite + Safety]
        GeminiMap -->|Keywords JSON| Agent
    end

    subgraph Model Context Protocol MCP
        Agent -->|3. fetch_pictogram MCP Tool| MCPServer[MCP Server - mcp_server.py]
        MCPServer -->|Lookup| Skills[Agent Skills - skills.py]
    end

    Skills -->|Lookup| Cache{arasaac_cache.json}
    Cache -->|Cache Miss| API[ARASAAC REST API]
    API -->|Save| Cache
    Skills -->|Pictogram URLs| MCPServer
    MCPServer -->|Tool Response| Agent
    Agent -->|Structured Visual Payload| App
    Agent -->|CLI Output| CLI
    App -->|Sentence + TTS + Pictograms| Child[Child Board]
    App -->|Quiz Setup| Skills
    Skills -->|Visual Quiz Options| Child
```

- **`app.py`**: The main entrypoint. Handles layout partition and custom styling injection.
- **`agents.py`**: ADK coordinator agent utilizing `gemini-3.5-flash-lite` with safety configuration.
- **`mcp_server.py`**: High-performance MCP server built with `FastMCP` exposing core capabilities as tools.
- **`cli.py`**: Command-line interface for the ADK agent.
- **`skills.py`**: Integrates external capabilities such as the ARASAAC API, cache management, and quiz logic.
- **`i18n.py`**: Pure Python translation catalog parser and lookup manager.
- **`visual_abc.py`**: Interactive Hungarian Visual ABC letter and word learning module.
- **`visual_iras.py`**: Interactive Hungarian Visual WRITING picture-speech and spelling module.
- **`visual_matek.py`**: Interactive Visual MATH basic operations and multiplication table module.
- **`langs/`**: Holds translation catalogs (`en.po`, `hu.po`).

---

### Installation & Setup

#### Prerequisites

- Python 3.10 or higher
- Streamlit

#### Step 1: Clone the repository and navigate to the project directory

```bash
git clone https://github.com/mrmny/VisualBridge.git
cd VisualBridge
```

#### Step 2: Set up a virtual environment

```bash
python3 -m venv venv
source venv/bin/activate
```

#### Step 3: Install dependencies

```bash
pip install -e .
# or using uv:
uv sync
```

#### Step 4: Configuration

Create a `.env` file in the root directory by copying the example environment configuration:

```bash
cp .env.example .env
```

Open `.env` and fill in your Gemini API key:

```env
GEMINI_API_KEY=your_actual_gemini_api_key
```

> [!IMPORTANT]
> **API Key Requirements and Compatibility:**
>
> - **VisualBridge (Main feature), Visual ABC, Visual WRITING & Visual MATH:** Can run without an API key (**Mock/Simulation mode** for VisualBridge; Visual ABC, Visual WRITING, and Visual MATH run completely locally in the browser).
> - **Text Simplifier:** This dedicated feature **strictly requires a valid Google Gemini API key**.
> - **Only Google Gemini API keys are supported:** Because this application is built using the official Google ADK (Agent Development Kit) and leverages the `gemini-3.5-flash-lite` model *(originally built on 2026/06/23 with `gemini-3.5-flash`, which is no longer available)*, API keys from other providers (e.g. OpenAI, Claude, DeepSeek, Mistral) will fail to authenticate.
>
> **How to get a free Gemini API key?**
> You can obtain an API key for free (with generous free-tier limits) at [Google AI Studio](https://aistudio.google.com/).
>
> **Models, Pricing & Disclaimer:** Always verify live model availability at [Google AI Studio Models](https://aistudio.google.com/docs/models) and current rates at [Google AI Studio Pricing](https://aistudio.google.com/docs/pricing) before using an API key (see [HOW-TO-API_en.md](HOW-TO-API_en.md)). The author assumes no responsibility for model deprecations, quota limits, or billing charges.
>
> **Note:** If `GEMINI_API_KEY` is not provided or matches the placeholder, the application automatically boots into **Mock (Simulation) Mode** using preconfigured templates.

---

### Running the Application

To start the Streamlit web application:

```bash
streamlit run app.py
```

Open `http://localhost:8501` in your browser.

---

#### Running Tests

We maintain a comprehensive unit test suite in `tests/` covering mock simplification logic, API fallbacks, translation parsing, quiz generation, Visual ABC, Visual WRITING, and Visual MATH. Run the tests inside your activated virtual environment:

```bash
python3 -m unittest discover -s tests -v
```

#### Running the Agent CLI

Interact with the VisualBridge ADK Agent directly from your terminal:

```bash
python3 cli.py --text "The car goes fast. The bus stops." --lang en
```

#### Running the MCP Server

Start the Model Context Protocol (MCP) server using the stdio transport:

```bash
python3 mcp_server.py
```

---

### License & Third-Party Notices

Concise summary: [LICENSE.md](LICENSE.md) | Full official legal text: [LICENSE](LICENSE)

- ![License: AGPLv3+](assets/badges/License-AGPLv3+.svg) **VisualBridge Source Code**: Licensed under the **GNU Affero General Public License v3.0 or later (`AGPL-3.0-or-later`)**. Anyone who modifies or operates a modified version over a network must make the complete corresponding source code available under the same license.
- **Third-Party Libraries (AGPLv3+-compatible)**:
  - ![License: Apache 2.0](assets/badges/License-Apache_2.0.svg) **Streamlit, Google ADK, Google GenAI, FastMCP, Requests** *(one-way compatible with `AGPLv3+`)*
  - ![License: MIT](assets/badges/License-MIT.svg) **Bootstrap (`assets/bootstrap/`), MCP Python SDK, Deprecated**
  - ![License: BSD-3-Clause](assets/badges/License-BSD-3-Clause.svg) **Starlette, python-dotenv**
  - ![License: BSD-2-Clause](assets/badges/License-BSD-2-Clause.svg) **Sphinx**
- ![License: CC BY-NC-SA 4.0](assets/badges/License-CC_BY-NC-SA_4.0.svg) **ARASAAC Pictograms (external API media, separate from source code)**:
  - The pictographic symbols fetched dynamically at runtime are the property of the **Government of Aragon** and have been created by **Sergio Palao** for [**ARASAAC**](https://arasaac.org), which distributes them under the **Creative Commons License BY-NC-SA 4.0**. Because these symbols are loaded as external media assets via REST API and are not bundled as source code, their content license does not conflict with the software's `AGPL-3.0-or-later` license.

---

## Magyar dokumentáció

A **VisualBridge** egy vizuális akadálymentesítő alkalmazás, amely támogatja az autizmus spektrumzavarral (ASD), beszédfogyatékossággal és sajátos nevelési igényű (SNI) gyermekek oktatását. Az összetett oktatási szövegeket **könnyen érthető kommunikációvá** (tőmondatokká) alakítja, majd ezeket szabványosított vizuális piktogramokhoz társítja, így hidat képezve a non-verbális és vizuális tanulók számára.

## Fő Funkciók

1. **Szöveg-egyszerűsítő ágens (ADK-alapú)**: A Google Agent Development Kit (ADK) keretrendszert és a `gemini-3.5-flash-lite` modellt használja az összetett mondatok egyszerű, időrendi tőmondatokká (könnyen érthető kommunikáció) alakítására. *(Megjegyzés: a projekt 2026/06/23-án eredetileg a `gemini-3.5-flash` modellel készült el, amely mára már nem elérhető.)*
2. **MCP Szerver integráció**: Helyi Model Context Protocol (MCP) szervert tartalmaz a képességek (piktogram leképezés, kvíz generálás) szabványos kiszolgálására.
3. **Beépített biztonsági szűrők (Security)**: A tartalom szűrése és a biztonsági beállítások közvetlenül az ADK ágens szintjén vannak konfigurálva.
4. **Ágens CLI**: Parancssori felület (`cli.py`) az ágens gyors és önálló terminál alapú tesztelésére és futtatására.
5. **ARASAAC API és Cache**: Közvetlen kapcsolat az ARASAAC szimbólumtárral, kiegészítve helyi JSON gyorsítótárral a hálózati terhelés csökkentésére.
6. **Interaktív szövegértési kvízek**: Vizuális kvízkérdéseket generál a megértés ellenőrzésére.
7. **Beépített hangfelolvasó (TTS)**: A böngésző natív hangszintetizátorát használja mindkét nyelven.
8. **Kétnyelvű lokalizáció (i18n)**: Teljesen kétnyelvű felület (magyar és angol), `.po` fájlok segítségével.
9. **Vizuális ABC (jelenleg csak magyarul)**: Játékos magyar ábécé-tanuló modul (`Betűtanulás` és `Szótanulás` módokkal, választható `Q, W, X, Y` betűkkel, mikrofon-felismeréssel, lehulló vakolatos kártyafordítással és hangos dicsérettel).
10. **Vizuális ÍRÁS (jelenleg csak magyarul)**: Képfelismerő és betűző modul – a gyerek kimondja, mi látható a képen, majd a megjelenő `______` mezőkbe sorrendben beírja a magyar ABC kártyákkal a szót azonnali visszajelzéssel és törlési lehetőséggel.
11. **Vizuális MATEK (jelenleg csak magyarul)**: 4 alapművelet (összeadás, kivonás 0-ig, egész osztás, vizuális pötty-súgó) beállítható 0–20/100 számkörrel, valamint interaktív 10×10 / 20×20-as szorzótábla-gyakorlóval.

---

## Architektúra és felépítés

```mermaid
graph TD
    User[Pedagógus / Szülő] -->|Szöveg bevitele & Kvíz beállítás| App[Streamlit felület - app.py]
    CLI[Ágens CLI - cli.py] -->|CLI bemenet| Agent[VisualBridge Ágens - agents.py]
    App -->|Dinamikus nyelvválasztás| Trans[Fordításkezelő - i18n.py]
    App -->|Nyers szöveg| Agent

    subgraph Google Agent Development Kit ADK
        Agent -->|1. simplify_text| GeminiSimp[Gemini 3.5 Flash-Lite + Biztonság]
        GeminiSimp -->|Egyszerűsített mondatok| Agent
        Agent -->|2. extract_keywords| GeminiMap[Gemini 3.5 Flash-Lite + Biztonság]
        GeminiMap -->|Kulcsszavak JSON| Agent
    end

    subgraph Model Context Protocol MCP
        Agent -->|3. fetch_pictogram MCP Eszköz| MCPServer[MCP Szerver - mcp_server.py]
        MCPServer -->|Lekérés| Skills[Ágens képességek - skills.py]
    end

    Skills -->|Keresés| Cache{arasaac_cache.json}
    Cache -->|Gyorsítótár hiba| API[ARASAAC REST API]
    API -->|Mentés| Cache
    Skills -->|Piktogram URL-ek| MCPServer
    MCPServer -->|Eszköz válasz| Agent
    Agent -->|Strukturált vizuális eredmény| App
    Agent -->|CLI kimenet| CLI
    App -->|Mondat + TTS + Piktogramok| Child[Gyermek felület]
    App -->|Kvíz beállítások| Skills
    Skills -->|Kvíz válaszlehetőségek| Child
```

A projekt fájlstruktúrája és szerepkörei:

- **`app.py`**: A fő Streamlit modul. Kezeli a felület felosztását (bal/jobb oldal) és a CSS dizájn beillesztését.
- **`agents.py`**: ADK-alapú koordinátor ágens, amely kezeli a Gemini API-val (`gemini-3.5-flash-lite`) való kommunikációt biztonsági beállításokkal.
- **`mcp_server.py`**: A FastMCP alapú helyi MCP szerver, amely eszközként teszi elérhetővé a piktogram leképezést.
- **`cli.py`**: Parancssori felület az ágens közvetlen indításához.
- **`skills.py`**: Programozott képességek (ARASAAC API hívás, kvíz generálás, gyorsítótár kezelés).
- **`i18n.py`**: Tisztán Pythonban megírt fordításkezelő, amely beolvassa a nyelvi `.po` fájlokat.
- **`visual_abc.py`**: A Vizuális ABC interaktív betű- és szótanuló modulja.
- **`visual_iras.py`**: A Vizuális ÍRÁS interaktív képfelismerő és szókirakó modulja.
- **`visual_matek.py`**: A Vizuális MATEK alapművelet- és szorzótábla-gyakorló modulja.
- **`langs/`**: A nyelvi fájlokat tartalmazó mappa (`en.po`, `hu.po`).

---

### Telepítés és beállítás

#### Előfeltételek

- Python 3.10 vagy újabb
- Telepített pip

#### 1. lépés: Klónozza a tárolót és lépjen be a projekt mappájába

```bash
git clone https://github.com/mrmny/VisualBridge.git
cd VisualBridge
```

#### 2. lépés: Hozzon létre egy virtuális környezetet

```bash
python3 -m venv venv
source venv/bin/activate
```

#### 3. lépés: Telepítse a függőségeket

```bash
pip install -e .
# vagy uv használatával:
uv sync
```

#### 4. lépés: Környezeti változók beállítása

Hozzon létre egy `.env` fájlt a gyökérkönyvtárban az `.env.example` lemásolásával:

```bash
cp .env.example .env
```

Nyissa meg a `.env` fájlt, és adja meg a Gemini API kulcsát:

```env
GEMINI_API_KEY=a_te_valodi_gemini_api_kulcsod
```

> [!IMPORTANT]
> **API kulcs követelmények és kompatibilitás:**
>
> - **VisualBridge (Fő funkció), Vizuális ABC, Vizuális ÍRÁS és Vizuális MATEK:** Működnek API kulcs nélkül is (a fő funkció **szimulációs/mock módban**, a Vizuális ABC, Vizuális ÍRÁS és Vizuális MATEK pedig teljesen helyben fut).
> - **Szövegegyszerűsítő (Text Simplifier):** Ennek a dedikált funkciónak a használatához **mindenképpen valós Google Gemini API kulcs szükséges**.
> - **Kizárólag Google Gemini API kulcs használható:** Más szolgáltatók kulcsai (pl. OpenAI, Mistral, DeepSeek, Claude) hitelesítési hibát okoznak, mivel az ágens a Google ADK keretrendszerére és a `gemini-3.5-flash-lite` modellre épül *(2026/06/23-án eredetileg `gemini-3.5-flash`-sel indult, de az már nem elérhető)*.
>
> **Hogyan szerezhet ingyenes Gemini API kulcsot?**
> Látogasson el a [Google AI Studio](https://aistudio.google.com/) oldalára, ahol ingyenesen vagy rendkívül kedvező feltételekkel generálhat saját API kulcsot.
>
> **Modellek, árak és felelősségkizárás:** API kulcs használata előtt mindig ellenőrizze a [Google AI Studio modellek](https://aistudio.google.com/docs/models) és [Google AI Studio árak](https://aistudio.google.com/docs/pricing) oldalán, hogy a kiválasztott modell elérhető-e még és mennyi az ára (részletek: [HOW-TO-API_hu.md](HOW-TO-API_hu.md)). Ilyenért a készítő nem tud felelősséget vállalni.

---

### Alkalmazás futtatása

A Streamlit alkalmazás elindítása:

```bash
streamlit run app.py
```

Nyissa meg a böngészőjében a `http://localhost:8501` címet.

---

#### Tesztek futtatása

Az automatizált unit tesztek futtatása a `tests/` mappában az aktivált virtuális környezeten belül:

```bash
python3 -m unittest discover -s tests -v
```

#### Ágens CLI futtatása

Futtassa az ágenst közvetlenül a terminálból:

```bash
python3 cli.py --text "Az autó megy. A busz megáll." --lang hu
```

#### MCP Szerver indítása

Indítsa el a Model Context Protocol (MCP) szervert:

```bash
python3 mcp_server.py
```

---

### Licenc és harmadik féltől származó összetevők

Rövid összefoglaló: [LICENC.md](LICENC.md) | Teljes hivatalos jogi szöveg: [LICENSE](LICENSE)

- ![Licenc: AGPLv3+](assets/badges/Licenc-AGPLv3+.svg) **VisualBridge forráskód**: A projekt saját forráskódja a **GNU Affero General Public License v3.0 vagy újabb (`AGPL-3.0-or-later`)** alatt érhető el. Bárki, aki módosítja vagy hálózati szolgáltatásként üzemelteti a módosított változatot, köteles a forráskódot ugyanezen szabad licenc alatt elérhetővé tenni.
- **Harmadik féltől származó szoftverkönyvtárak (AGPLv3+-kompatibilisek)**:
  - ![Licenc: Apache 2.0](assets/badges/Licenc-Apache_2.0.svg) **Streamlit, Google ADK, Google GenAI, FastMCP, Requests** *(egyirányban kompatibilis az `AGPLv3+` licenccel)*
  - ![Licenc: MIT](assets/badges/Licenc-MIT.svg) **Bootstrap (`assets/bootstrap/`), MCP Python SDK, Deprecated**
  - ![Licenc: BSD-3-Clause](assets/badges/Licenc-BSD-3-Clause.svg) **Starlette, python-dotenv**
  - ![Licenc: BSD-2-Clause](assets/badges/Licenc-BSD-2-Clause.svg) **Sphinx**
- ![Licenc: CC BY-NC-SA 4.0](assets/badges/Licenc-CC_BY-NC-SA_4.0.svg) **ARASAAC piktogramok (külső API-tartalom, nem része a forráskódnak)**:
  - A futásidőben az ARASAAC API-n keresztül betöltött piktogramos szimbólumok az **Aragóniai Kormány** tulajdonát képezik, **Sergio Palao** készítette őket az [**ARASAAC**](https://arasaac.org) számára, amely a **Creative Commons BY-NC-SA 4.0** (*Nevezd meg! – Ne add el! – Így add tovább!*) licenc alatt terjeszti azokat. Mivel a képek különálló külső médiatartalmak (nem beépített részei a forráskódnak), a licencük nem ütközik a szoftver `AGPL-3.0-or-later` licencével.
