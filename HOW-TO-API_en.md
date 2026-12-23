# API Usage and Key Management

This document describes how VisualBridge operates with and without a Gemini API key, and details the security and implementation guidelines for allowing external users to use their own keys.

---

## 1. Operation Without an API Key (Mock / Simulation Mode)

When the application starts without a valid `GEMINI_API_KEY` (or the placeholder is left intact in `.env`), it automatically boots into **Mock Mode**.

Contrary to expectation, users are **not strictly limited** to the 3 preconfigured templates (Neutral, Boy, and Girl). They can type custom text, which the system processes as follows:

- **No AI Text Simplification**: The Text Simplification Agent (Gemini) is disabled. The system falls back to a simple regular expression to split the input text into sentences at punctuation marks (`.`, `!`, `?`).
- **Heuristic Keyword Extraction**: Instead of smart AI mapping, the system uses a basic stopword filter to strip out common Hungarian and English structural words. Words longer than 2 characters that are not stopwords are treated as keywords.
- **Keyless Symbol Lookup**: The ARASAAC API is a free, public REST API and **does not require an API key**. The system queries these heurstically extracted keywords directly from the ARASAAC database.
- **Predefined Profiles**: The three default profiles (Neutral, Boy, Girl) use deterministic, pre-translated mock templates to showcase the ideal output quality of the AI model.

---

## 2. User-Provided API Key Integration

To allow users to access full Gemini-powered AI features without registering or sharing your server key, you can implement a front-end input form.

### Why URL-based Key Injection is NOT Recommended

Passing the API key as a query parameter in the URL (e.g., `https://visualbridge.app/?key=AIzaSy...`) is a security vulnerability:

1. **Browser History**: The key remains visible in the browser's navigation history.
2. **Server & Proxy Logs**: The URL is stored in plain text in webserver, reverse-proxy (e.g., Nginx, Apache), and CDN logs.

> *Note: Referer leakage is not an active issue at this time as there are no external reference pages.*

### Recommended Security Pattern: In-Memory Session State with Expiration

The safest way to handle user-provided keys is an **in-memory sidebar form** combined with a session expiration mechanism.

```mermaid
flowchart TD
    Input[User Inputs Key] --> Session[st.session_state.user_key]
    Session --> RAM[Memory Only RAM]
    RAM --> Expiry{30 Mins Elapsed?}
    Expiry -->|29 Min Mark| Modal[Bootstrap Modal Prompt]
    Modal -->|Extend: 5/10/15/30 mins| Session
    Modal -->|Dismiss| Active[Usable until 30 Min mark]
    Active --> Expiry
    Expiry -->|Yes / 30 Mins Over| Delete[Auto-delete / Clear State]
```

- **Storage**: Store the key in Streamlit's `st.session_state`. Session state data resides entirely in the server's RAM, bound to a specific WebSocket connection. It is never written to disk and is completely isolated from other users.
- **Transport**: All WebSocket communications must run over **HTTPS (WSS)** so the key is encrypted in transit.
- **User Interface (Collapsible Settings)**: The key input field is kept hidden inside a collapsible sidebar expander labeled with a key icon (`🔑 API Key Settings`). Inside this expander, the input field uses `type="password"` (hidden characters with a show/hide toggle).
- **Invalid Key Handling**: If a user enters an incorrect key and the API returns an authorization error, the app displays a prominent guide directing the user to reopen the expander and replace the key.
- **Absolute Expiration Timer**: The key is kept in memory for a maximum duration of **30 minutes from the time it was submitted**.
- **Session Extension Prompt**: Exactly **1 minute before expiration** (at the 29-minute mark), a Bootstrap modal dialog pops up, prompting the user if they wish to extend their session.
- **Extension Options**: If the user chooses to extend, they are presented with a selection of **5, 10, 15, or 30 minutes** to keep their session active. If the modal is dismissed, the key remains usable for the remaining 1 minute until the full 30-minute timer expires, at which point it is automatically cleared from `st.session_state`.

---

## 3. Models, Pricing & Disclaimer

> [!WARNING]
> **Important Disclaimer:** Google frequently updates and deprecates Gemini models, and may change pricing or free-tier quotas at any time. **Before using an API key, always verify that your chosen model is still active and check its current pricing!** The project author cannot assume responsibility for model availability, deprecations, or unexpected API charges.

- **Available Models (official list):** [Google AI Studio – Models](https://aistudio.google.com/docs/models)
- **Current Pricing & Limits:** [Google AI Studio – Pricing](https://aistudio.google.com/docs/pricing)

### Model Guide & Recommendations (informational only)

- **Limited Free Tier:** Available without a credit card under strict RPM/RPD rate limits — typically `Flash` and `Flash-Lite` models (e.g., [gemini-3.5-flash-lite](https://aistudio.google.com/docs/models/gemini-3.5-flash-lite), [gemini-3.1-flash-lite](https://aistudio.google.com/docs/models/gemini-3.1-flash-lite), [gemini-3-flash-preview](https://aistudio.google.com/docs/models/gemini-3-flash-preview), [gemini-2.5-flash-lite](https://aistudio.google.com/docs/models/gemini-2.5-flash-lite)). *Note: exceeding free-tier limits returns an error rather than billing you, though prompts may be used for product improvement outside EEA/Switzerland/UK.*
- **Low-Cost (Paid Tier):** `Flash-Lite` variants (e.g., [gemini-3.5-flash-lite](https://aistudio.google.com/docs/models/gemini-3.5-flash-lite), [gemini-3.1-flash-lite](https://aistudio.google.com/docs/models/gemini-3.1-flash-lite), [gemini-2.5-flash-lite](https://aistudio.google.com/docs/models/gemini-2.5-flash-lite)) offer the lowest token rates for fast, high-volume tasks.
- **Recommended for Text Simplification:** `agents.py` currently uses [gemini-3.5-flash-lite](https://aistudio.google.com/docs/models/gemini-3.5-flash-lite) (overridable via the `GEMINI_MODEL` environment variable); [gemini-3-flash-preview](https://aistudio.google.com/docs/models/gemini-3-flash-preview) is also a good alternative to check on the live models page. *(Note: the project was originally completed on 2026/06/23 with `gemini-3.5-flash`, which is no longer available.)*
- **Recommended for Visual WRITING:** The current **Visual WRITING** module (as well as **Visual ABC** and **Visual MATH**) **runs 100% locally in the browser — it uses no Gemini API calls and incurs zero API cost**. *(If future iterations add AI-based word checks or image generation, a fast, low-cost `Flash` or `Flash-Lite` model would be recommended.)*
