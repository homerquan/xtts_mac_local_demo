from __future__ import annotations

import os
import time
import uuid
from pathlib import Path
from threading import Lock

import torch
from fastapi import FastAPI, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from TTS.api import TTS

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
GENERATED_DIR = BASE_DIR / "generated"
MODEL_NAME = "tts_models/en/ljspeech/tacotron2-DDC"

GENERATED_DIR.mkdir(parents=True, exist_ok=True)


class TTSManager:
    def __init__(self) -> None:
        self._model: TTS | None = None
        self._device = self._detect_device()
        self._lock = Lock()

    @staticmethod
    def _detect_device() -> str:
        forced = os.getenv("XTTS_DEVICE")
        if forced:
            return forced
        if torch.backends.mps.is_available():
            return "mps"
        return "cpu"

    @property
    def device(self) -> str:
        return self._device

    def status(self) -> dict:
        return {
            "device": self._device,
            "model_loaded": self._model is not None,
            "mps_available": bool(torch.backends.mps.is_available()),
            "model_name": MODEL_NAME,
        }

    def load_model(self) -> None:
        if self._model is None:
            with self._lock:
                if self._model is None:
                    self._model = TTS(MODEL_NAME)
                    self._model.to(self._device)

    def synthesize(self, text: str, output_path: str) -> None:
        self.load_model()
        assert self._model is not None
        with self._lock:
            self._model.tts_to_file(
                text=text,
                file_path=output_path,
            )


manager = TTSManager()

app = FastAPI(title="Local TTS Demo")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
app.mount("/generated", StaticFiles(directory=str(GENERATED_DIR)), name="generated")


@app.get("/", response_class=HTMLResponse)
def index() -> HTMLResponse:
    html = (STATIC_DIR / "index.html").read_text(encoding="utf-8")
    return HTMLResponse(html)


@app.get("/api/health")
def health() -> JSONResponse:
    return JSONResponse(manager.status())


@app.post("/api/generate")
async def generate(
    text: str = Form(...),
) -> JSONResponse:
    clean_text = text.strip()
    if not clean_text:
        raise HTTPException(status_code=400, detail="Text cannot be empty.")

    request_id = str(uuid.uuid4())
    output_path = GENERATED_DIR / f"{request_id}.wav"

    started = time.time()
    try:
        manager.synthesize(
            text=clean_text,
            output_path=str(output_path),
        )
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=f"TTS generation failed: {exc}") from exc

    elapsed = time.time() - started
    return JSONResponse(
        {
            "ok": True,
            "device": manager.device,
            "elapsed_seconds": round(elapsed, 2),
            "audio_url": f"/api/download/{output_path.name}",
        }
    )


@app.api_route("/api/download/{filename}", methods=["GET", "HEAD"])
def download(filename: str) -> FileResponse:
    target = GENERATED_DIR / filename
    if not target.exists():
        raise HTTPException(status_code=404, detail="File not found.")
    return FileResponse(path=str(target), filename=filename, media_type="audio/wav")
