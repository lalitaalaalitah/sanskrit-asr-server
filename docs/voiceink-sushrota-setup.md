# VoiceInk Setup Guide — Su-śrotā & Local Ollama

Step-by-step instructions for **VoiceInk** on macOS using the local **Su-śrotā** server and optional local **Ollama** post-processing.

> **Prerequisites:**
> 1. Install VoiceInk ([voiceink-install.md](voiceink-install.md) or official app).
> 2. Start the server (`uv run sanskrit_asr_server.py`, `nix-darwin`, or `brew services start sushrota-asr-server`) and confirm `curl http://127.0.0.1:8000/health` returns `{"status":"ok","model":"sushrota-ctc-int8","version":"1.2.0"}`.

---

## Step 1 — Add Su-śrotā as a Custom Transcription Model

1. Open **VoiceInk**.
2. Click **AI Models** in the left sidebar.
3. Click **Add** next to **Custom Transcription**.
4. Fill in every field:

   | Field | Value |
   | :--- | :--- |
   | **Display Name** | `Su-srota Sanskrit (Local)` |
   | **API Endpoint** | `http://127.0.0.1:8000/v1/audio/transcriptions` |
   | **API Key** | Leave blank (or type `local` — the server ignores it) |
   | **Model Name** | `sushrota-ctc-int8` |
   | **Multilingual Model** | **OFF** *(Su-śrotā is Sanskrit-only)* |

5. Click **Test Connection** → confirm it passes.
   *(VoiceInk sends a 1024-byte zero `probe.wav`; our server replies `HTTP 400`, which VoiceInk accepts as reachable.)*
6. Click **Save**.

---

## Step 2 — Create the `Sanskrit / Śāstra` Mode

1. Click **Modes** in the left sidebar.
2. Create a new Mode and name it **`Sanskrit / Śāstra`**.
3. *(Optional)* Set a trigger shortcut or app rule.
4. Under **Transcription**, select **`Su-srota Sanskrit (Local)`**.
5. Leave **AI Enhancement** **OFF** for your first test so you can verify raw Su-śrotā Devanāgarī output directly.
6. **Save** the Mode and dictate a short Sanskrit phrase.

---

## Step 3 — *(Optional)* Connect Local Ollama

VoiceInk's **Ollama** connection is for **post-transcription cleanup only** (never raw audio).

1. Confirm Ollama is running locally:
   ```sh
   curl http://127.0.0.1:11434/api/tags
   ```
2. In VoiceInk, click **AI Models** → select **Ollama** under local enhancement providers.
3. Verify **Base URL** is `http://localhost:11434` (equivalent to `http://127.0.0.1:11434`).
4. Click refresh / check connection, then pick an installed 3B–8B instruct model.

---

## Step 4 — *(Optional)* Enable AI Enhancement on the Mode

1. Go back to **Modes** → open **`Sanskrit / Śāstra`**.
2. Toggle on **AI Enhancement**, select **Ollama** and your model.
3. Create a new **Prompt** using one of these templates:

### Template A — Light Devanāgarī Cleanup *(Safest)*
Name: `Sanskrit Devanagari Cleanup`
```text
Fix only spacing, obvious sandhi boundaries, and punctuation in this Sanskrit Devanāgarī transcript. Do not translate, paraphrase, modernize, or add any words.
```

### Template B — Śāstra / LaTeX / IAST Cleanup
Name: `Sanskrit + LaTeX Cleanup`
```text
Fix spacing, sandhi boundaries, and any IAST, Devanāgarī, or LaTeX technical terms in the transcript without changing meaning, translating, or adding extra words.
```

4. Select the prompt and **Save** the Mode.

---

## Recommended Daily Three-Mode Setup

| Mode | Transcription Model | AI Enhancement | Use For |
| :--- | :--- | :--- | :--- |
| **Pure English / Coding** | **Parakeet TDT 0.6B v2** *(optional)* | Off | Code, terminal commands, emails, chat with zero Sanskrit |
| **English + Sanskrit AI** | **Whisper Large v3 Turbo** (or **Large v3**) + dictionary | Optional Ollama | Prompts mixing English, IAST Sanskrit, and LaTeX macros |
| **Sanskrit / Śāstra** | **`Su-srota Sanskrit (Local)`** | Optional Ollama | Pure Devanāgarī prose, ślokas, and śāstric dictation |

---

## Troubleshooting

| Symptom | Fix |
| :--- | :--- |
| **Test Connection** shows `HTTP 500` | Confirm `sanskrit_asr_server.py` is `>= 1.1.0` (`curl http://127.0.0.1:8000/health`). |
| **Connection refused / timeout** | Confirm server is running and inspect `/tmp/sushrota_asr.stderr.log` (or Homebrew service log). |
| **API Endpoint error (scheme)** | VoiceInk allows plain `http://` **only** for `localhost` / `127.0.0.1`. |
| **Ollama model list is empty** | Verify `curl http://127.0.0.1:11434/api/tags` returns models. |
| **Empty / garbled English output from Su-śrotā** | Expected — Su-śrotā is Sanskrit-only. Use **Whisper Large v3 Turbo** (or **Swanada**) for English or mixed speech. |
