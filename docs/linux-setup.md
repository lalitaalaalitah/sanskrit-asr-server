# Linux Setup Guide

Run **Su-śrotā** or **Swanada** locally on **Linux** (Ubuntu, Debian, Fedora, Arch, NixOS) and connect it to a Linux voice dictation app.

> **macOS user?** You can skip this page and go back to [README.md](../README.md).

---

## Step 1 — Install `uv` (One-Time Setup)
Open Terminal and run:

```sh
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Close and reopen Terminal (or run `source ~/.local/bin/env`), then verify:

```sh
uv --version
```

*(Optional — only needed if your dictation app sends `.m4a` / `.mp3` / `.webm` instead of `.wav`:)*
```sh
# Ubuntu / Debian
sudo apt install ffmpeg

# Fedora
sudo dnf install ffmpeg

# Arch
sudo pacman -S ffmpeg
```

---

## Step 2 — Download & Run the Server
Copy and paste these three commands one by one:

```sh
git clone https://github.com/lalitaalaalitah/sanskrit-asr-server.git
cd sanskrit-asr-server
uv run sanskrit_asr_server.py --backend sushrota
```

- First run downloads the Su-śrotā ONNX model (~178 MB) once and caches it in `~/.cache/huggingface`.
- **Keep that Terminal window open** while you dictate (press `Ctrl + C` to stop).

### Optional: Run Swanada Instead (Sanskrit + Indian English)
```sh
cd sanskrit-asr-server
uv run --with swanada sanskrit_asr_server.py --backend swanada --port 8001
```

---

## Step 3 — Verify the Server Is Running
Open a **second** Terminal window and run:

```sh
curl http://127.0.0.1:8000/health
```

Expected output:
```json
{"status":"ok","model":"sushrota-ctc-int8","version":"1.2.0"}
```

---

## Step 4 — Connect a Linux Dictation App
Any Linux dictation app that supports a **custom OpenAI-compatible transcription endpoint** works with these exact values:

| Setting | Su-śrotā (Sanskrit-only) | Swanada (Sanskrit + Indian English) |
| :--- | :--- | :--- |
| **API Endpoint** | `http://127.0.0.1:8000/v1/audio/transcriptions` | `http://127.0.0.1:8001/v1/audio/transcriptions` |
| **API Key** | Leave blank (or type `local`) | Leave blank (or type `local`) |
| **Model Name** | `sushrota-ctc-int8` | `swanada` |

Recommended open-source Linux apps:
- **[OpenWhispr](https://github.com/OpenWhispr/openwhispr)** (MIT) — global hotkey dictation, local Whisper/Parakeet + custom OpenAI-compatible endpoints.
- **HyperWhisper** (Apache-2.0) — Linux-first (`.deb`); local models + custom OpenAI-compatible endpoints.
- **SpeakoFlow** (MIT) — global hotkey dictation with configurable OpenAI-compatible endpoints.

---

## Step 5 — *(Optional)* Auto-Start with `systemd --user`
Create `~/.config/systemd/user/sushrota-asr.service`:

```ini
[Unit]
Description=Su-srota Local Sanskrit ASR Server
After=network-online.target

[Service]
ExecStart=%h/.local/bin/uv run --script /path/to/sanskrit-asr-server/sanskrit_asr_server.py --backend sushrota --host 127.0.0.1 --port 8000
Restart=on-failure
RestartSec=3

[Install]
WantedBy=default.target
```

*(Replace `/path/to/sanskrit-asr-server` with the actual folder path.)*

Enable and start it:
```sh
systemctl --user daemon-reload
systemctl --user enable --now sushrota-asr.service
systemctl --user status sushrota-asr.service
```
