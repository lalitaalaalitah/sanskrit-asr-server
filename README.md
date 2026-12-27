# sanskrit-asr-server

> Local Sanskrit voice dictation (Su-śrotā & Swanada) for **macOS, Windows & Linux** — VoiceInk, OpenWhispr & custom OpenAI-compatible bridge

A free, offline, privacy-first **local speech-to-text server** that lets you dictate **Sanskrit (Devanāgarī)** directly into **VoiceInk** (or any OpenAI-compatible dictation app) on your Mac—no audio leaves your computer.

Supports two specialized Sanskrit models:
- **Su-śrotā ONNX** (`gnumanth/sushrota-sanskrit-asr-onnx`, ~178 MB) — built for **śāstric prose, ślokas, and recitational Sanskrit**.
- **Swanada** (`gnumanth/swanada`) — built for **Classical Sanskrit + Indian English** code-switching and 10 Indic languages.

---

## Pick Your Operating System
- **macOS:** Follow the steps below (Homebrew, `uv`, or `nix-darwin` + **VoiceInk**).
- **Windows (10 / 11):** Go directly to **[docs/windows-setup.md](docs/windows-setup.md)**.
- **Linux:** Go directly to **[docs/linux-setup.md](docs/linux-setup.md)**.

---

## Before You Start (Opening Terminal on macOS)
1. Press `Command (⌘) + Space` to open **Spotlight**.
2. Type **`Terminal`** and press **Return**.
3. Copy and paste each command block below into Terminal and press **Return**.

---

## Choose One Way to Install the Server

### Option 1 — Homebrew *(Easiest — Recommended for Most Mac Users)*
If you already have [Homebrew](https://brew.sh), copy and paste these three commands one by one:

```sh
brew tap lalitaalaalitah/tap
brew install sushrota-asr-server
brew services start sushrota-asr-server
```

*(It will now start automatically every time you turn on your Mac.)*

**Helpful Homebrew commands (for later):**
```sh
# Check if it is running
brew services list

# Restart the server
brew services restart sushrota-asr-server

# Stop the server
brew services stop sushrota-asr-server
```

---

### Option 2 — Download & Run Directly with `uv` *(No Homebrew Tap Needed)*
First install `uv` (if you don't have it) by visiting [docs.astral.sh/uv](https://docs.astral.sh/uv/getting-started/installation/). Then run these exact commands to download this project, move into its folder, and start the server:

```sh
git clone https://github.com/lalitaalaalitah/sanskrit-asr-server.git
cd sanskrit-asr-server
uv run sanskrit_asr_server.py --backend sushrota
```

- The first run downloads the Su-śrotā model (~178 MB) once and caches it on your Mac.
- **Keep that Terminal window open** while you dictate (press `Ctrl + C` to stop).

**To run Swanada (Classical Sanskrit + Indian English) instead:**
```sh
cd sanskrit-asr-server
uv run --with swanada sanskrit_asr_server.py --backend swanada --port 8001
```

---

### Option 3 — Nix-Darwin *(For Nix Users Only)*
Clone the repo if you want the local script and module files:

```sh
git clone https://github.com/lalitaalaalitah/sanskrit-asr-server.git
```

Then follow **[docs/sushrota-nix-darwin.md](docs/sushrota-nix-darwin.md)** using the ready-to-import module **[nix/sushrota_asr.nix](nix/sushrota_asr.nix)** (includes the Darwin Clang `23` `microsoft-gsl` fix for `onnxruntime`).

---

## Step 2 — Check That the Server Is Running
Paste this command in Terminal:

```sh
curl http://127.0.0.1:8000/health
```

You should see:
```json
{"status":"ok","model":"sushrota-ctc-int8","version":"1.2.0"}
```

---

## Step 3 — Install & Connect VoiceInk
1. **Install VoiceInk** (if you don't have it yet): **[docs/voiceink-install.md](docs/voiceink-install.md)**
2. **Connect this server to VoiceInk** (+ optional local Ollama cleanup): **[docs/voiceink-sushrota-setup.md](docs/voiceink-sushrota-setup.md)**

---

## Documentation Index
- **[docs/voiceink-install.md](docs/voiceink-install.md)** — Build and install **VoiceInk** free from source on Apple Silicon (no Homebrew required).
- **[docs/voiceink-sushrota-setup.md](docs/voiceink-sushrota-setup.md)** — Click-by-click **VoiceInk** setup for **Custom Transcription**, **`Sanskrit / Śāstra` Mode**, optional local **Ollama** post-processing, and cleanup prompt templates.
- **[docs/sushrota-nix-darwin.md](docs/sushrota-nix-darwin.md)** — `nix-darwin` LaunchAgent module, build fixes, health checks, logs, and running Swanada side-by-side.
- **[docs/windows-setup.md](docs/windows-setup.md)** — Step-by-step **Windows** PowerShell setup (`uv`, OpenWhispr/SpeakoFlow, Startup folder).
- **[docs/linux-setup.md](docs/linux-setup.md)** — Step-by-step **Linux** setup (`uv`, OpenWhispr/HyperWhisper/SpeakoFlow, `systemd --user`).
- **[docs/sanskrit-models.md](docs/sanskrit-models.md)** — Comparison of Su-śrotā, Swanada, IndicConformer, IndicWhisper, Whisper Large v3 / Turbo, and Parakeet TDT (and why Ollama cannot run ASR models directly).

---

## Credits
- **Su-śrotā Sanskrit ASR:** Prof. Prathosh A. P., IISc Bengaluru ([`prathoshap/sushrota-sanskrit-asr`](https://huggingface.co/prathoshap/sushrota-sanskrit-asr))
- **Su-śrotā ONNX export:** [`gnumanth/sushrota-sanskrit-asr-onnx`](https://huggingface.co/gnumanth/sushrota-sanskrit-asr-onnx)
- **Swanada:** [`hemanth/swanada`](https://github.com/hemanth/swanada) / [`gnumanth/swanada`](https://huggingface.co/gnumanth/swanada)
- **VoiceInk:** [`Beingpax/VoiceInk`](https://github.com/Beingpax/VoiceInk)

## License
[MIT](LICENSE)
