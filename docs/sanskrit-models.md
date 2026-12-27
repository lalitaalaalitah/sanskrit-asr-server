# Sanskrit & Śāstric Speech-to-Text Models

Comparison of local/open-source ASR models for **Sanskrit śāstra**, **recitation**, and **Sanskrit–English code-switching**.

---

## 1. Summary Matrix

| Model | Scope | Architecture | Local Runtime | VoiceInk Support |
| :--- | :--- | :--- | :--- | :--- |
| **Su-śrotā** (`prathoshap/sushrota-sanskrit-asr`) | **Śāstric, Vedic, recitational Sanskrit** | IndicConformer-CTC (~115M–129M active) | NeMo (`.nemo`) or INT8 ONNX (`~178 MB`) | Via `sanskrit_asr_server.py` |
| **Swanada** (`gnumanth/swanada`) | **Classical Sanskrit + Indian English** + 10 Indic | Dual-tier Conformer-CTC + 12-way Auto-LID | ONNX/WASM/Python (`177 MiB` Studio / `25 MiB` Mobile) | Via `sanskrit_asr_server.py --backend swanada` |
| **Whisper Large v3 Turbo** *(or Large v3)* | **Multilingual (99 languages)** | Encoder–decoder Transformer | Native `whisper.cpp` (Metal/CoreML) | Built-in |
| **IndicConformer** *(AI4Bharat)* | 22 scheduled Indian languages (incl. `sa`) | Hybrid CTC/RNN-T Conformer | NeMo | Bridge required |
| **IndicWhisper** | Indian languages / Vedavani Vedic benchmark | Fine-tuned Whisper | PyTorch / HF | Convert to `whisper.cpp` |
| **Parakeet TDT 0.6B v2** | **English only** (v3: 25 European) | FastConformer TDT | Native Core ML / Neural Engine | Built-in *(skip for Sanskrit)* |

---

## 2. Detailed Notes

### Su-śrotā (Best for Pure Śāstric Sanskrit)
- **Origin:** Prof. Prathosh A. P.'s lab at **IISc Bengaluru** (`Vāgbodhinī`).
- **Training target:** Śāstric prose, Bhāgavata/Vedic chants, and structured recitations where general multilingual models drift into Hindi or break *sandhi*.
- **Repositories:**
  - NeMo checkpoint: [`prathoshap/sushrota-sanskrit-asr`](https://huggingface.co/prathoshap/sushrota-sanskrit-asr) (`sushrota_sanskrit_asr_v13b.nemo`)
  - INT8 ONNX export: [`gnumanth/sushrota-sanskrit-asr-onnx`](https://huggingface.co/gnumanth/sushrota-sanskrit-asr-onnx)
  - Dataset: [`prathoshap/sushrota-sanskrit-asr-data`](https://huggingface.co/datasets/prathoshap/sushrota-sanskrit-asr-data)
- **Tradeoff:** Weak on English prose—use a separate Mode with Whisper or Parakeet for English.

### Swanada (Best Lightweight Sanskrit + Indian English)
- **Origin:** [`hemanth/swanada`](https://github.com/hemanth/swanada) / [`gnumanth/swanada`](https://huggingface.co/gnumanth/swanada)
- **Why interesting:** Built for **Classical Sanskrit (`sa`) + Indian English (`en`)** code-switching and 10 Indic languages, with a sub-millisecond 12-way auto-LID (`lid.bin`, ~396 KiB).
- **Tiers:**
  - **Studio:** ~177.4 MiB Conformer-Large (desktop/server accuracy)
  - **Mobile:** ~25.35 MiB Conformer-Small + ~515 KB hot-swappable language heads

### Related Datasets & Community Models
- **Vedavani benchmark:** [`sanganaka/Vedavani-Dataset`](https://huggingface.co/datasets/sanganaka/Vedavani-Dataset) (~54 hours of Ṛgveda / Atharvaveda recitation).
- **Community Whisper fine-tune:** [`rverma251/sanskrit-whisper-asr`](https://huggingface.co/rverma251/sanskrit-whisper-asr) (general Sanskrit rather than specifically śāstric prose).

---

## 3. Why Ollama Cannot Run These Models Directly
- **Ollama** serves **text/vision LLMs** (GGUF via `llama.cpp`). It does not support `.onnx`/`.nemo` Conformer-CTC audio models or expose `/v1/audio/transcriptions`.
- In VoiceInk, **Ollama** sits **after** STT (under **AI Enhancement**) to clean up punctuation, IAST, or LaTeX terms—not to transcribe microphone audio.
