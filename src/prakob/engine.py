"""Steps 3 & 4: Lookup mapping, progressive template assembly, and SSML formatting."""

from __future__ import annotations

import html
import re
from dataclasses import dataclass, field

from prakob.normalizer import normalize_khmer
from prakob.parser import SyllableSlots, parse_syllables
from prakob.tables import (
    COENG,
    COMBINED_VOWELS,
    CONSONANT_TTS_NAMES,
    DIACRITIC_MAP,
    INDEPENDENT_VOWEL_TTS_NAMES,
    SAMYOK_SANNYA,
    SHIFTER_MAP,
    SINGLE_VOWELS,
    VOWEL_TTS_NAMES,
    is_base_consonant,
)

# Split mixed input into Khmer word tokens and non-Khmer separators
_KHMER_WORD_RE = re.compile(r"[\u1780-\u17DD]+")


@dataclass(slots=True)
class SpellingStep:
    """One progressive spoken/visual step inside a syllable."""

    stage: str  # e.g., "cluster", "shifter", "vowel", "final", "diacritic", "inherent"
    spoken_phrase: str
    partial_result: str
    template_fragment: str

    def to_dict(self) -> dict[str, str]:
        return {
            "stage": self.stage,
            "spoken_phrase": self.spoken_phrase,
            "partial_result": self.partial_result,
            "template_fragment": self.template_fragment,
        }


@dataclass(slots=True)
class SyllableSpelling:
    """Complete decomposition + spelling template for one syllable."""

    slots: SyllableSlots
    pattern_id: str
    vowel_spoken_name: str | None
    steps: list[SpellingStep] = field(default_factory=list)
    template_segment: str = ""

    def to_dict(self) -> dict[str, object]:
        return {
            "raw": self.slots.raw,
            "initial": self.slots.initial,
            "shifter": self.slots.shifter,
            "subscript": self.slots.subscript,
            "extra_subscripts": self.slots.extra_subscripts,
            "vowel": self.slots.vowel,
            "vowel_name": self.vowel_spoken_name,
            "final": self.slots.final,
            "final_subscript": self.slots.final_subscript,
            "diacritic": self.slots.diacritic,
            "is_independent_vowel": self.slots.is_independent_vowel,
            "pattern_id": self.pattern_id,
            "steps": [s.to_dict() for s in self.steps],
            "template_segment": self.template_segment,
            "codepoints": [cp.to_dict() for cp in self.slots.codepoints],
        }


@dataclass(slots=True)
class WordSpelling:
    """Complete spelling result for one Khmer word."""

    word: str
    syllables: list[SyllableSpelling]
    full_tts_text: str

    def to_dict(self) -> dict[str, object]:
        return {
            "word": self.word,
            "syllables": [s.to_dict() for s in self.syllables],
            "full_tts_text": self.full_tts_text,
        }


def lookup_vowel(vowel: str | None) -> tuple[str, str] | None:
    """Priority-based vowel lookup (Priority 1 combined vowels before Priority 2 single)."""
    if not vowel:
        return None
    if vowel in COMBINED_VOWELS:
        return COMBINED_VOWELS[vowel]
    if vowel in SINGLE_VOWELS:
        return SINGLE_VOWELS[vowel]
    return None


def _classify_pattern(slots: SyllableSlots, is_multi_syllable: bool) -> str:
    """Assign Chapter 3 pattern ID (P1..P5) for reporting/inspection."""
    if is_multi_syllable:
        return "P5"
    if slots.subscript and slots.vowel and slots.final:
        return "P2+P3"
    if slots.subscript and slots.vowel:
        return "P2"
    if slots.vowel and slots.final:
        return "P3"
    if not slots.vowel and slots.final:
        return "P4"
    if slots.vowel:
        return "P1"
    return "P0"


def build_syllable_spelling(
    slots: SyllableSlots, *, is_multi_syllable: bool = False
) -> SyllableSpelling:
    """Step 3 & 4: Map slots via lookup tables and assemble progressive template segments."""
    if slots.is_independent_vowel:
        steps: list[SpellingStep] = []
        current = slots.initial
        if slots.final:
            partial = current + slots.final
            frag = f"{current} ប្រកបនឹង {slots.final}, {partial}"
            steps.append(
                SpellingStep(
                    stage="final",
                    spoken_phrase=f"ប្រកបនឹង {slots.final}",
                    partial_result=partial,
                    template_fragment=frag,
                )
            )
            current = partial
        else:
            steps.append(
                SpellingStep(
                    stage="independent_vowel",
                    spoken_phrase=f"ស្រៈ {slots.initial}",
                    partial_result=current,
                    template_fragment=current,
                )
            )

        if slots.diacritic and slots.diacritic in DIACRITIC_MAP:
            _, phrase = DIACRITIC_MAP[slots.diacritic]
            current = current + slots.diacritic
            frag = f"{phrase}, {current}"
            steps.append(
                SpellingStep(
                    stage="diacritic",
                    spoken_phrase=phrase,
                    partial_result=current,
                    template_fragment=frag,
                )
            )

        return SyllableSpelling(
            slots=slots,
            pattern_id="P0-IND",
            vowel_spoken_name=None,
            steps=steps,
            template_segment="; ".join(s.template_fragment for s in steps),
        )

    steps = []
    fragments: list[str] = []
    current = slots.initial
    has_head_prefix = False

    # 1. Subscripts (Coeng + Subscript -> "ជើង <C>")
    if slots.subscript:
        all_subs = [slots.subscript, *slots.extra_subscripts]
        sub_phrases = " ".join(f"ជើង {sub}" for sub in all_subs)
        cluster_text = slots.initial + "".join(f"{COENG}{sub}" for sub in all_subs)
        frag = f"{slots.initial} {sub_phrases}, {cluster_text}"
        steps.append(
            SpellingStep(
                stage="cluster",
                spoken_phrase=sub_phrases,
                partial_result=cluster_text,
                template_fragment=frag,
            )
        )
        fragments.append(frag)
        current = cluster_text
        has_head_prefix = True

    # 2. Register shifter (៉ / ៊)
    if slots.shifter and slots.shifter in SHIFTER_MAP:
        _, shifter_phrase = SHIFTER_MAP[slots.shifter]
        next_text = current + slots.shifter
        if has_head_prefix:
            frag = f"{shifter_phrase}, {next_text}"
        else:
            frag = f"{current} {shifter_phrase}, {next_text}"
        steps.append(
            SpellingStep(
                stage="shifter",
                spoken_phrase=shifter_phrase,
                partial_result=next_text,
                template_fragment=frag,
            )
        )
        fragments.append(frag)
        current = next_text
        has_head_prefix = True

    # 3. Vowel (Priority 1 combined vowel -> Priority 2 single vowel)
    vowel_info = lookup_vowel(slots.vowel)
    vowel_spoken_name = vowel_info[0] if vowel_info else None
    if vowel_info and slots.vowel:
        _, vowel_phrase = vowel_info
        next_text = current + slots.vowel
        if has_head_prefix:
            frag = f"{vowel_phrase}, {next_text}"
        else:
            frag = f"{current} {vowel_phrase}, {next_text}"
        steps.append(
            SpellingStep(
                stage="vowel",
                spoken_phrase=vowel_phrase,
                partial_result=next_text,
                template_fragment=frag,
            )
        )
        fragments.append(frag)
        current = next_text
        has_head_prefix = True

    # Pre-final Samyok Sannya (័) as in ស័ក
    has_pre_samyok = slots.diacritic == SAMYOK_SANNYA and slots.final is not None
    if has_pre_samyok and slots.diacritic in DIACRITIC_MAP:
        _, dia_phrase = DIACRITIC_MAP[slots.diacritic]
        next_text = current + slots.diacritic
        frag = f"{dia_phrase}, {next_text}" if has_head_prefix else f"{current} {dia_phrase}, {next_text}"
        steps.append(
            SpellingStep(
                stage="diacritic",
                spoken_phrase=dia_phrase,
                partial_result=next_text,
                template_fragment=frag,
            )
        )
        fragments.append(frag)
        current = next_text
        has_head_prefix = True

    # 4. Final consonant (ប្រកបនឹង <Final>)
    if slots.final:
        final_part = slots.final + (
            f"{COENG}{slots.final_subscript}" if slots.final_subscript else ""
        )
        next_text = current + final_part
        if slots.final_subscript:
            spoken = f"ប្រកបនឹង {slots.final} ជើង {slots.final_subscript}"
        else:
            spoken = f"ប្រកបនឹង {slots.final}"
        if has_head_prefix:
            frag = f"{spoken}, {next_text}"
        else:
            frag = f"{current} {spoken}, {next_text}"
        steps.append(
            SpellingStep(
                stage="final",
                spoken_phrase=spoken,
                partial_result=next_text,
                template_fragment=frag,
            )
        )
        fragments.append(frag)
        current = next_text
        has_head_prefix = True

    # 5. Trailing diacritic (e.g. Bantoc ់ in កាត់)
    if slots.diacritic and not has_pre_samyok and slots.diacritic in DIACRITIC_MAP:
        _, dia_phrase = DIACRITIC_MAP[slots.diacritic]
        next_text = current + slots.diacritic
        frag = f"{dia_phrase}, {next_text}" if has_head_prefix else f"{current} {dia_phrase}, {next_text}"
        steps.append(
            SpellingStep(
                stage="diacritic",
                spoken_phrase=dia_phrase,
                partial_result=next_text,
                template_fragment=frag,
            )
        )
        fragments.append(frag)
        current = next_text

    # 6. Bare consonant with inherent vowel (e.g. រ in រទេះ)
    if not steps:
        steps.append(
            SpellingStep(
                stage="inherent",
                spoken_phrase=slots.initial,
                partial_result=slots.initial,
                template_fragment=slots.initial,
            )
        )
        fragments.append(slots.initial)

    return SyllableSpelling(
        slots=slots,
        pattern_id=_classify_pattern(slots, is_multi_syllable),
        vowel_spoken_name=vowel_spoken_name,
        steps=steps,
        template_segment="; ".join(fragments),
    )


def spell_word(raw_word: str) -> WordSpelling:
    """Run the 4-step decomposition and template pipeline on a single Khmer word."""
    normalized = normalize_khmer(raw_word.strip())
    parsed_slots = parse_syllables(normalized)
    is_multi = len(parsed_slots) > 1
    syllables = [
        build_syllable_spelling(slot, is_multi_syllable=is_multi)
        for slot in parsed_slots
    ]

    if not syllables:
        return WordSpelling(word=normalized, syllables=[], full_tts_text="")

    parts = [s.template_segment for s in syllables]
    if is_multi:
        parts.append(f"អានថា {normalized}")
    full_tts_text = "; ".join(parts)

    return WordSpelling(
        word=normalized,
        syllables=syllables,
        full_tts_text=full_tts_text,
    )


def _tts_token(token: str) -> str:
    """Map an individual letter or vowel name token to its spoken TTS form."""
    if token in CONSONANT_TTS_NAMES:
        return CONSONANT_TTS_NAMES[token]
    if token in INDEPENDENT_VOWEL_TTS_NAMES:
        return INDEPENDENT_VOWEL_TTS_NAMES[token]
    if token in VOWEL_TTS_NAMES:
        return VOWEL_TTS_NAMES[token]
    return token


def _tts_partial_blend(blend: str) -> str:
    """Ensure bare consonant+subscript partials (e.g. ផ្ទ, ក្ត) are spoken as open syllables."""
    if (
        COENG in blend
        and not blend.endswith(f"{COENG}រ")
        and all(ch == COENG or is_base_consonant(ch) for ch in blend)
    ):
        return f"{blend}រ"
    return blend


def format_tts_letter_names(tts_text: str) -> str:
    """Rewrite individual letter tokens in a spelling script to their spoken letter names.

    Keeps the displayed spelling template clean while ensuring TTS voices read
    canonical letter names (e.g., ក -> ករ /kɑː/) instead of reduced consonant sounds
    or swallowed final consonants, without altering whole-word `អានថា` targets.
    """
    if not tts_text.strip():
        return ""

    stages = [part.strip() for part in tts_text.split(";") if part.strip()]
    rewritten: list[str] = []

    for stage in stages:
        if stage.startswith("អានថា "):
            rewritten.append(stage)
            continue

        if "," in stage:
            prefix, blend = stage.split(",", 1)
            prefix_tokens = [_tts_token(tok) for tok in prefix.strip().split()]
            blend_fmt = _tts_partial_blend(blend.strip())
            rewritten.append(f"{' '.join(prefix_tokens)}, {blend_fmt}")
        else:
            tokens = [_tts_token(tok) for tok in stage.split()]
            rewritten.append(" ".join(tokens))

    return "; ".join(rewritten)


def build_ssml(
    tts_text: str,
    *,
    voice: str = "km-KH-SreymomNeural",
    rate: str = "-15%",
) -> str:
    """Wrap readable spelling template text in Azure-compatible SSML (Section 3.4.3)."""
    if not tts_text.strip():
        return ""

    spoken_text = format_tts_letter_names(tts_text)
    stages = [part.strip() for part in spoken_text.split(";") if part.strip()]
    lines: list[str] = [
        '<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="km-KH">',
        f'  <voice name="{html.escape(voice, quote=True)}">',
        f'    <prosody rate="{html.escape(rate, quote=True)}">',
    ]

    for idx, stage in enumerate(stages):
        is_read_as = stage.startswith("អានថា ")
        if "," in stage:
            prefix, blend = stage.split(",", 1)
            prefix_escaped = html.escape(prefix.strip())
            blend_escaped = html.escape(blend.strip())
            # Insert a 200ms break after the opening consonant before the connector
            tokens = prefix_escaped.split(" ", 1)
            if len(tokens) == 2:
                spoken_line = (
                    f'      {tokens[0]} <break time="200ms"/> {tokens[1]} '
                    f'<break time="250ms"/> {blend_escaped}'
                )
            else:
                spoken_line = f'      {prefix_escaped} <break time="250ms"/> {blend_escaped}'
        elif is_read_as:
            _, target = stage.split(" ", 1)
            spoken_line = f'      អានថា <break time="200ms"/> {html.escape(target.strip())}'
        else:
            spoken_line = f"      {html.escape(stage)}"

        lines.append(spoken_line)
        if idx < len(stages) - 1:
            next_is_read_as = stages[idx + 1].startswith("អានថា ")
            pause_ms = "450ms" if next_is_read_as else "400ms"
            lines.append(f'      <break time="{pause_ms}"/>')

    lines.extend(["    </prosody>", "  </voice>", "</speak>"])
    return "\n".join(lines)


def spell_text(
    text: str,
    *,
    voice: str = "km-KH-SreymomNeural",
    rate: str = "-15%",
) -> dict[str, object]:
    """Run the full preprocessing pipeline on arbitrary Khmer input (one or more words)."""
    normalized = normalize_khmer(text.strip())
    khmer_tokens = _KHMER_WORD_RE.findall(normalized)

    words: list[WordSpelling] = [spell_word(tok) for tok in khmer_tokens]
    all_syllables = [syl.to_dict() for w in words for syl in w.syllables]
    full_tts_text = "; ".join(w.full_tts_text for w in words if w.full_tts_text)
    ssml = build_ssml(full_tts_text, voice=voice, rate=rate) if full_tts_text else ""

    return {
        "input": text,
        "normalized": normalized,
        "words": [w.to_dict() for w in words],
        "syllables": all_syllables,
        "full_tts_text": full_tts_text,
        "ssml": ssml,
    }
