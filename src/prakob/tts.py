"""Layer 3: Pluggable pre-trained Khmer Text-to-Speech (TTS) backends."""

from __future__ import annotations

import hashlib
import importlib.util
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

TTSBackendName = Literal["auto", "edge", "azure", "mms", "none"]

DEFAULT_VOICE = "km-KH-SreymomNeural"
SUPPORTED_VOICES: dict[str, str] = {
    "km-KH-SreymomNeural": "Sreymom (Female · Neural)",
    "km-KH-PisethNeural": "Piseth (Male · Neural)",
    "facebook/mms-tts-khm": "Meta MMS Khmer (Local VITS)",
}


@dataclass(slots=True)
class TTSResult:
    """Result from attempting audio synthesis."""

    backend_used: str
    audio_path: Path | None
    audio_filename: str | None
    content_type: str | None
    cached: bool = False
    warning: str | None = None


def _module_installed(name: str) -> bool:
    return importlib.util.find_spec(name) is not None


def get_backend_capabilities() -> dict[str, bool]:
    """Report which TTS backends are configured/installed in the current environment."""
    azure_configured = bool(
        os.getenv("AZURE_SPEECH_KEY") and os.getenv("AZURE_SPEECH_REGION")
    )
    return {
        "edge": _module_installed("edge_tts"),
        "azure": azure_configured and _module_installed("azure.cognitiveservices.speech"),
        "mms": _module_installed("transformers") and _module_installed("torch"),
    }


def _cache_key(text: str, ssml: str, backend: str, voice: str, rate: str) -> str:
    payload = f"{backend}|{voice}|{rate}|{ssml or text}".encode("utf-8")
    return hashlib.sha256(payload).hexdigest()[:16]


async def _synthesize_edge(
    text: str, *, voice: str, rate: str, out_path: Path
) -> None:
    import edge_tts

    edge_voice = voice if voice.startswith("km-KH-") else DEFAULT_VOICE
    communicate = edge_tts.Communicate(text=text, voice=edge_voice, rate=rate)
    await communicate.save(str(out_path))


def _synthesize_azure(ssml: str, *, out_path: Path) -> None:
    import azure.cognitiveservices.speech as speechsdk

    key = os.environ["AZURE_SPEECH_KEY"]
    region = os.environ["AZURE_SPEECH_REGION"]
    speech_config = speechsdk.SpeechConfig(subscription=key, region=region)
    speech_config.set_speech_synthesis_output_format(
        speechsdk.SpeechSynthesisOutputFormat.Audio16Khz32KBitRateMonoMp3
    )
    audio_config = speechsdk.audio.AudioOutputConfig(filename=str(out_path))
    synthesizer = speechsdk.SpeechSynthesizer(
        speech_config=speech_config, audio_config=audio_config
    )
    result = synthesizer.speak_ssml_async(ssml).get()
    if result.reason != speechsdk.ResultReason.SynthesizingAudioCompleted:
        details = getattr(result, "cancellation_details", None)
        reason = getattr(details, "error_details", None) or str(result.reason)
        raise RuntimeError(f"Azure TTS synthesis failed: {reason}")


_MMS_PIPELINE = None


def _synthesize_mms(text: str, *, out_path: Path) -> None:
    global _MMS_PIPELINE
    import scipy.io.wavfile as wavfile
    from transformers import pipeline

    if _MMS_PIPELINE is None:
        _MMS_PIPELINE = pipeline("text-to-speech", model="facebook/mms-tts-khm")

    output = _MMS_PIPELINE(text)
    audio = output["audio"]
    if hasattr(audio, "squeeze"):
        audio = audio.squeeze()
    wavfile.write(str(out_path), rate=int(output["sampling_rate"]), data=audio)


async def synthesize_speech(
    *,
    tts_text: str,
    ssml: str,
    cache_dir: Path,
    backend: TTSBackendName = "auto",
    voice: str = DEFAULT_VOICE,
    rate: str = "-15%",
) -> TTSResult:
    """Synthesize Khmer spelling audio using the chosen (or auto-selected) backend."""
    if not tts_text.strip() or backend == "none":
        return TTSResult(
            backend_used="none",
            audio_path=None,
            audio_filename=None,
            content_type=None,
        )

    cache_dir.mkdir(parents=True, exist_ok=True)
    caps = get_backend_capabilities()

    candidates: list[str]
    if backend == "auto":
        if voice == "facebook/mms-tts-khm" and caps["mms"]:
            candidates = ["mms", "edge"]
        else:
            candidates = [b for b in ("azure", "edge", "mms") if caps.get(b)]
    else:
        candidates = [backend]

    if not candidates:
        return TTSResult(
            backend_used="none",
            audio_path=None,
            audio_filename=None,
            content_type=None,
            warning="No TTS backend is installed or configured; returning text template and SSML only.",
        )

    errors: list[str] = []
    for chosen in candidates:
        ext = "wav" if chosen == "mms" else "mp3"
        content_type = "audio/wav" if ext == "wav" else "audio/mpeg"
        key = _cache_key(tts_text, ssml, chosen, voice, rate)
        filename = f"{key}.{ext}"
        out_path = cache_dir / filename

        if out_path.exists() and out_path.stat().st_size > 0:
            return TTSResult(
                backend_used=chosen,
                audio_path=out_path,
                audio_filename=filename,
                content_type=content_type,
                cached=True,
            )

        try:
            if chosen == "edge":
                if not caps["edge"]:
                    raise RuntimeError("edge-tts is not installed")
                await _synthesize_edge(tts_text, voice=voice, rate=rate, out_path=out_path)
            elif chosen == "azure":
                if not caps["azure"]:
                    raise RuntimeError("AZURE_SPEECH_KEY / AZURE_SPEECH_REGION not configured")
                _synthesize_azure(ssml, out_path=out_path)
            elif chosen == "mms":
                if not caps["mms"]:
                    raise RuntimeError("transformers/torch/scipy not installed (install prakob[mms])")
                _synthesize_mms(tts_text, out_path=out_path)
            else:
                raise RuntimeError(f"Unknown TTS backend: {chosen}")

            if out_path.exists() and out_path.stat().st_size > 0:
                return TTSResult(
                    backend_used=chosen,
                    audio_path=out_path,
                    audio_filename=filename,
                    content_type=content_type,
                    cached=False,
                )
            raise RuntimeError(f"{chosen} produced an empty audio file")
        except Exception as exc:
            if out_path.exists():
                out_path.unlink(missing_ok=True)
            errors.append(f"{chosen}: {exc}")

    return TTSResult(
        backend_used="none",
        audio_path=None,
        audio_filename=None,
        content_type=None,
        warning="TTS audio unavailable (" + "; ".join(errors) + "). Text template & SSML are ready.",
    )
