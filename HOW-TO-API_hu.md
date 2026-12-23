# API használat és kulcskezelés

Ez a dokumentum bemutatja, hogyan működik a VisualBridge Gemini API kulccsal és anélkül, valamint részletezi a biztonsági és implementációs irányelveket a saját kulcsok használatához.

---

## 1. API kulcs nélküli működés (Szimulációs / Mock mód)

Ha az alkalmazás érvényes `GEMINI_API_KEY` nélkül indul el (vagy a sablon érték szerepel a `.env` fájlban), automatikusan **Szimulációs (Mock) módba** lép.

A felhasználók ekkor **nem csak** a 3 előre beállított profilt (Semleges, Fiú, Lány) érik el, hanem beírhatnak tetszőleges egyedi szöveget is:

- **Nincs AI szöveg-egyszerűsítés**: A Gemini-alapú egyszerűsítő ágens nem fut le. A rendszer egy egyszerű reguláris kifejezéssel bontja mondatokra a szöveget az írásjelek (`.`, `!`, `?`) mentén.
- **Heurisztikus kulcsszó-kiemelés**: Intelligens szemantikai elemzés helyett egy beépített stopword-szűrő eltávolítja a gyakori magyar és angol szerkezeti szavakat. A 2 karakternél hosszabb, megmaradt szavakat a rendszer kulcsszónak tekinti.
- **Kulcs nélküli piktogram-keresés**: Az ARASAAC API egy szabadon hozzáférhető, nyilvános REST API, amelyhez **nincs szükség API kulcsra**. Így a heurisztikusan kinyert kulcsszavakhoz a rendszer továbbra is képes piktogramokat letölteni.
- **Előre definiált profilok**: A három alapértelmezett profil (Semleges, Fiú, Lány) determinisztikus, előre lefordított sablonokból dolgozik, hogy szemléltesse az AI modell által elérhető optimális minőséget.

---

## 2. Felhasználó által megadott API kulcs integrációja

Ha szeretné, hogy a látogatók regisztráció nélkül, a saját API kulcsukkal használhassák a teljes értékű Gemini modellt, egy felhasználói felületbe ágyazott beviteli mező a legalkalmasabb.

### Miért NEM javasolt az URL-alapú kulcsátadás?

Az API kulcs URL-paraméterként (pl. `https://visualbridge.app/?key=AIzaSy...`) történő továbbítása biztonsági kockázatot jelent:

1. **Böngészési előzmények**: A kulcs látható marad a böngésző előzményeiben (history).
2. **Szerver- és proxynaplók**: A teljes URL-t naplózzák a webszerverek (pl. Nginx, Apache), proxyk és CDN-ek hozzáférési naplói (access logs).

> *Megjegyzés: A Referer szivárgás nem jelent problémát, mivel nincsenek külső hivatkozási oldalak.*

### Javasolt biztonsági minta: Memóriabeli Session State időzítővel

A legbiztonságosabb megoldás egy **memóriabeli oldalsáv-űrlap**, kombinálva egy automatikus lejárati időzítővel.

```mermaid
flowchart TD
    Input[Kulcs megadása] --> Session[st.session_state.user_key]
    Session --> RAM[Csak memóriában RAM]
    RAM --> Lejarat{Eltelt 30 perc?}
    Lejarat -->|29. percnél| Modal[Bootstrap Modal ablak]
    Modal -->|Hosszabbítás: 5/10/15/30 perc| Session
    Modal -->|Elutasítás| Aktiv[Használható a 30. perc végéig]
    Aktiv --> Lejarat
    Lejarat -->|Igen / 30 perc letelt| Torles[Automatikus törlés]
```

- **Tárolás**: Mentse a kulcsot a Streamlit `st.session_state` objektumába. Ez az adat kizárólag a szerver RAM memóriájában létezik, az adott WebSocket kapcsolathoz rendelve. Nem íródik lemezre, és teljesen el van zárva a többi látogató elől.
- **Átvitel**: Minden WebSocket kommunikációnak **HTTPS (WSS)** protokollon keresztül kell zajlania, így a kulcs titkosítva utazik a hálózaton.
- **Felhasználói felület (Kulcs ikon panel)**: A beviteli mező egy kulcs ikonnal jelölt, összecsukható oldalsáv-panelben (`🔑 API kulcs beállításai / API Key Settings`) kap helyet, megőrizve a felület tisztaságát. Ezen belül a mező `type="password"` tulajdonsággal maszkolja a kulcsot (egy beépített szem ikon segítségével bármikor megjeleníthető a beírt szöveg).
- **Hibás kulcs kezelése**: Amennyiben érvénytelen kulcs kerül megadására, és az API hitelesítési hibát dob, az alkalmazás egyértelmű hibaüzenettel útba igazítja a felhasználót, hogy a panel megnyitásával cserélje le a kulcsot egy újra.
- **Abszolút lejárati időzítő**: A kulcs a **megadásától számított 30 percig érvényes** a memóriában.
- **Munkamenet meghosszabbítási felugró ablak**: Pontosan **1 perccel a lejárat előtt** (a 29. percnél) megjelenik egy Bootstrap modal ablak, amely megkérdezi a felhasználótól, hogy szeretné-e meghosszabbítani a munkamenetet.
- **Hosszabbítási opciók**: Ha a felhasználó a meghosszabbítás mellett dönt, választhat **5, 10, 15 vagy 30 perc** közötti időtartamot a munkamenet aktívan tartásához. Ha a felhasználó bezárja vagy elutasítja a modal ablakot, a kulcs a hátralévő maximum 1 percben továbbra is használható marad, és csak a teljes 30 perces időtartam leteltekor törlődik automatikusan a `st.session_state`-ből.

---

## 3. Modellek, árak és felelősségkizárás

> [!WARNING]
> **Fontos felelősségkizárás:** A Google folyamatosan frissíti és vezeti ki a Gemini modelleket, illetve módosíthatja az árazást és az ingyenes kereteket. **API kulcs használata előtt mindig ellenőrizd, hogy a kiválasztott modell elérhető-e még és mennyi az aktuális díja!** A modell-elérhetőségből, kivezetésből vagy API-költségekből eredő esetleges eltérésekért a projekt készítője nem tud felelősséget vállalni.

- **Elérhető modellek (hivatalos lista):** [Google AI Studio – Modellek](https://aistudio.google.com/docs/models)
- **Aktuális díjszabás és limitek:** [Google AI Studio – Árak](https://aistudio.google.com/docs/pricing)

### Modell-ajánló és kategóriák (tájékoztató jellegű)

- **Korlátozottan ingyenes (Free Tier):** Bankkártya nélkül elérhető, szigorúbb percenkénti/napi kéréslimitekkel (RPM/RPD) – jellemzően a `Flash` és `Flash-Lite` modellek tartoznak ide (pl. [gemini-3.5-flash-lite](https://aistudio.google.com/docs/models/gemini-3.5-flash-lite), [gemini-3.1-flash-lite](https://aistudio.google.com/docs/models/gemini-3.1-flash-lite), [gemini-3-flash-preview](https://aistudio.google.com/docs/models/gemini-3-flash-preview), [gemini-2.5-flash-lite](https://aistudio.google.com/docs/models/gemini-2.5-flash-lite)). *Megjegyzés: az ingyenes rétegben küldött adatok felhasználhatók a Google modelljeinek fejlesztésére (kivéve az EGT/Svájc/UK régiót), és a keret túllépésekor hibaüzenet érkezik számlázás helyett.*
- **Olcsó (Paid Tier / fizetős csomag):** A legköltséghatékonyabb megoldások a `Flash-Lite` modellek (pl. [gemini-3.5-flash-lite](https://aistudio.google.com/docs/models/gemini-3.5-flash-lite), [gemini-3.1-flash-lite](https://aistudio.google.com/docs/models/gemini-3.1-flash-lite), [gemini-2.5-flash-lite](https://aistudio.google.com/docs/models/gemini-2.5-flash-lite)), amelyek nagy volumenre és gyors, alacsony költségű szövegfeldolgozásra készültek.
- **Szövegegyszerűsítéshez ajánlott:** Az alkalmazásban jelenleg a [gemini-3.5-flash-lite](https://aistudio.google.com/docs/models/gemini-3.5-flash-lite) van beállítva (`agents.py`, felülírható a `GEMINI_MODEL` környezeti változóval), illetve a [gemini-3-flash-preview](https://aistudio.google.com/docs/models/gemini-3-flash-preview) érdemes az aktuális listán ellenőrizni. *(Megjegyzés: a projekt 2026/06/23-án eredetileg a `gemini-3.5-flash` modellel készült el, amely mára már nem elérhető.)*
- **Vizuális ÍRÁS-hoz ajánlott:** A jelenlegi **Vizuális ÍRÁS** (ahogy a **Vizuális ABC** és a **Vizuális MATEK** is) **teljesen helyben fut a böngészőben – nem használ Gemini API-t, így nulla az API-költsége**. *(Ha egy későbbi verzió AI-alapú szóellenőrzéssel vagy képgenerálással bővülne, ahhoz is a gyors és olcsó `Flash` / `Flash-Lite` kategória lesz az ajánlott.)*
