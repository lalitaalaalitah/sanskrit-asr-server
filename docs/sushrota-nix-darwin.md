# Su-śrotā Sanskrit ASR Server (`nix-darwin`)

Declarative, always-on local OpenAI-compatible transcription server running **Su-śrotā ONNX** (`gnumanth/sushrota-sanskrit-asr-onnx`) on macOS via `nix-darwin`. Zero `uv`, zero manual virtualenvs, and zero manual startup.

---

## 1. Architecture

```text
VoiceInk hotkey (audio)
   → http://127.0.0.1:8000/v1/audio/transcriptions   (sushrota-asr-server, LaunchAgent)
   → [Optional] http://localhost:11434               (local Ollama, AI Enhancement)
   → pasted text
```

- **Why not Ollama for audio?** Ollama only serves GGUF text/vision LLMs (`llama.cpp`). It cannot load `.onnx` or `.nemo` Conformer-CTC speech models and has no `/v1/audio/transcriptions` endpoint.
- **How it bridges:** [sanskrit_asr_server.py](../sanskrit_asr_server.py) accepts `POST /v1/audio/transcriptions` (`multipart/form-data`), converts input audio to 16 kHz mono float32 PCM (`soundfile` + linear resampling, with `ffmpeg` fallback), runs `preprocessor.onnx` + `sushrota_sanskrit_ctc_int8.onnx`, and returns `{"text": "..."}` (or plain text if `response_format=text`).

---

## 2. Usage in `nix-darwin`

Copy [nix/sushrota_asr.nix](../nix/sushrota_asr.nix) into your `nix-darwin` config, import it, and set `scriptPath` and `cacheDir`:

```nix
services.sushrotaAsr = {
  enable = true;
  backend = "sushrota"; # or "swanada"
  host = "127.0.0.1";
  port = 8000;
  label = "org.local.sushrota_asr";
  scriptPath = "/path/to/sanskrit-asr-server/sanskrit_asr_server.py";
  cacheDir = "/path/to/home/.cache/huggingface";
};
```

Stage the new file in git (required by flakes) and switch:
```sh
git add services/darwin/sushrota_asr.nix
sudo darwin-rebuild switch --flake ~/nix
```

---

## 3. Build & Compatibility Fixes Included

### Darwin Clang `23.x` + `microsoft-gsl-4.2.2`
- **Symptom:** `onnxruntime` fails during build because `microsoft-gsl-4.2.2` enables `-DGSL_TEST:BOOL=TRUE`, triggering `-Werror,-Wlifetime-safety-intra-tu-constructor-suggestions` in Clang `23`.
- **Fix:** Because `microsoft-gsl` is header-only, `sushrota_asr.nix` overrides it on Darwin with `doCheck = false` and `-DGSL_TEST=OFF`, then passes it into `pkgs.onnxruntime.override` → `ps.onnxruntime.override`.

### VoiceInk `probe.wav` Connection Test
- **Symptom:** VoiceInk's **Test Connection** fails with `HTTP 500` on naive servers.
- **Root cause:** VoiceInk uploads 1024 zero bytes as `probe.wav` and treats HTTP `200`, `400`, `415`, or `422` as **success**.
- **Fix:** `sanskrit_asr_server.py` (`1.2.0`) catches `ffmpeg` decode errors and returns **HTTP `400`**.

### `sanskrit_vocab.json` 257-Token CTC Decoding
- `sanskrit_vocab.json` is a 257-element JSON list with `"<blank>"` at index `0` and `"<unk>"` at index `1`. `greedy_ctc_decode` indexes `vocab[idx]` directly (no `-1` offset) and skips both special tokens.

---

## 4. Operations & Verification Commands

```sh
# Check binary and version
which sushrota-asr-server
sushrota-asr-server --version
sushrota-asr-server --self-test

# Check LaunchAgent state
launchctl list | grep sushrota

# Check HTTP health endpoint
curl http://127.0.0.1:8000/health
# Expected: {"status":"ok","model":"sushrota-ctc-int8","version":"1.2.0"}

# Simulate VoiceInk's connection probe (expects HTTP 400)
head -c 1024 /dev/zero > /tmp/probe.wav
curl -sS -o /dev/null -w "HTTP %{http_code}\n" \
  -X POST http://127.0.0.1:8000/v1/audio/transcriptions \
  -F "file=@/tmp/probe.wav" -F "model=sushrota-ctc-int8"
rm -f /tmp/probe.wav

# Restart after editing sanskrit_asr_server.py (no rebuild needed)
launchctl kickstart -k gui/$(id -u)/org.local.sushrota_asr

# Inspect logs
tail -n 30 /tmp/sushrota_asr.stderr.log
tail -n 20 /tmp/sushrota_asr.stdout.log
```

---

## 5. Optional: Run Swanada Side-by-Side
```sh
uv run --with swanada sanskrit_asr_server.py --backend swanada --port 8001
```
Then add a second **Custom Transcription** model in VoiceInk pointing to `http://127.0.0.1:8001/v1/audio/transcriptions` with **Model Name** `swanada` and **Multilingual Model** **ON**.
