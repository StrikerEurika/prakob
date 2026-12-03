"""Tests for Steps 1b, 2, 3, and 4: Parsing, lookup mapping, templates, and SSML."""

import pytest

from prakob.engine import build_ssml, format_tts_letter_names, spell_text, spell_word
from prakob.parser import parse_syllables


@pytest.mark.parametrize(
    ("word", "expected_syllables"),
    [
        ("សាលា", ["សា", "លា"]),
        ("សាលារៀន", ["សា", "លា", "រៀន"]),
        ("ស្រី", ["ស្រី"]),
        ("ផ្ទះ", ["ផ្ទះ"]),
        ("ផ្ទះបង", ["ផ្ទះ", "បង"]),
        ("កំពង់សោម", ["កំ", "ពង់", "សោម"]),
        ("ប្រទេស", ["ប្រ", "ទេស"]),
        ("រទេះ", ["រ", "ទេះ"]),
        ("ទាំង", ["ទាំង"]),
    ],
)
def test_syllable_segmentation_and_lookahead(word: str, expected_syllables: list[str]):
    slots = parse_syllables(word)
    assert [s.raw for s in slots] == expected_syllables


def test_priority_one_combined_vowel_matched_before_single():
    slots = parse_syllables("កោះ")
    assert len(slots) == 1
    assert slots[0].initial == "ក"
    assert slots[0].vowel == "ោះ"
    assert slots[0].final is None


def test_invisible_coeng_detected_and_labeled():
    slots = parse_syllables("ស្រី")
    assert len(slots) == 1
    s = slots[0]
    assert s.initial == "ស"
    assert s.subscript == "រ"
    assert s.vowel == "ី"
    assert any(cp.codepoint == "U+17D2" and cp.invisible for cp in s.codepoints)


@pytest.mark.parametrize(
    ("word", "expected_template"),
    [
        ("សា", "ស ដាក់ស្រៈ អា, សា"),
        ("ស្រី", "ស ជើង រ, ស្រ; ដាក់ស្រៈ អី, ស្រី"),
        ("បាន", "ប ដាក់ស្រៈ អា, បា; ប្រកបនឹង ន, បាន"),
        ("បង", "ប ប្រកបនឹង ង, បង"),
        ("សាលា", "ស ដាក់ស្រៈ អា, សា; ល ដាក់ស្រៈ អា, លា; អានថា សាលា"),
        (
            "សាលារៀន",
            "ស ដាក់ស្រៈ អា, សា; ល ដាក់ស្រៈ អា, លា; រ ដាក់ស្រៈ អៀ, រៀ; ប្រកបនឹង ន, រៀន; អានថា សាលារៀន",
        ),
        ("កោះ", "ក ដាក់ស្រៈ អោះ, កោះ"),
        ("កាត់", "ក ដាក់ស្រៈ អា, កា; ប្រកបនឹង ត, កាត; ដាក់បន្តក់, កាត់"),
        ("ផ្ទះ", "ផ ជើង ទ, ផ្ទ; ដាក់ស្រៈ អះ, ផ្ទះ"),
        ("ម៉ែ", "ម ដាក់ធ្មេញកណ្ដុរ, ម៉; ដាក់ស្រៈ អែ, ម៉ែ"),
        ("ស៊ុប", "ស ដាក់ត្រីស័ព្ទ, ស៊; ដាក់ស្រៈ អុ, ស៊ុ; ប្រកបនឹង ប, ស៊ុប"),
    ],
)
def test_worked_examples_match_chapter3_templates(word: str, expected_template: str):
    res = spell_word(word)
    assert res.full_tts_text == expected_template


def test_samyok_sannya_and_final_subscript_words():
    sak = spell_word("ស័ក")
    assert sak.syllables[0].slots.final == "ក"
    assert sak.syllables[0].slots.diacritic == "័"
    assert "ដាក់សំយោគសញ្ញា" in sak.full_tts_text
    assert "ប្រកបនឹង ក, ស័ក" in sak.full_tts_text

    peak = spell_word("ពាក្យ")
    assert peak.syllables[0].slots.final == "ក"
    assert peak.syllables[0].slots.final_subscript == "យ"
    assert "ប្រកបនឹង ក ជើង យ, ពាក្យ" in peak.full_tts_text


def test_independent_vowel_word():
    res = spell_word("ឯង")
    assert len(res.syllables) == 1
    assert res.syllables[0].slots.is_independent_vowel is True
    assert res.full_tts_text == "ឯ ប្រកបនឹង ង, ឯង"


def test_ssml_generation_contains_voice_prosody_and_breaks():
    res = spell_text("សាលា", voice="km-KH-SreymomNeural", rate="-15%")
    ssml = res["ssml"]
    assert '<speak version="1.0"' in ssml
    assert 'name="km-KH-SreymomNeural"' in ssml
    assert 'rate="-15%"' in ssml
    assert '<break time="250ms"/>' in ssml
    assert '<break time="450ms"/>' in ssml
    assert "អានថា" in ssml


def test_build_ssml_escapes_attributes():
    ssml = build_ssml("ស ដាក់ស្រៈ អា, សា", voice='test"voice', rate="-10%")
    assert 'name="test&quot;voice"' in ssml


def test_format_tts_letter_names_rewrites_individual_letters_not_target_words():
    raw = "ស ដាក់ស្រៈ អា, សា; រ ដាក់ស្រៈ អៀ, រៀ; ប្រកបនឹង ន, រៀន; អានថា សាលារៀន"
    spoken = format_tts_letter_names(raw)
    assert spoken == (
        "សរ ដាក់ស្រៈ អា, សា; ររ ដាក់ស្រៈ អៀរ, រៀ; ប្រកបនឹង នរ, រៀន; អានថា សាលារៀន"
    )
    ssml = build_ssml(raw)
    assert "សរ" in ssml
    assert "នរ" in ssml
    assert "អៀរ" in ssml
    assert "អានថា" in ssml
    assert "សាលារៀន" in ssml


def test_format_tts_letter_names_handles_clusters_bare_consonants_and_rare_letters():
    assert format_tts_letter_names("រ; ទ ដាក់ស្រៈ អេះ, ទេះ; អានថា រទេះ") == (
        "ររ; ទរ ដាក់ស្រៈ អេះ, ទេះ; អានថា រទេះ"
    )
    assert format_tts_letter_names("ផ ជើង ទ, ផ្ទ; ដាក់ស្រៈ អះ, ផ្ទះ") == (
        "ផរ ជើង ទរ, ផ្ទរ; ដាក់ស្រៈ អះ, ផ្ទះ"
    )
    # Coeng-Ro partials (ស្រ) already speak as open /srɑː/ and must not double-append រ
    assert format_tts_letter_names("ស ជើង រ, ស្រ; ដាក់ស្រៈ អី, ស្រី") == (
        "សរ ជើង ររ, ស្រ; ដាក់ស្រៈ អី, ស្រី"
    )
    # Rare retroflex consonants and independent vowels map to audible letter names
    assert format_tts_letter_names("ឋ ដាក់ស្រៈ អា, ឋា; ឍ ដាក់ស្រៈ អា, ឍា") == (
        "ថរ ដាក់ស្រៈ អា, ឋា; ធរ ដាក់ស្រៈ អា, ឍា"
    )
    assert format_tts_letter_names("ឪ") == "ឪវ"
