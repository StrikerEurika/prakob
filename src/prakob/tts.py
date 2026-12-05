"""Layer 3: Pluggable pre-trained Khmer Text-to-Speech (TTS) backends."""

from __future__ import annotations

import hashlib
import importlib.util
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Literal, Protocol, runtime_checkable

from prakob.engine import format_tts_letter_names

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


@runtime_checkable
class TTSBackend(Protocol):
    """Protocol for pluggable Khmer TTS backends (built-in or BYOM)."""

    name: str
    extension: str
    content_type: str

    def is_available(self) -> bool: ...

    def synthesize(
        self,
        *,
        tts_text: str,
        ssml: str,
        voice: str,
        rate: str,
        out_path: Path,
    ) -> None: ...


_BACKENDS: dict[str, type[TTSBackend]] = {}


def register_backend(name: str, backend_cls: type[TTSBackend]) -> None:
    """Register a custom TTS backend under *name* (e.g. a BYOM Khmer model)."""
    if not name or name == "auto" or name == "none":
        raise ValueError("backend name must be a non-empty, non-reserved name")
    _BACKENDS[name] = backend_cls


def get_registered_backends() -> dict[str, type[TTSBackend]]:
    return dict(_BACKENDS)


def _cache_key(text: str, ssml: str, backend: str, voice: str, rate: str) -> str:
    payload = f"v3|{backend}|{voice}|{rate}|{ssml or text}".encode("utf-8")
    return hashlib.sha256(payload).hexdigest()[:16]


def format_edge_paused_text(tts_text: str) -> str:
    """Convert template punctuation (`,` and `;`) into breaks Edge Khmer voices obey.

    Microsoft's km-KH neural voices treat ASCII `,` and `;` between clauses as near-zero
    pauses, causing the entire spelling script to run together in one breath.
    Using `, ` after the opening token produces a ~200 ms breath pause, while `\\n`
    before each partial blend and between stages triggers an explicit phrase break.
    """
    stages = [part.strip() for part in tts_text.split(";") if part.strip()]
    lines: list[str] = []

    for stage in stages:
        if "," in stage:
            prefix, blend = stage.split(",", 1)
            tokens = prefix.strip().split(" ", 1)
            if len(tokens) == 2:
                prefix_fmt = f"{tokens[0]}, {tokens[1]}"
            else:
                prefix_fmt = prefix.strip()
            lines.append(f"{prefix_fmt}\n{blend.strip()}")
        elif stage.startswith("អានថា "):
            _, target = stage.split(" ", 1)
            lines.append(f"អានថា, {target.strip()}")
        else:
            lines.append(stage)

    return "\n".join(lines)


def _mp3_frame_length(header: bytes) -> int | None:
    """Compute MPEG-1/2/2.5 Layer III frame byte length from a 4-byte header."""
    if len(header) < 4 or header[0] != 0xFF or (header[1] & 0xE0) != 0xE0:
        return None
    ver_id = (header[1] >> 3) & 0x03
    layer = (header[1] >> 1) & 0x03
    br_idx = (header[2] >> 4) & 0x0F
    sr_idx = (header[2] >> 2) & 0x03
    pad = (header[2] >> 1) & 0x01

    if ver_id == 1 or layer != 1 or br_idx in (0, 15) or sr_idx == 3:
        return None

    # Bitrate table (kbps) for Layer III: MPEG-1 vs MPEG-2/2.5
    if ver_id == 3:  # MPEG-1
        bitrates = (0, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320, 0)
        sample_rates = (44100, 48000, 32000)
        coeff = 144
    else:  # MPEG-2 or MPEG-2.5
        bitrates = (0, 8, 16, 24, 32, 40, 48, 56, 64, 80, 96, 112, 128, 144, 160, 0)
        sample_rates = (22050, 24000, 16000) if ver_id == 2 else (11025, 12000, 8000)
        coeff = 72

    bitrate = bitrates[br_idx] * 1000
    samplerate = sample_rates[sr_idx]
    return (coeff * bitrate) // samplerate + pad


def compact_edge_silence_frames(mp3_bytes: bytes, *, max_identical_run: int = 6) -> bytes:
    """Trim excess identical silent padding frames emitted by Edge sentence breaks.

    Edge TTS inserts ~1.1 s of silence at each newline break, much of which consists
    of 18-33 identical comfort-noise MP3 frames. Capping runs of identical frames to
    `max_identical_run` (default 6 frames ~ 144 ms) keeps crisp ~500 ms pauses while
    preserving trailing bit-reservoir frames for the next spoken syllable.
    """
    frames: list[bytes] = []
    pos = 0
    n = len(mp3_bytes)
    while pos + 4 <= n:
        flen = _mp3_frame_length(mp3_bytes[pos : pos + 4])
        if flen is None or pos + flen > n:
            return mp3_bytes  # Unknown framing; return original untouched
        frames.append(mp3_bytes[pos : pos + flen])
        pos += flen

    if pos != n or not frames:
        return mp3_bytes

    compacted: list[bytes] = []
    prev_frame: bytes | None = None
    run_len = 0
    for frame in frames:
        if frame == prev_frame:
            run_len += 1
        else:
            prev_frame = frame
            run_len = 1
        if run_len <= max_identical_run:
            compacted.append(frame)

    return b"".join(compacted)


async def _synthesize_edge(
    text: str, *, voice: str, rate: str, out_path: Path
) -> None:
    import edge_tts

    edge_voice = voice if voice.startswith("km-KH-") else DEFAULT_VOICE
    spoken_text = format_tts_letter_names(text)
    paused_text = format_edge_paused_text(spoken_text)
    communicate = edge_tts.Communicate(text=paused_text, voice=edge_voice, rate=rate)
    audio_buf = bytearray()
    async for chunk in communicate.stream():
        if chunk["type"] == "audio":
            audio_buf.extend(chunk["data"])
    compacted = compact_edge_silence_frames(bytes(audio_buf))
    out_path.write_bytes(compacted)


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

    spoken_text = format_tts_letter_names(text)
    output = _MMS_PIPELINE(spoken_text)
    audio = output["audio"]
    if hasattr(audio, "squeeze"):
        audio = audio.squeeze()
    wavfile.write(str(out_path), rate=int(output["sampling_rate"]), data=audio)


class _EdgeBackend:
    name = "edge"
    extension = "mp3"
    content_type = "audio/mpeg"

    def is_available(self) -> bool:
        return _module_installed("edge_tts")

    async def synthesize(self, *, tts_text, ssml, voice, rate, out_path):
        await _synthesize_edge(tts_text, voice=voice, rate=rate, out_path=out_path)


class _AzureBackend:
    name = "azure"
    extension = "mp3"
    content_type = "audio/mpeg"

    def is_available(self) -> bool:
        return bool(os.getenv("AZURE_SPEECH_KEY") and os.getenv("AZURE_SPEECH_REGION")) and _module_installed(
            "azure.cognitiveservices.speech"
        )

    def synthesize(self, *, tts_text, ssml, voice, rate, out_path):
        _synthesize_azure(ssml, out_path=out_path)


class _MMSBackend:
    name = "mms"
    extension = "wav"
    content_type = "audio/wav"

    def is_available(self) -> bool:
        return _module_installed("transformers") and _module_installed("torch")

    def synthesize(self, *, tts_text, ssml, voice, rate, out_path):
        _synthesize_mms(tts_text, out_path=out_path)


for _cls in (_EdgeBackend, _AzureBackend, _MMSBackend):
    register_backend(_cls.name, _cls)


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
            available = [n for n, cls in _BACKENDS.items() if cls().is_available()]
            candidates = [b for b in ("azure", "edge", "mms") if b in available]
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
        backend_cls = _BACKENDS.get(chosen)
        if backend_cls is None:
            # Allow unknown names only if a backend was registered under them; otherwise skip
            errors.append(f"{chosen}: unknown backend")
            continue
        instance = backend_cls()
        ext = instance.extension.lstrip(".")
        content_type = instance.content_type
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
            if not instance.is_available():
                raise RuntimeError(f"{chosen} is not available")
            res = instance.synthesize(
                tts_text=tts_text, ssml=ssml, voice=voice, rate=rate, out_path=out_path
            )
            import asyncio

            if asyncio.iscoroutine(res):
                await res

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
