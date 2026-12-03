"""Steps 1b & 2: Khmer orthographic syllable segmentation and slot extraction."""

from __future__ import annotations

import unicodedata
from dataclasses import dataclass, field

from prakob.tables import (
    COENG,
    CODEPOINT_LABELS,
    COMBINED_VOWELS,
    DIACRITIC_CHARS,
    SHIFTER_CHARS,
    SINGLE_VOWELS,
    is_base_consonant,
    is_dependent_vowel,
    is_independent_vowel,
    is_vowel_or_sign_vowel,
)


@dataclass(slots=True)
class CodepointInfo:
    """Metadata for a single Unicode code point in a syllable."""

    char: str
    codepoint: str
    name: str
    invisible: bool = False

    def to_dict(self) -> dict[str, object]:
        return {
            "char": self.char,
            "codepoint": self.codepoint,
            "name": self.name,
            "invisible": self.invisible,
        }


@dataclass(slots=True)
class SyllableSlots:
    """Linguistic slots extracted from a single Khmer syllable."""

    raw: str
    initial: str
    shifter: str | None = None
    subscript: str | None = None
    extra_subscripts: list[str] = field(default_factory=list)
    vowel: str | None = None
    final: str | None = None
    final_subscript: str | None = None
    diacritic: str | None = None
    is_independent_vowel: bool = False
    codepoints: list[CodepointInfo] = field(default_factory=list)

    def to_dict(self) -> dict[str, object]:
        return {
            "raw": self.raw,
            "initial": self.initial,
            "shifter": self.shifter,
            "subscript": self.subscript,
            "extra_subscripts": self.extra_subscripts,
            "vowel": self.vowel,
            "final": self.final,
            "final_subscript": self.final_subscript,
            "diacritic": self.diacritic,
            "is_independent_vowel": self.is_independent_vowel,
            "codepoints": [cp.to_dict() for cp in self.codepoints],
        }


def inspect_codepoints(text: str) -> list[CodepointInfo]:
    """Return human-readable codepoint metadata for every character in *text*."""
    infos: list[CodepointInfo] = []
    for ch in text:
        cp = f"U+{ord(ch):04X}"
        label = CODEPOINT_LABELS.get(ch)
        if not label:
            try:
                label = unicodedata.name(ch)
            except ValueError:
                label = cp
        infos.append(
            CodepointInfo(
                char=ch,
                codepoint=cp,
                name=label,
                invisible=(ch == COENG),
            )
        )
    return infos


def _can_take_final_consonant(vowel: str | None) -> bool:
    """Return True if a syllable with *vowel* can attach a trailing consonant.

    In Khmer orthography:
    - Syllables ending in Reahmuk (ះ) or standalone Nikahit (ំ) never take a final consonant.
      For example, in ផ្ទះបង or កំពង់សោម, the consonant after ះ/ំ starts a new syllable.
    - Syllables with ាំ (e.g. ទាំង) or ុំ or standard dependent vowels or inherent vowels
      can take a final consonant.
    """
    if vowel is None:
        return True
    if vowel.endswith("\u17C7"):  # ះ, ោះ, េះ, ុះ, ិះ, ឹះ, ...
        return False
    if vowel == "\u17C6":  # standalone ំ (not ាំ or ុំ)
        return False
    return True


def _is_followed_by_syllable_head_mark(word: str, idx: int) -> bool:
    """Lookahead check at consonant index *idx*: does a vowel, Coeng, or shifter follow?"""
    nxt = word[idx + 1] if idx + 1 < len(word) else ""
    if not nxt:
        return False
    return is_vowel_or_sign_vowel(nxt) or nxt == COENG or nxt in SHIFTER_CHARS


def parse_syllables(word: str) -> list[SyllableSlots]:
    """Segment a normalized Khmer word (no whitespace) into SyllableSlots.

    Uses the Chapter 3 four-slot + lookahead algorithm:
    - Independent vowels form standalone syllables (with optional trailing final/diacritic).
    - Base consonants anchor each syllable, absorbing optional Coeng subscript(s),
      register shifter, Priority-1 two-char combined vowel or Priority-2 single vowel,
      optional pre-final Samyok Sannya (័), and an optional final consonant via the
      one-character lookahead rule.
    """
    syllables: list[SyllableSlots] = []
    n = len(word)
    i = 0

    while i < n:
        ch = word[i]

        # Case A: Independent vowel (e.g., ឥ, ឧ, ឪ, ឯ, ឱ)
        if is_independent_vowel(ch):
            start = i
            i += 1
            final_c: str | None = None
            diacritic: str | None = None

            if i < n and word[i] in DIACRITIC_CHARS:
                diacritic = word[i]
                i += 1
            if i < n and is_base_consonant(word[i]) and not _is_followed_by_syllable_head_mark(word, i):
                final_c = word[i]
                i += 1
                if i < n and word[i] in DIACRITIC_CHARS:
                    diacritic = word[i]
                    i += 1

            raw = word[start:i]
            syllables.append(
                SyllableSlots(
                    raw=raw,
                    initial=ch,
                    final=final_c,
                    diacritic=diacritic,
                    is_independent_vowel=True,
                    codepoints=inspect_codepoints(raw),
                )
            )
            continue

        # Case B: Standard base consonant syllable
        if not is_base_consonant(ch):
            # Non-Khmer or stray character: advance safely without infinite loop
            i += 1
            continue

        start = i
        initial = ch
        i += 1

        subscript: str | None = None
        extra_subscripts: list[str] = []
        shifter: str | None = None
        vowel: str | None = None
        pre_diacritic: str | None = None
        final_c = None
        final_sub: str | None = None
        diacritic = None

        # Collect subscripts (Coeng + consonant)
        while i + 1 < n and word[i] == COENG and is_base_consonant(word[i + 1]):
            sub_c = word[i + 1]
            if subscript is None:
                subscript = sub_c
            else:
                extra_subscripts.append(sub_c)
            i += 2

        # Collect optional register shifter (៉ or ៊)
        if i < n and word[i] in SHIFTER_CHARS:
            shifter = word[i]
            i += 1

        # Collect vowel: Priority 1 (two-char combined) before Priority 2 (single char)
        if i + 1 < n and word[i : i + 2] in COMBINED_VOWELS:
            vowel = word[i : i + 2]
            i += 2
        elif i < n and word[i] in SINGLE_VOWELS:
            vowel = word[i]
            i += 1

        # Collect pre-final diacritic such as Samyok Sannya (័) in ស័ក, or trailing diacritic if no final
        if i < n and word[i] in DIACRITIC_CHARS:
            pre_diacritic = word[i]
            i += 1

        # Lookahead rule for final consonant (only if vowel permits a final consonant)
        if _can_take_final_consonant(vowel) and i < n and is_base_consonant(word[i]):
            if not _is_followed_by_syllable_head_mark(word, i):
                final_c = word[i]
                i += 1
                # Optional trailing diacritic on final consonant (e.g. Bantoc ់ in កាត់)
                if i < n and word[i] in DIACRITIC_CHARS:
                    diacritic = word[i]
                    i += 1
            elif (
                # Special case: final consonant carries a silent/subscript Coeng followed by no vowel
                # e.g. ពាក្យ (ព + ា + ក + ្ + យ) at end of word or before next consonant
                i + 2 < n
                and word[i + 1] == COENG
                and is_base_consonant(word[i + 2])
                and (
                    i + 3 == n
                    or not is_vowel_or_sign_vowel(word[i + 3])
                )
                and vowel is not None
            ):
                # Only treat C + Coeng + C as final cluster if current syllable already has a vowel
                # (so ប្រទេស stays ប្រ + ទេស rather than eating ទ្រ).
                final_c = word[i]
                final_sub = word[i + 2]
                i += 3
                if i < n and word[i] in DIACRITIC_CHARS:
                    diacritic = word[i]
                    i += 1

        # If there was no final consonant, any pre_diacritic is the syllable's diacritic
        if pre_diacritic and not diacritic:
            diacritic = pre_diacritic

        raw = word[start:i]
        syllables.append(
            SyllableSlots(
                raw=raw,
                initial=initial,
                shifter=shifter,
                subscript=subscript,
                extra_subscripts=extra_subscripts,
                vowel=vowel,
                final=final_c,
                final_subscript=final_sub,
                diacritic=diacritic,
                is_independent_vowel=False,
                codepoints=inspect_codepoints(raw),
            )
        )

    return syllables
