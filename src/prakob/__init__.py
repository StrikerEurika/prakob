"""Prakob (ប្រកប): Rule-based Khmer syllable decomposition & TTS spelling pipeline."""

from prakob.engine import spell_text, spell_word
from prakob.normalizer import normalize_khmer
from prakob.parser import parse_syllables

__all__ = [
    "normalize_khmer",
    "parse_syllables",
    "spell_word",
    "spell_text",
]
