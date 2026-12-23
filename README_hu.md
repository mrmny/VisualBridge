# VisualBridge – Vizuális akadálymentesítő asszisztens

![Python 3.10+](assets/badges/Python-3.10+.svg)
![Streamlit](assets/badges/Streamlit-App.svg)
![Gemini](assets/badges/Gemini-3.5-flash-lite.svg)
[![Licenc: AGPLv3+](assets/badges/Licenc-AGPLv3+.svg)](LICENC.md)

A **VisualBridge** egy vizuális akadálymentesítő alkalmazás, amely támogatja az autizmus spektrumzavarral (ASD), beszédfogyatékossággal és sajátos nevelési igényű (SNI) gyermekek oktatását. Az összetett oktatási szövegeket **könnyen érthető kommunikációvá** (tőmondatokká) alakítja, majd ezeket szabványosított vizuális piktogramokhoz társítja, így hidat képezve a non-verbális és vizuális tanulók számára.

## Fő funkciók

1. **Szöveg-egyszerűsítő ágens (ADK-alapú)**: A Google Agent Development Kit (ADK) keretrendszert és a `gemini-3.5-flash-lite` modellt használja az összetett mondatok egyszerű, időrendi tőmondatokká (könnyen érthető kommunikáció) alakítására. *(Megjegyzés: a projekt 2026/06/23-án eredetileg a `gemini-3.5-flash` modellel készült el, amely mára már nem elérhető.)*
2. **MCP szerver integráció**: Helyi Model Context Protocol (MCP) szervert tartalmaz a képességek (piktogram leképezés, kvíz generálás) szabványos kiszolgálására.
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

## Telepítés és beállítás

### Előfeltételek

- Python 3.10 vagy újabb
- Telepített pip

### 1. lépés: Klónozza a tárolót és lépjen be a projekt mappájába

```bash
git clone https://github.com/mrmny/VisualBridge.git
cd VisualBridge
```

### 2. lépés: Hozzon létre egy virtuális környezetet

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. lépés: Telepítse a függőségeket

```bash
pip install -e .
# vagy uv használatával:
uv sync
```

### 4. lépés: Környezeti változók beállítása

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

## Alkalmazás futtatása

A Streamlit alkalmazás elindítása:

```bash
streamlit run app.py
```

Nyissa meg a böngészőjében a `http://localhost:8501` címet.

---

### Tesztek futtatása

Az automatizált unit tesztek futtatása a `tests/` mappában az aktivált virtuális környezeten belül:

```bash
python3 -m unittest discover -s tests -v
```

### Ágens CLI futtatása

Futtassa az ágenst közvetlenül a terminálból:

```bash
python3 cli.py --text "Az autó megy. A busz megáll." --lang hu
```

### MCP szerver indítása

Indítsa el a Model Context Protocol (MCP) szervert:

```bash
python3 mcp_server.py
```

---

## Licenc és harmadik féltől származó összetevők

Rövid összefoglaló: [LICENC.md](LICENC.md) | Teljes hivatalos jogi szöveg: [LICENSE](LICENSE)

- ![Licenc: AGPLv3+](assets/badges/Licenc-AGPLv3+.svg) **VisualBridge forráskód**: A projekt saját forráskódja a **GNU Affero General Public License v3.0 vagy újabb (`AGPL-3.0-or-later`)** alatt érhető el. Bárki, aki módosítja vagy hálózati szolgáltatásként üzemelteti a módosított változatot, köteles a forráskódot ugyanezen szabad licenc alatt elérhetővé tenni.
- **Harmadik féltől származó szoftverkönyvtárak (AGPLv3+-kompatibilisek)**:
  - ![Licenc: Apache 2.0](assets/badges/Licenc-Apache_2.0.svg) **Streamlit, Google ADK, Google GenAI, FastMCP, Requests** *(egyirányban kompatibilis az `AGPLv3+` licenccel)*
  - ![Licenc: MIT](assets/badges/Licenc-MIT.svg) **Bootstrap (`assets/bootstrap/`), MCP Python SDK, Deprecated**
  - ![Licenc: BSD-3-Clause](assets/badges/Licenc-BSD-3-Clause.svg) **Starlette, python-dotenv**
  - ![Licenc: BSD-2-Clause](assets/badges/Licenc-BSD-2-Clause.svg) **Sphinx**
- ![Licenc: CC BY-NC-SA 4.0](assets/badges/Licenc-CC_BY-NC-SA_4.0.svg) **ARASAAC piktogramok (külső API-tartalom, nem része a forráskódnak)**:
  - A futásidőben az ARASAAC API-n keresztül betöltött piktogramos szimbólumok az **Aragóniai Kormány** tulajdonát képezik, **Sergio Palao** készítette őket az [**ARASAAC**](https://arasaac.org) számára, amely a **Creative Commons BY-NC-SA 4.0** (*Nevezd meg! – Ne add el! – Így add tovább!*) licenc alatt terjeszti azokat. Mivel a képek különálló külső médiatartalmak (nem beépített részei a forráskódnak), a licencük nem ütközik a szoftver `AGPL-3.0-or-later` licencével.
