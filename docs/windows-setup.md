# Windows Setup Guide

Run **Su-śrotā** or **Swanada** locally on **Windows 10 / 11** and connect it to a Windows voice dictation app.

> **macOS user?** You can skip this page and go back to [README.md](../README.md).

---

## Step 1 — Open PowerShell
1. Press the **Windows key** on your keyboard.
2. Type **`PowerShell`** and press **Enter**.

---

## Step 2 — Install `uv` (One-Time Setup)
Copy and paste this command into PowerShell and press **Enter**:

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Close PowerShell, then **open a new PowerShell window** so `uv` is recognized. Verify with:

```powershell
uv --version
```

*(Optional — only needed if your dictation app sends `.m4a` / `.mp3` / `.webm` instead of `.wav`:)*
```powershell
winget install Gyan.FFmpeg
```

---

## Step 3 — Download & Run the Server
Copy and paste these three commands one by one:

```powershell
git clone https://github.com/lalitaalaalitah/sanskrit-asr-server.git
cd sanskrit-asr-server
uv run sanskrit_asr_server.py --backend sushrota
```

- First run downloads the Su-śrotā ONNX model (~178 MB) once and caches it locally.
- **Keep that PowerShell window open** while you dictate (press `Ctrl + C` to stop).

*(No Git installed? Download the ZIP from [GitHub](https://github.com/lalitaalaalitah/sanskrit-asr-server), extract it, right-click inside the folder → **Open in Terminal**, and run `uv run sanskrit_asr_server.py --backend sushrota`.)*

### Optional: Run Swanada Instead (Sanskrit + Indian English)
```powershell
cd sanskrit-asr-server
uv run --with swanada sanskrit_asr_server.py --backend swanada --port 8001
```

---

## Step 4 — Verify the Server Is Running
Open a **second** PowerShell window and run:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health
```

Expected output:
```text
status model             version
------ -----             -------
ok     sushrota-ctc-int8 1.2.0
```

---

## Step 5 — Connect a Windows Dictation App
Any Windows dictation app that supports a **custom OpenAI-compatible transcription endpoint** works with these exact values:

| Setting | Su-śrotā (Sanskrit-only) | Swanada (Sanskrit + Indian English) |
| :--- | :--- | :--- |
| **API Endpoint** | `http://127.0.0.1:8000/v1/audio/transcriptions` | `http://127.0.0.1:8001/v1/audio/transcriptions` |
| **API Key** | Leave blank (or type `local`) | Leave blank (or type `local`) |
| **Model Name** | `sushrota-ctc-int8` | `swanada` |

Recommended open-source Windows apps:
- **[OpenWhispr](https://github.com/OpenWhispr/openwhispr)** (MIT) — global hotkey dictation, local Whisper/Parakeet + custom OpenAI-compatible endpoints.
- **SpeakoFlow** (MIT) — global hotkey dictation with configurable OpenAI-compatible endpoints.

*(Optional)* For post-transcription cleanup (spacing, IAST, LaTeX), point the app's AI cleanup step at local **Ollama** (`http://127.0.0.1:11434`). Ollama cannot run `.onnx` audio models directly.

---

## Step 6 — *(Optional)* Auto-Start on Login
1. Press `Win + R`, type `shell:startup`, and press **Enter**.
2. Create a shortcut pointing to:
   ```text
   powershell.exe -WindowStyle Minimized -Command "cd C:\path\to\sanskrit-asr-server; uv run sanskrit_asr_server.py --backend sushrota"
   ```
   *(Replace `C:\path\to\sanskrit-asr-server` with the actual folder path.)*
