# sanskrit-asr-server

> Local Sanskrit voice dictation (Su-śrotā & Swanada) for macOS — VoiceInk bridge with Nix-Darwin & Homebrew

A minimal, zero-PyTorch local **OpenAI-compatible `POST /v1/audio/transcriptions` server** that lets you run specialized Sanskrit speech-to-text (ASR) models inside **VoiceInk** (or any OpenAI-compatible dictation client):

- **Su-śrotā ONNX** (`gnumanth/sushrota-sanskrit-asr-onnx`, ~178 MB) — fine-tuned for śāstric prose, ślokas, and recitational Sanskrit.
- **Swanada** (`gnumanth/swanada`) — Classical Sanskrit + Indian English code-switching and 10 Indic languages.

---

## Quick Start

### Option 1 — Run Immediately with `uv` (Any macOS / Linux)
```sh
# Su-śrotā ONNX (downloads ~178 MB once from Hugging Face; no PyTorch/NeMo)
uv run sanskrit_asr_server.py --backend sushrota

# Swanada (Classical Sanskrit + Indian English code-switching)
uv run --with swanada sanskrit_asr_server.py --backend swanada
```

### Option 2 — Install Always-On via `nix-darwin` (macOS)
See **[docs/sushrota-nix-darwin.md](docs/sushrota-nix-darwin.md)** and the ready-to-import module **[nix/sushrota_asr.nix](nix/sushrota_asr.nix)** (includes the Darwin Clang `23` `microsoft-gsl` fix for `onnxruntime`).

### Option 3 — Install via Homebrew Tap (macOS)
```sh
brew tap <owner>/<tap>
brew install sushrota-asr-server
brew services start sushrota-asr-server
```

---

## Verify the Server
```sh
curl http://127.0.0.1:8000/health
# {"status":"ok","model":"sushrota-ctc-int8","version":"1.2.0"}
```

---

## Documentation
- **[docs/voiceink-install.md](docs/voiceink-install.md)** — Build and install **VoiceInk** free from source on Apple Silicon (no Homebrew required).
- **[docs/voiceink-sushrota-setup.md](docs/voiceink-sushrota-setup.md)** — Step-by-step **VoiceInk** configuration for **Custom Transcription**, **`Sanskrit / Śāstra` Mode**, optional local **Ollama** post-processing, and cleanup prompt templates.
- **[docs/sushrota-nix-darwin.md](docs/sushrota-nix-darwin.md)** — `nix-darwin` LaunchAgent module, build fixes, health checks, logs, and running Swanada side-by-side.
- **[docs/sanskrit-models.md](docs/sanskrit-models.md)** — Comparison of Su-śrotā, Swanada, IndicConformer, IndicWhisper, Whisper Large v3 / Turbo, and Parakeet TDT (and why Ollama cannot run ASR models directly).

---

## Credits
- **Su-śrotā Sanskrit ASR:** Prof. Prathosh A. P., IISc Bengaluru ([`prathoshap/sushrota-sanskrit-asr`](https://huggingface.co/prathoshap/sushrota-sanskrit-asr))
- **Su-śrotā ONNX export:** [`gnumanth/sushrota-sanskrit-asr-onnx`](https://huggingface.co/gnumanth/sushrota-sanskrit-asr-onnx)
- **Swanada:** [`hemanth/swanada`](https://github.com/hemanth/swanada) / [`gnumanth/swanada`](https://huggingface.co/gnumanth/swanada)
- **VoiceInk:** [`Beingpax/VoiceInk`](https://github.com/Beingpax/VoiceInk)

## License
[MIT](LICENSE)
