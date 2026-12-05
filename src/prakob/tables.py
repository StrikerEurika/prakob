"""Unicode constants and Khmer lookup tables for the Prakob spelling engine."""

from __future__ import annotations

from typing import Final

# Core Khmer Unicode code point ranges / characters (U+1780..U+17FF)
COENG: Final[str] = "\u17D2"    # Invisible virama-class subscript sign (្)
ROBAT: Final[str] = "\u17CC"    # Diacritic mark (៌)
BANTOC: Final[str] = "\u17CB"   # Diacritic mark (់)
SAMYOK_SANNYA: Final[str] = "\u17D0"    # Diacritic mark (័)

INVISIBLE_ARTIFACTS: Final[frozenset[str]] = frozenset(
    {
        "\u200B",  # Zero-Width Space
        "\u200C",  # Zero-Width Non-Joiner
        "\u200D",  # Zero-Width Joiner
        "\uFEFF",  # Byte Order Mark
    }
)

SHIFTER_CHARS: Final[frozenset[str]] = frozenset({"\u17C9", "\u17CA"})
TRAILING_SIGN_VOWELS: Final[frozenset[str]] = frozenset({"\u17C6", "\u17C7"})
DIACRITIC_CHARS: Final[frozenset[str]] = frozenset(
    {
        "\u17CB",  # ់ Bantoc
        "\u17CC",  # ៌ Robat
        "\u17CD",  # ៍ Toandakhiat
        "\u17CE",  # ៏ Kakabat
        "\u17CF",  # ៍ Ahsda
        "\u17D0",  # ័ Samyok Sannya
        "\u17D1",  # ៑ Viriam
        "\u17D3",  # ៓ Bathamasat
    }
)


def is_base_consonant(ch: str) -> bool:
    """Return True if *ch* is a Khmer base consonant (U+1780..U+17A2)."""
    return "\u1780" <= ch <= "\u17A2"


def is_independent_vowel(ch: str) -> bool:
    """Return True if *ch* is a Khmer independent vowel (U+17A5..U+17B3)."""
    return "\u17A5" <= ch <= "\u17B3"


def is_dependent_vowel(ch: str) -> bool:
    """Return True if *ch* is a Khmer dependent vowel (U+17B6..U+17C5)."""
    return "\u17B6" <= ch <= "\u17C5"


def is_vowel_or_sign_vowel(ch: str) -> bool:
    """Return True if *ch* is in U+17B6..U+17C7 (dependent vowel, ំ, or ះ)."""
    return "\u17B6" <= ch <= "\u17C7"


def is_khmer_letter(ch: str) -> bool:
    """Return True if *ch* belongs to the core Khmer block (U+1780..U+17DD)."""
    return "\u1780" <= ch <= "\u17DD"


# Priority 1: Two-character combined vowels (Table 3.1 + extended forms)
# Keys are canonical 2-codepoint strings; values are (spoken_name, template_phrase).
COMBINED_VOWELS: Final[dict[str, tuple[str, str]]] = {
    "\u17BB\u17C6": ("អុំ", "ដាក់ស្រៈ អុំ"),      # ុំ
    "\u17B6\u17C6": ("អាំ", "ដាក់ស្រៈ អាំ"),      # ាំ
    "\u17BB\u17C7": ("អុះ", "ដាក់ស្រៈ អុះ"),     # ុះ
    "\u17C1\u17C7": ("អេះ", "ដាក់ស្រៈ អេះ"),     # េះ
    "\u17C4\u17C7": ("អោះ", "ដាក់ស្រៈ អោះ"),     # ោះ
    "\u17B7\u17C7": ("អិះ", "ដាក់ស្រៈ អិះ"),     # ិះ
    "\u17B9\u17C7": ("អឹះ", "ដាក់ស្រៈ អឹះ"),     # ឹះ
    "\u17BE\u17C7": ("អើះ", "ដាក់ស្រៈ អើះ"),     # ើះ
    "\u17C2\u17C7": ("អែះ", "ដាក់ស្រៈ អែះ"),     # ែះ
}

# Priority 2: Single-character dependent vowels and sign-vowels (Table 3.2)
SINGLE_VOWELS: Final[dict[str, tuple[str, str]]] = {
    "\u17B6": ("អា", "ដាក់ស្រៈ អា"),     # ា
    "\u17B7": ("អិ", "ដាក់ស្រៈ អិ"),     # ិ
    "\u17B8": ("អី", "ដាក់ស្រៈ អី"),     # ី
    "\u17B9": ("អឹ", "ដាក់ស្រៈ អឹ"),     # ឹ
    "\u17BA": ("អឺ", "ដាក់ស្រៈ អឺ"),     # ឺ
    "\u17BB": ("អុ", "ដាក់ស្រៈ អុ"),     # ុ
    "\u17BC": ("អូ", "ដាក់ស្រៈ អូ"),     # ូ
    "\u17BD": ("អួ", "ដាក់ស្រៈ អួ"),     # ួ
    "\u17BE": ("អើ", "ដាក់ស្រៈ អើ"),     # ើ
    "\u17BF": ("អឿ", "ដាក់ស្រៈ អឿ"),    # ឿ
    "\u17C0": ("អៀ", "ដាក់ស្រៈ អៀ"),    # ៀ
    "\u17C1": ("អេ", "ដាក់ស្រៈ អេ"),     # េ
    "\u17C2": ("អែ", "ដាក់ស្រៈ អែ"),     # ែ
    "\u17C3": ("អៃ", "ដាក់ស្រៈ អៃ"),     # ៃ
    "\u17C4": ("អោ", "ដាក់ស្រៈ អោ"),     # ោ
    "\u17C5": ("អៅ", "ដាក់ស្រៈ អៅ"),     # ៅ
    "\u17C6": ("អំ", "ដាក់ស្រៈ អំ"),      # ំ
    "\u17C7": ("អះ", "ដាក់ស្រៈ អះ"),     # ះ
}

# Table 3.3: Register shifters and diacritics
SHIFTER_MAP: Final[dict[str, tuple[str, str]]] = {
    "\u17C9": ("មូសិកទន្ត", "ដាក់ធ្មេញកណ្ដុរ"),  # ៉
    "\u17CA": ("ត្រីស័ព្ទ", "ដាក់ត្រីស័ព្ទ"),       # ៊
}

DIACRITIC_MAP: Final[dict[str, tuple[str, str]]] = {
    "\u17CB": ("បន្តក់", "ដាក់បន្តក់"),              # ់
    "\u17CC": ("របាទ", "ដាក់របាទ"),                 # ៌
    "\u17CD": ("ទណ្ឌឃាត", "ដាក់ទណ្ឌឃាត"),         # ៍
    "\u17CE": ("កាកបាទ", "ដាក់កាកបាទ"),           # ៏
    "\u17CF": ("អស្តា", "ដាក់អស្តា"),               # ័? Note: U+17CF is Ahsda (៏ is U+17CE, ៎ is U+17CE/17CF)
    "\u17D0": ("សំយោគសញ្ញា", "ដាក់សំយោគសញ្ញា"),   # ័
}

# Friendly codepoint names for the Unicode inspector UI
CODEPOINT_LABELS: Final[dict[str, str]] = {
    "\u17C6": "NIKAHIT (ំ)",
    "\u17C7": "REAHMUK (ះ)",
    "\u17C8": "YUUKALEAPINTU (ៈ)",
    "\u17C9": "MUUSIKATOAN (៉)",
    "\u17CA": "TRIISAP (៊)",
    "\u17CB": "BANTOC (់)",
    "\u17CC": "ROBAT (៌)",
    "\u17CD": "TOANDAKHIAT (៍)",
    "\u17CE": "KAKABAT (៎)",
    "\u17CF": "AHSDA (៏)",
    "\u17D0": "SAMYOK SANNYA (័)",
    "\u17D2": "COENG (្ — invisible)",
}

# TTS pronunciation overrides so neural Khmer voices read canonical letter names
# instead of reduced schwa/coda sounds or dropping bare consonants.
# Appending silent final រ (U+179A) forces the full inherent-vowel letter name (/Cɑː/ or /Cɔː/).
CONSONANT_TTS_OVERRIDES: Final[dict[str, str]] = {
    "ឋ": "ថរ",  # ឋ (/thɑː/) is misread as /khɑː/ by neural voices
    "ឍ": "ធរ",  # ឍ (/thɔː/) is misread as /cɔː/ by neural voices
    "ឝ": "សរ",  # Obsolete Sanskrit palatal sibilant
    "ឞ": "សរ",  # Obsolete Sanskrit retroflex sibilant
}

CONSONANT_TTS_NAMES: Final[dict[str, str]] = {
    chr(cp): CONSONANT_TTS_OVERRIDES.get(chr(cp), f"{chr(cp)}រ")
    for cp in range(0x1780, 0x17A3)
}

INDEPENDENT_VOWEL_TTS_NAMES: Final[dict[str, str]] = {
    "\u17A6": "អី",   # ឦ
    "\u17A7": "អុ",   # ឧ
    "\u17A8": "អូ",   # ឩ
    "\u17AA": "ឪវ",   # ឪ
    "\u17B0": "អៃ",   # ឰ
    "\u17B2": "អោ",   # ឲ
    "\u17B3": "អៅ",   # ឳ
}

VOWEL_TTS_NAMES: Final[dict[str, str]] = {
    "អឿ": "អឿរ",
    "អៀ": "អៀរ",
}

# Categorized example words for UI & evaluation
EXAMPLE_WORDS: Final[list[dict[str, str]]] = [
    {"word": "សាលា", "meaning": "School", "category": "Simple CV"},
    {"word": "បាន", "meaning": "Can / Got", "category": "Final Consonant"},
    {"word": "បង", "meaning": "Older sibling", "category": "Inherent Vowel"},
    {"word": "ស្រី", "meaning": "Woman", "category": "Coeng Subscript"},
    {"word": "ផ្ទះ", "meaning": "House", "category": "Coeng + Vowel"},
    {"word": "កោះ", "meaning": "Island", "category": "Combined Vowel"},
    {"word": "កាត់", "meaning": "Cut", "category": "Final + Bantoc"},
    {"word": "ម៉ែ", "meaning": "Mother", "category": "Register Shifter"},
    {"word": "ស៊ុប", "meaning": "Soup", "category": "Shifter + Final"},
    {"word": "សាលារៀន", "meaning": "School", "category": "Multi-Syllable"},
    {"word": "កំពង់សោម", "meaning": "Kampong Som", "category": "Multi-Syllable"},
    {"word": "ប្រទេស", "meaning": "Country", "category": "Coeng + Multi-Syllable"},
]
