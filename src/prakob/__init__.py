"""Prakob (ប្រកប): Rule-based Khmer syllable decomposition & TTS spelling pipeline."""

from prakob.engine import (
    SpellingStep,
    SyllableSpelling,
    WordSpelling,
    build_ssml,
    build_syllable_spelling,
    format_tts_letter_names,
    spell_text,
    spell_word,
)
from prakob.normalizer import normalize_khmer
from prakob.tts import TTSBackend, register_backend, get_registered_backends

__version__ = "0.1.1"

__all__ = [
    "__version__",
    "normalize_khmer",
    "parse_syllables",
    "SyllableSlots",
    "spell_word",
    "spell_text",
    "build_syllable_spelling",
    "SyllableSpelling",
    "WordSpelling",
    "SpellingStep",
    "build_ssml",
    "format_tts_letter_names",
    "TTSBackend",
    "register_backend",
    "get_registered_backends",
]
