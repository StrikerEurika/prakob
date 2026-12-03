"""Layer 2 Web API: FastAPI service connecting the Khmer spelling engine and TTS."""

from __future__ import annotations

import os
import re
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from prakob.engine import spell_text
from prakob.tables import EXAMPLE_WORDS
from prakob.tts import (
    DEFAULT_VOICE,
    SUPPORTED_VOICES,
    TTSBackendName,
    get_backend_capabilities,
    synthesize_speech,
)

PACKAGE_DIR = Path(__file__).resolve().parent
STATIC_DIR = PACKAGE_DIR / "static"
DEFAULT_CACHE_DIR = Path(os.getenv("PRAKOB_CACHE_DIR", "audio_cache")).resolve()

_SAFE_AUDIO_FILENAME_RE = re.compile(r"^[a-f0-9]{16}\.(mp3|wav)$")


class SpellRequest(BaseModel):
    """Request body for POST /api/spell."""

    text: str = Field(..., min_length=1, max_length=500, description="Khmer word or phrase")
    tts_backend: TTSBackendName = Field(
        default="auto",
        description="TTS backend to use: auto, edge, azure, mms, or none",
    )
    voice: str = Field(
        default=DEFAULT_VOICE,
        description="Voice identifier (e.g., km-KH-SreymomNeural)",
    )
    rate: str = Field(
        default="-15%",
        pattern=r"^[+-]?\d{1,2}%$",
        description="Speaking rate adjustment for prosody (e.g., -15%)",
    )
    include_audio: bool = Field(
        default=True,
        description="Whether to synthesize audio via Layer 3 TTS",
    )


def create_app(cache_dir: Path | None = None) -> FastAPI:
    """Create and configure the FastAPI application."""
    resolved_cache_dir = (cache_dir or DEFAULT_CACHE_DIR).resolve()

    app = FastAPI(
        title="Prakob (ប្រកប) • Khmer Spelling Engine API",
        version="0.1.0",
        description="Rule-based Khmer syllable decomposition and TTS spelling template pipeline.",
    )

    if STATIC_DIR.exists():
        app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

    @app.get("/", response_class=HTMLResponse)
    async def index() -> FileResponse:
        index_path = STATIC_DIR / "index.html"
        if not index_path.exists():
            raise HTTPException(status_code=404, detail="Frontend UI not found")
        return FileResponse(index_path)

    @app.get("/api/health")
    async def health() -> dict[str, object]:
        return {
            "status": "ok",
            "backends": get_backend_capabilities(),
            "voices": SUPPORTED_VOICES,
        }

    @app.get("/api/examples")
    async def examples() -> dict[str, object]:
        return {"examples": EXAMPLE_WORDS}

    @app.post("/api/spell")
    async def spell(req: SpellRequest) -> dict[str, object]:
        result = spell_text(req.text, voice=req.voice, rate=req.rate)
        if not result["syllables"]:
            raise HTTPException(
                status_code=422,
                detail="No Khmer characters detected. Please enter Khmer Unicode text.",
            )

        audio_url: str | None = None
        tts_backend_used = "none"
        cached = False
        warning: str | None = None

        if req.include_audio and req.tts_backend != "none":
            tts_res = await synthesize_speech(
                tts_text=str(result["full_tts_text"]),
                ssml=str(result["ssml"]),
                cache_dir=resolved_cache_dir,
                backend=req.tts_backend,
                voice=req.voice,
                rate=req.rate,
            )
            tts_backend_used = tts_res.backend_used
            cached = tts_res.cached
            warning = tts_res.warning
            if tts_res.audio_filename:
                audio_url = f"/audio/cache/{tts_res.audio_filename}"

        return {
            **result,
            "audio_url": audio_url,
            "tts_backend_used": tts_backend_used,
            "audio_cached": cached,
            "warning": warning,
        }

    @app.get("/audio/cache/{filename}")
    async def get_cached_audio(filename: str) -> FileResponse:
        if not _SAFE_AUDIO_FILENAME_RE.match(filename):
            raise HTTPException(status_code=400, detail="Invalid audio filename")
        target = (resolved_cache_dir / filename).resolve()
        if target.parent != resolved_cache_dir or not target.exists():
            raise HTTPException(status_code=404, detail="Audio clip not found")
        media_type = "audio/wav" if filename.endswith(".wav") else "audio/mpeg"
        return FileResponse(target, media_type=media_type)

    return app


app = create_app()
