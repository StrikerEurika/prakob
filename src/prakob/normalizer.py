"""Step 1a: Khmer Unicode cleaning and canonical reordering (L2/22-290 rules)."""

from __future__ import annotations

import re
import unicodedata

from prakob.tables import (
    COENG,
    DIACRITIC_CHARS,
    INVISIBLE_ARTIFACTS,
    SHIFTER_CHARS,
    is_base_consonant,
    is_dependent_vowel,
    is_vowel_or_sign_vowel,
)

# Split compound vowels that users sometimes type as two separate code points
_SPLIT_VOWEL_REPLACEMENTS: tuple[tuple[str, str], ...] = (
    ("\u17C1\u17B6", "\u17C4"),  # េ + ា -> ោ
    ("\u17B6\u17C1", "\u17C4"),  # ា + េ -> ោ
    ("\u17C1\u17B8", "\u17BE"),  # េ + ី -> ើ
    ("\u17B8\u17C1", "\u17BE"),  # ី + េ -> ើ
)

# Collapse accidentally repeated identical dependent vowels (e.g. កាាាាត់ -> កាត់)
_REPEATED_VOWEL_RE = re.compile(r"([\u17B6-\u17C5])\1+")


def _cluster_mark_priority(token: str) -> int:
    """Return canonical L2/22-290 sort priority for marks attached to a base consonant."""
    if token.startswith(COENG):
        return 1
    if token in SHIFTER_CHARS:
        return 2
    if len(token) == 1 and is_dependent_vowel(token):
        return 3
    if token in ("\u17C6", "\u17C7"):  # ំ, ះ
        return 4
    if token in DIACRITIC_CHARS:
        return 5
    return 6


def _reorder_consonant_clusters(text: str) -> str:
    """Reorder marks after each base consonant into canonical Unicode L2/22-290 order.

    Fixes visually identical but mis-typed sequences such as:
    - ខែ្មរ (ខ + ែ + ្ + ម + រ) -> ខ្មែរ (ខ + ្ + ម + ែ + រ)
    - មែ៉ (ម + ែ + ៉) -> ម៉ែ (ម + ៉ + ែ)
    """
    out: list[str] = []
    n = len(text)
    i = 0

    while i < n:
        ch = text[i]
        if not is_base_consonant(ch):
            out.append(ch)
            i += 1
            continue

        out.append(ch)
        i += 1

        # Collect marks belonging to this base consonant up to the next base consonant
        # or non-mark character. Note: Coeng + Consonant is treated as a single atomic token.
        tokens: list[str] = []
        while i < n:
            cur = text[i]
            if cur == COENG and i + 1 < n and is_base_consonant(text[i + 1]):
                tokens.append(text[i : i + 2])
                i += 2
            elif (
                is_vowel_or_sign_vowel(cur)
                or cur in SHIFTER_CHARS
                or cur in DIACRITIC_CHARS
            ):
                tokens.append(cur)
                i += 1
            else:
                break

        if len(tokens) > 1:
            tokens.sort(key=_cluster_mark_priority)
        out.extend(tokens)

    return "".join(out)


def normalize_khmer(text: str) -> str:
    """Clean and canonically normalize raw Khmer Unicode text.

    Steps:
    1. Apply Unicode NFC normalization.
    2. Strip invisible zero-width formatting artifacts (U+200B, U+200C, U+200D, U+FEFF).
    3. Reorder mis-typed cluster marks into canonical order (e.g., ខែ្មរ -> ខ្មែរ).
    4. Merge split compound vowels (e.g., េ + ា -> ោ).
    5. Collapse repeated identical dependent vowels (e.g., កាាា -> កា).
    """
    cleaned = unicodedata.normalize("NFC", text)
    cleaned = "".join(ch for ch in cleaned if ch not in INVISIBLE_ARTIFACTS)
    cleaned = _reorder_consonant_clusters(cleaned)

    for src, dst in _SPLIT_VOWEL_REPLACEMENTS:
        cleaned = cleaned.replace(src, dst)

    cleaned = _REPEATED_VOWEL_RE.sub(r"\1", cleaned)
    return cleaned
