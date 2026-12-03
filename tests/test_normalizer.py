"""Tests for Step 1a: Khmer Unicode normalization and canonical reordering."""

from prakob.normalizer import normalize_khmer


def test_strips_zero_width_artifacts():
    raw = "សា\u200bលា\u200cរៀន\ufeff"
    assert normalize_khmer(raw) == "សាលារៀន"


def test_reorders_mistyped_vowel_before_coeng():
    # Non-standard ខ + ែ + ្ + ម + រ -> canonical ខ + ្ + ម + ែ + រ
    non_standard = "ខ\u17C2\u17D2មរ"
    assert normalize_khmer(non_standard) == "ខ្មែរ"


def test_reorders_shifter_before_vowel():
    # ម + ែ + ៉ -> ម + ៉ + ែ
    non_standard = "ម\u17C2\u17C9"
    assert normalize_khmer(non_standard) == "ម៉ែ"


def test_merges_split_compound_vowels():
    # ក + េ + ា + ះ -> កោះ (ក + ោ + ះ)
    split = "ក\u17C1\u17B6\u17C7"
    assert normalize_khmer(split) == "កោះ"


def test_collapses_repeated_dependent_vowels():
    assert normalize_khmer("កាាាាត់") == "កាត់"
