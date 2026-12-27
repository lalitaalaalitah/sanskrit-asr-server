#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = [
#   "fastapi>=0.115",
#   "huggingface-hub>=0.25",
#   "numpy>=1.26",
#   "onnxruntime>=1.19",
#   "python-multipart>=0.0.9",
#   "soundfile>=0.12",
#   "uvicorn>=0.30",
# ]
# ///
"""Minimal OpenAI-compatible /v1/audio/transcriptions server for VoiceInk.

Supports:
  - sushrota: IISc Su-srota Sanskrit ASR (ONNX INT8, zero PyTorch/NeMo)
  - swanada:  Swanada Classical Sanskrit + Indian English ASR (run with --with swanada)

Usage:
  uv run sanskrit_asr_server.py --backend sushrota
  uv run --with swanada sanskrit_asr_server.py --backend swanada
"""

from __future__ import annotations

import argparse
import json
import logging
import subprocess
import tempfile
from pathlib import Path
from typing import Any

import numpy as np
import soundfile as sf
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import PlainTextResponse

__version__ = "1.2.0"

TARGET_SR = 16_000
SUSHROTA_REPO = "gnumanth/sushrota-sanskrit-asr-onnx"
SUSHROTA_FILES = (
    "preprocessor.onnx",
    "sushrota_sanskrit_ctc_int8.onnx",
    "sanskrit_vocab.json",
)

log = logging.getLogger("sanskrit_asr_server")


def _load_wav_16k_mono(data: bytes, suffix: str = ".wav") -> np.ndarray:
    """Decode audio bytes to 16 kHz mono float32 PCM, falling back to ffmpeg."""
    with tempfile.NamedTemporaryFile(suffix=suffix, delete=True) as src:
        src.write(data)
        src.flush()
        try:
            wav, sr = sf.read(src.name, dtype="float32")
        except Exception:
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=True) as dst:
                try:
                    subprocess.run(
                        [
                            "ffmpeg",
                            "-y",
                            "-loglevel",
                            "error",
                            "-i",
                            src.name,
                            "-ac",
                            "1",
                            "-ar",
                            str(TARGET_SR),
                            "-f",
                            "wav",
                            dst.name,
                        ],
                        check=True,
                        capture_output=True,
                        text=True,
                    )
                except subprocess.CalledProcessError as exc:
                    raise ValueError(
                        exc.stderr.strip() or "Invalid or unrecognized audio format."
                    ) from exc
                wav, sr = sf.read(dst.name, dtype="float32")

    if wav.ndim > 1:
        wav = wav.mean(axis=1)
    if sr != TARGET_SR and len(wav) > 0:
        # ponytail: linear interp avoids scipy/librosa dep; adequate for speech resampling.
        n_out = max(1, int(round(len(wav) * TARGET_SR / sr)))
        wav = np.interp(
            np.linspace(0, len(wav) - 1, n_out, dtype=np.float32),
            np.arange(len(wav), dtype=np.float32),
            wav,
        ).astype(np.float32)
    return np.ascontiguousarray(wav, dtype=np.float32)


def greedy_ctc_decode(logits: np.ndarray, vocab: Any) -> str:
    """Collapse repeated CTC tokens and drop <blank> (index 0) and <unk>."""
    ids = np.argmax(logits, axis=-1)
    pieces: list[str] = []
    prev = -1
    for raw_id in ids:
        idx = int(raw_id)
        if idx != prev and idx != 0:
            if isinstance(vocab, list) and 0 <= idx < len(vocab):
                token = vocab[idx]
            elif isinstance(vocab, dict):
                token = vocab.get(str(idx), "")
            else:
                token = ""
            if token not in ("<blank>", "<unk>"):
                pieces.append(token)
        prev = idx
    return "".join(pieces).replace("▁", " ").replace("·", " ").strip()


class SushrotaBackend:
    name = "sushrota-ctc-int8"

    def __init__(self) -> None:
        import onnxruntime as ort
        from huggingface_hub import hf_hub_download

        log.info("Loading %s from Hugging Face cache/hub...", SUSHROTA_REPO)
        paths = [
            hf_hub_download(repo_id=SUSHROTA_REPO, filename=fn)
            for fn in SUSHROTA_FILES
        ]
        self.prep = ort.InferenceSession(paths[0])
        self.asr = ort.InferenceSession(paths[1])
        self.vocab = json.loads(Path(paths[2]).read_text(encoding="utf-8"))
        log.info("Su-srota ONNX ready.")

    def transcribe(self, wav_16k: np.ndarray, language: str | None = None) -> str:
        if len(wav_16k) == 0:
            return ""
        audio = wav_16k[np.newaxis, :]
        length = np.array([len(wav_16k)], dtype=np.int64)
        feats, flen = self.prep.run(None, {"audio_signal": audio, "length": length})
        logits = self.asr.run(None, {"audio_signal": feats, "length": flen})[0]
        return greedy_ctc_decode(logits[0], self.vocab)


class SwanadaBackend:
    name = "swanada"

    def __init__(self, language: str = "auto", tier: str = "studio") -> None:
        try:
            from swanada import Swanada
        except ImportError as exc:
            raise SystemExit(
                "Swanada is not installed. Run:\n"
                "  uv run --with swanada sanskrit_asr_server.py --backend swanada"
            ) from exc

        log.info("Loading Swanada (tier=%s, language=%s)...", tier, language)
        self.default_language = language
        self.stt = Swanada.create(
            language=language, code_switch_en=True, tier=tier
        )
        log.info("Swanada ready.")

    def transcribe(self, wav_16k: np.ndarray, language: str | None = None) -> str:
        if len(wav_16k) == 0:
            return ""
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=True) as tmp:
            sf.write(tmp.name, wav_16k, TARGET_SR, subtype="PCM_16")
            result = self.stt.transcribe(tmp.name)
        return (result.text or "").strip()


def build_app(backend: SushrotaBackend | SwanadaBackend) -> FastAPI:
    app = FastAPI(title="Sanskrit Local ASR Server", version=__version__)

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok", "model": backend.name, "version": __version__}

    @app.post("/v1/audio/transcriptions")
    async def transcriptions(
        file: UploadFile = File(...),
        model: str | None = Form(None),
        language: str | None = Form(None),
        response_format: str = Form("json"),
    ) -> Any:
        raw = await file.read()
        if not raw:
            raise HTTPException(status_code=400, detail="Empty audio upload.")
        suffix = Path(file.filename or "audio.wav").suffix or ".wav"
        try:
            wav = _load_wav_16k_mono(raw, suffix=suffix)
            text = backend.transcribe(wav, language=language)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        except Exception as exc:
            log.exception("Transcription failed")
            raise HTTPException(status_code=500, detail=str(exc)) from exc

        if response_format == "text":
            return PlainTextResponse(text)
        return {"text": text}

    return app


def _run_self_test() -> None:
    logits = np.full((6, 5), -10.0, dtype=np.float32)
    for step, cls_id in enumerate((0, 2, 2, 1, 3, 4)):
        logits[step, cls_id] = 10.0
    assert (
        greedy_ctc_decode(logits, ["<blank>", "<unk>", "अ", "▁", "ब"]) == "अ ब"
    )
    assert (
        greedy_ctc_decode(
            logits, {"0": "<blank>", "1": "<unk>", "2": "अ", "3": "·", "4": "ब"}
        )
        == "अ ब"
    )
    print("self-test OK")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Local OpenAI-compatible Sanskrit ASR server for VoiceInk."
    )
    parser.add_argument(
        "-v", "--version", action="version", version=f"%(prog)s {__version__}"
    )
    parser.add_argument(
        "--backend",
        choices=("sushrota", "swanada"),
        default="sushrota",
        help="ASR backend to serve (default: sushrota)",
    )
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument(
        "--language",
        default="auto",
        help="Default language for Swanada (default: auto)",
    )
    parser.add_argument(
        "--tier",
        choices=("studio", "mobile"),
        default="studio",
        help="Model tier for Swanada (default: studio)",
    )
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="Run quick decode self-check and exit.",
    )
    args = parser.parse_args()

    if args.self_test:
        _run_self_test()
        return

    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s"
    )
    import uvicorn

    backend: SushrotaBackend | SwanadaBackend
    if args.backend == "sushrota":
        backend = SushrotaBackend()
    else:
        backend = SwanadaBackend(language=args.language, tier=args.tier)

    uvicorn.run(build_app(backend), host=args.host, port=args.port)


if __name__ == "__main__":
    main()
