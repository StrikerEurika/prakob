# Khmer Literacy Acquisition Methodology

*A linguistics and language-learning perspective on the Prakob pipeline*

---

## Mermaid Diagram: Khmer Reading/Spelling Skill Acquisition

```mermaid
flowchart TD
    %% Entry point
    Input[Raw Written Khmer Text]:::input

    %% Stage 1: Orthographic normalization (learning proper letter forms)
    Input --> Normalize[Orthographic Normalization<br/>Canonical letter formation and<br/>diacritic placement]
    Normalize --> Clean[Clean Orthographic String<br/>NFC, no invisible artifacts,<br/>marks in canonical order,<br/>compound vowels merged]

    %% Stage 2: Syllable segmentation (syllable as core unit)
    Clean --> Segment[Syllable Segmentation<br/>Word to Orthographic Syllables]
    Segment --> Syllables[Sequence of Syllables<br/>Each = one written syllable unit]

    %% Stage 3: Slot analysis (internal syllable structure)
    Syllables --> Slots[Syllable Slot Analysis<br/>Extract 6 linguistic slots per syllable]
    Slots --> SlotTable[Slot Structure<br/>Initial - onset consonant<br/>Shifter - register modifier<br/>Subscript - coeng stacked consonant<br/>Vowel - dependent vowel sign nucleus<br/>Final - coda consonant<br/>Diacritic - tone phonation mark]

    %% Stage 4: Progressive spelling template (blending instruction)
    SlotTable --> Template[Progressive Spelling Template<br/>Onset to Nucleus to Coda construction]
    Template --> Steps[Ordered Blending Steps<br/>1. Subscript stacking to stacked consonant C<br/>2. Register shift to register shift mark<br/>3. Vowel attachment to add dependent vowel V<br/>4. Pre-final phonation to samyok sannya<br/>5. Coda attachment to combine with coda C<br/>6. Trailing diacritic to tone phonation mark<br/>7. Inherent vowel fallback to bare consonant + inherent vowel]

    %% Stage 5: Letter-name formalization (alphabetic knowledge)
    Steps --> LetterNames[Letter-Name Formalization<br/>Bare consonants to canonical letter names<br/>Example: Khmer letter SA to SA-ra, LA to LA-ra<br/>Ensures full inherent vowel articulation]

    %% Stage 6: Word-level assembly (syllable integration)
    LetterNames --> Assemble[Word-Level Assembly<br/>Join syllable templates sequentially<br/>Append whole-word read-as target<br/>Multi-syllable = syllable chain + full word]

    %% Stage 7: Prosodic structuring (fluency)
    Assemble --> Prosody[Prosodic Structuring<br/>Timed pauses between spelling steps ~250 ms<br/>Longer pause before whole-word target ~400 to 450 ms<br/>Controlled speaking rate for Khmer]

    %% Output
    Prosody --> Output[Speakable Spelling Script<br/>Syllable-by-syllable orthographic walkthrough<br/>Ending with whole-word pronunciation target]

    %% Pattern classification (diagnostic)
    Slots -.-> Patterns[Pattern Classification<br/>P1: CV simple<br/>P2: CCV subscript<br/>P3: CVC coda<br/>P4: CVc inherent + coda<br/>P5: Multi-syllable<br/>P0-IND: Independent vowel syllable]

    %% Styling
    classDef input fill:#e3f2fd,stroke:#1565c0,stroke-width:2px
    classDef process fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px
    classDef output fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px
    classDef diag fill:#fff3e0,stroke:#ef6c00,stroke-width:2px,stroke-dasharray: 5 5

    class Input input
    class Normalize,Clean,Segment,Syllables,Slots,SlotTable,Template,Steps,LetterNames,Assemble,Prosody process
    class Output output
    class Patterns diag

classDef input fill:#000000,stroke:#000000,stroke-width:2px,color:#ffffff
classDef process fill:#000000,stroke:#000000,stroke-width:2px,color:#ffffff
classDef output fill:#000000,stroke:#000000,stroke-width:2px,color:#ffffff
classDef diag fill:#000000,stroke:#000000,stroke-width:2px,stroke-dasharray: 5 5,color:#ffffff
```

---

## Stage-by-Stage Linguistic/Pedagogical Description

### 1. Orthographic Normalization — *Learning Proper Letter Formation*
**Linguistic concept:** Graphemic canonicalization  
**Pedagogical analogue:** Teaching learners to write letters and diacritics in their standard positions, removing idiosyncratic variants.  
**Operations performed:**
- Unicode NFC normalization (canonical composition)
- Stripping invisible formatting artifacts (ZWJ, ZWNJ, ZWSP, BOM) — equivalent to erasing stray marks
- Reordering diacritics/marks into canonical L2/22-290 sequence — teaching the fixed attachment order: subscript to register shifter to vowel to sign vowel to diacritic
- Merging split compound vowels typed as separate code points (e.g., split vowel components to combined form) — correcting decomposed vowel spellings
- Collapsing accidentally repeated dependent vowels (e.g., repeated vowel marks to single) — eliminating duplication errors

**Outcome:** A clean, standards-compliant orthographic string ready for structural analysis.

---

### 2. Syllable Segmentation — *Syllable as the Fundamental Reading Unit*
**Linguistic concept:** Orthographic syllabification (Khmer is an akshara-type script)  
**Pedagogical analogue:** Teaching learners to chunk written text into syllable units — the grain size of Khmer decoding.  
**Principle:** Each syllable = one orthographic nucleus (base consonant + optional dependent vowel, or independent vowel) with optional onset/coda modifiers.

**Outcome:** A sequence of discrete syllable units, each independently analyzable.

---

### 3. Syllable Slot Analysis — *Internal Syllable Architecture*
**Linguistic concept:** Khmer syllable template with 6 positional slots

| Slot | Linguistic Role | Khmer Term | Unicode Range |
|------|-----------------|------------|---------------|
| **Initial** | Onset consonant (syllable anchor) | Base consonant | U+1780 to U+17A2 |
| **Shifter** | Register modifier (changes consonant register) | Muusekatoan / Triisap | U+17C9, U+17CA |
| **Subscript** | Stacked consonant below initial (coeng) | Coeng | U+17D2 + consonant |
| **Vowel** | Dependent vowel sign (nucleus) | Dependent vowel | U+17B6 to U+17C5, U+17C6 to U+17C7 |
| **Final** | Coda consonant (syllable closer) | Final consonant | U+1780 to U+17A2 |
| **Diacritic** | Tone/phonation mark | Bantoc, Samyok Sannya, etc. | U+17CB to U+17D3 |

**Special case:** Independent vowels (U+17A5 to U+17B3) form standalone syllable nuclei with optional final/diacritic.

**Lookahead rule for final consonant:** A trailing base consonant is absorbed as coda *only if* the vowel permits it (syllables ending in Reahmuk or standalone Nikahit never take a final) and no vowel/shifter/coeng follows — preventing over-segmentation.

---

### 4. Progressive Spelling Template — *Explicit Blending Instruction*
**Linguistic concept:** Grapheme-to-phoneme composition via ordered feature addition  
**Pedagogical analogue:** Synthetic phonics blending — building the syllable sound-by-sound from onset outward, mirroring how a teacher guides a learner: "Start with the consonant, add the subscript, add the vowel, add the final..."

**Ordered blending sequence (per syllable):**

1. **Subscript stacking** to "stacked consonant C" — coeng clusters
2. **Register shift** to "register shift mark" — muusekatoan raises, triisap lowers
3. **Vowel attachment** to "add dependent vowel V" — Priority 1: combined vowels; Priority 2: single vowels
4. **Pre-final phonation** to samyok sannya
5. **Coda attachment** to "combine with coda C" — final consonant (+ optional subscript)
6. **Trailing diacritic** to tone/phonation mark — bantoc, robat, kakabat...
7. **Inherent vowel fallback** — bare consonant read with its inherent vowel

**Each step produces:** a spoken instructional phrase + a partial orthographic result showing the syllable state after that addition.

---

### 5. Letter-Name Formalization — *Alphabetic Knowledge*
**Linguistic concept:** Grapheme naming convention ensuring full vowel articulation  
**Pedagogical analogue:** Teaching letter names (not just sounds) so learners articulate the full inherent vowel: full vowel quality not reduced schwa.

**Mechanism:** Bare initial consonants are rewritten to their canonical spoken names by appending silent final Khmer letter RO — forcing TTS/learners to produce the full inherent vowel. Overrides handle exceptional consonants.

**Exception:** The whole-word "read-as" target is kept intact as connected speech.

---

### 6. Word-Level Assembly — *Syllable Integration & Whole-Word Target*
**Linguistic concept:** Prosodic word formation from syllable constituents  
**Pedagogical analogue:** Chaining syllables into a word, then providing the complete pronunciation target — "Now put it together: [syllable 1] [syllable 2] ... read as [whole word]."

**Structure:**
- Syllable 1 template + separator + Syllable 2 template + ... + separator
- Final segment: "read as" + full orthographic word

---

### 7. Prosodic Structuring — *Fluency & Rhythm*
**Linguistic concept:** Intonational phrasing for spelling aloud  
**Pedagogical analogue:** Modeling appropriate pausing when spelling: short breaks between blending steps, longer break before the whole-word target.

**Timing (SSML):**
- ~250 ms break after each blending step
- ~400 to 450 ms break before "read as" target
- Controlled speaking rate (minus 15%) for Khmer clarity

---

## Pattern Classification (Diagnostic Framework)

The system classifies each syllable into a pattern ID — useful for curriculum sequencing and error analysis:

| Pattern | Structure | Example | Pedagogical Level |
|---------|-----------|---------|-------------------|
| **P1** | CV (simple) | Basic consonant+vowel | Beginner |
| **P2** | CCV (subscript) | Consonant clusters | Intermediate |
| **P3** | CVC (coda) | Closed syllables | Intermediate |
| **P4** | CVc (inherent + coda) | Inherent vowel + coda | Advanced |
| **P5** | Multi-syllable | Syllable chaining | Word-level |
| **P0-IND** | Independent vowel | Vowel-initial syllables | Special |

---

## Khmer Consonants (Alphabet)

| # | Khmer | Transliteration | Unicode Name | Unicode | Series |
|---|-------|-----------------|--------------|---------|--------|
| 1 | ក | kâ | Khmer Letter Ka | U+1780 | A-series |
| 2 | ខ | khâ | Khmer Letter Kha | U+1781 | A-series |
| 3 | គ | kô | Khmer Letter Ko | U+1782 | O-series |
| 4 | ឃ | khô | Khmer Letter Kho | U+1783 | O-series |
| 5 | ង | ngô | Khmer Letter Ngo | U+1784 | O-series |
| 6 | ច | châ | Khmer Letter Ca | U+1785 | A-series |
| 7 | ឆ | chhâ | Khmer Letter Cha | U+1786 | A-series |
| 8 | ជ | chô | Khmer Letter Co | U+1787 | O-series |
| 9 | ឈ | chhô | Khmer Letter Cho | U+1788 | O-series |
| 10 | ញ | nhô | Khmer Letter Nyo | U+1789 | O-series |
| 11 | ដ | dâ | Khmer Letter Da | U+178A | A-series |
| 12 | ឋ | thâ | Khmer Letter Tha | U+178B | A-series |
| 13 | ឌ | dô | Khmer Letter Do | U+178C | O-series |
| 14 | ឍ | thô | Khmer Letter Tho | U+178D | O-series |
| 15 | ណ | nâ | Khmer Letter Nno | U+178E | A-series |
| 16 | ត | tâ | Khmer Letter Ta | U+178F | A-series |
| 17 | ថ | thâ | Khmer Letter Tha | U+1790 | A-series |
| 18 | ទ | tô | Khmer Letter To | U+1791 | O-series |
| 19 | ធ | thô | Khmer Letter Tho | U+1792 | O-series |
| 20 | ន | nô | Khmer Letter No | U+1793 | O-series |
| 21 | ប | bâ | Khmer Letter Ba | U+1794 | A-series |
| 22 | ផ | phâ | Khmer Letter Pha | U+1795 | A-series |
| 23 | ព | pô | Khmer Letter Po | U+1796 | O-series |
| 24 | ភ | phô | Khmer Letter Pho | U+1797 | O-series |
| 25 | ម | mô | Khmer Letter Mo | U+1798 | O-series |
| 26 | យ | yô | Khmer Letter Yo | U+1799 | O-series |
| 27 | រ | rô | Khmer Letter Ro | U+179A | O-series |
| 28 | ល | lô | Khmer Letter Lo | U+179B | O-series |
| 29 | វ | vô | Khmer Letter Vo | U+179C | O-series |
| 30 | ស | sâ | Khmer Letter Sa | U+179F | A-series |
| 31 | ហ | hâ | Khmer Letter Ha | U+17A0 | A-series |
| 32 | ឡ | lâ | Khmer Letter La | U+17A1 | A-series |
| 33 | អ | â | Khmer Letter Qa | U+17A2 | A-series |

## Khmer Subscripts (Coeng Forms)

| # | Base | Subscript Form | Transliteration | Unicode Sequence |
|---|------|----------------|-----------------|------------------|
| 1 | ក | ◌្ក | -k | U+17D2 + U+1780 |
| 2 | ខ | ◌្ខ | -kh | U+17D2 + U+1781 |
| 3 | គ | ◌្គ | -k | U+17D2 + U+1782 |
| 4 | ឃ | ◌្ឃ | -kh | U+17D2 + U+1783 |
| 5 | ង | ◌្ង | -ng | U+17D2 + U+1784 |
| 6 | ច | ◌្ច | -ch | U+17D2 + U+1785 |
| 7 | ឆ | ◌្ឆ | -chh | U+17D2 + U+1786 |
| 8 | ជ | ◌្ជ | -ch | U+17D2 + U+1787 |
| 9 | ឈ | ◌្ឈ | -chh | U+17D2 + U+1788 |
| 10 | ញ | ◌្ញ | -nh | U+17D2 + U+1789 |
| 11 | ដ | ◌្ដ | -d / -t | U+17D2 + U+178A |
| 12 | ឋ | ◌្ឋ | -th | U+17D2 + U+178B |
| 13 | ឌ | ◌្ឌ | -d / -t | U+17D2 + U+178C |
| 14 | ឍ | ◌្ឍ | -th | U+17D2 + U+178D |
| 15 | ណ | ◌្ណ | -n | U+17D2 + U+178E |
| 16 | ត | ◌្ត | -t | U+17D2 + U+178F |
| 17 | ថ | ◌្ថ | -th | U+17D2 + U+1790 |
| 18 | ទ | ◌្ទ | -t | U+17D2 + U+1791 |
| 19 | ធ | ◌្ធ | -th | U+17D2 + U+1792 |
| 20 | ន | ◌្ន | -n | U+17D2 + U+1793 |
| 21 | ប | ◌្ប | -b / -p | U+17D2 + U+1794 |
| 22 | ផ | ◌្ផ | -ph | U+17D2 + U+1795 |
| 23 | ព | ◌្ព | -p | U+17D2 + U+1796 |
| 24 | ភ | ◌្ភ | -ph | U+17D2 + U+1797 |
| 25 | ម | ◌្ម | -m | U+17D2 + U+1798 |
| 26 | យ | ◌្យ | -y | U+17D2 + U+1799 |
| 27 | រ | ◌្រ | -r | U+17D2 + U+179A |
| 28 | ល | ◌្ល | -l | U+17D2 + U+179B |
| 29 | វ | ◌្វ | -v | U+17D2 + U+179C |
| 30 | ស | ◌្ស | -s | U+17D2 + U+179F |
| 31 | ហ | ◌្ហ | -h | U+17D2 + U+17A0 |
| 32 | ឡ | (none) | — | No subscript form in modern Khmer |
| 33 | អ | ◌្អ | -’ | U+17D2 + U+17A2 |

## Khmer Dependent Vowels

| # | Vowel | Unicode Name | Unicode | A-Series Sound | O-Series Sound |
|---|-------|--------------|---------|----------------|----------------|
| 0 | (none) | (Inherent vowel) | — | â | ô |
| 1 | ◌ា | Khmer Vowel Sign Aa | U+17B6 | a | ia |
| 2 | ◌ិ | Khmer Vowel Sign I | U+17B7 | e | i |
| 3 | ◌ី | Khmer Vowel Sign Ii | U+17B8 | ei | i |
| 4 | ◌ឹ | Khmer Vowel Sign Y | U+17B9 | oe | ue |
| 5 | ◌ឺ | Khmer Vowel Sign Yy | U+17BA | eu | ueu |
| 6 | ◌ុ | Khmer Vowel Sign U | U+17BB | o | u |
| 7 | ◌ូ | Khmer Vowel Sign Uu | U+17BC | ou | u |
| 8 | ◌ួ | Khmer Vowel Sign Ua | U+17BD | uo | uo |
| 9 | ◌ើ | Khmer Vowel Sign Oe | U+17BE | aeu | eu |
| 10 | ◌ឿ | Khmer Vowel Sign Ya | U+17BF | oea | uea |
| 11 | ◌ៀ | Khmer Vowel Sign Ie | U+17C0 | ie | ie |
| 12 | ◌េ | Khmer Vowel Sign E | U+17C1 | ei | e |
| 13 | ◌ែ | Khmer Vowel Sign Ae | U+17C2 | ae | eae |
| 14 | ◌ៃ | Khmer Vowel Sign Ai | U+17C3 | ai | ey |
| 15 | ◌ោ | Khmer Vowel Sign Oo | U+17C4 | ao | ou |
| 16 | ◌ៅ | Khmer Vowel Sign Au | U+17C5 | au | ov |
| 17 | ◌ុំ | Vowel Sign U + Nikahit | U+17BB + U+17C6 | om | um |
| 18 | ◌ំ | Khmer Sign Nikahit | U+17C6 | am | um |
| 19 | ◌ាំ | Vowel Sign Aa + Nikahit | U+17B6 + U+17C6 | am | oam |
| 20 | ◌ះ | Khmer Sign Reahmuk | U+17C7 | ah | eah |
| 21 | ◌ុះ | Vowel Sign U + Reahmuk | U+17BB + U+17C7 | oh | uh |
| 22 | ◌េះ | Vowel Sign E + Reahmuk | U+17C1 + U+17C7 | eh | ih |
| 23 | ◌ោះ | Vowel Sign Oo + Reahmuk | U+17C4 + U+17C7 | aoh | uoh |

## Khmer Independent Vowels

| # | Vowel | Transliteration | Unicode Name | Unicode |
|---|-------|-----------------|--------------|---------|
| 1 | ឥ | e / i | Khmer Independent Vowel Qi | U+17A5 |
| 2 | ឦ | ei / i | Khmer Independent Vowel Qii | U+17A6 |
| 3 | ឧ | o / u | Khmer Independent Vowel Qu | U+17A7 |
| 4 | ឨ | ok | Khmer Independent Vowel Quk (obsolete) | U+17A8 |
| 5 | ឪ | au / ov | Khmer Independent Vowel Quuv | U+17AA |
| 6 | ឫ | roe / rue | Khmer Independent Vowel Ry | U+17AB |
| 7 | ឬ | reu / rueu | Khmer Independent Vowel Ryy | U+17AC |
| 8 | ឭ | loe / lue | Khmer Independent Vowel Ly | U+17AD |
| 9 | ឮ | leu / lueu | Khmer Independent Vowel Lyy | U+17AE |
| 10 | ឯ | ae / e | Khmer Independent Vowel Qe | U+17AF |
| 11 | ឰ | ai | Khmer Independent Vowel Qai | U+17B0 |
| 12 | ឱ | ao / ou | Khmer Independent Vowel Qoo Type One | U+17B1 |
| 13 | ឲ | ao / ou | Khmer Independent Vowel Qoo Type Two | U+17B2 |
| 14 | ឳ | au / ov | Khmer Independent Vowel Qau | U+17B3 |

## Khmer Diacritics and Register Shifters

| # | Sign | Khmer Name | Transliteration | Unicode Name | Unicode | Primary Function |
|---|------|------------|-----------------|--------------|---------|------------------|
| 1 | ◌់ | បន្តក់ | Bantoc | Khmer Sign Bantoc | U+17CB | Shortens the vowel of the preceding syllable |
| 2 | ◌៌ | របាទ | Robat | Khmer Sign Robat | U+17CC | Historical r marker; now usually silences the letter beneath it |
| 3 | ◌៍ | ទណ្ឌឃាត | Toandakhiat | Khmer Sign Toandakhiat | U+17CD | Silences the consonant or syllable it sits above (loanwords) |
| 4 | ◌៎ | កាកបាទ | Kakabat | Khmer Sign Kakabat | U+17CE | Marks rising intonation, exclamations, or feminine particles |
| 5 | ◌៏ | អស្តា | Ahsda | Khmer Sign Ahsda | U+17CF | Shows a bare consonant retains its inherent vowel (used on ក៏, ហ៏, ដ៏, ន៏) |
| 6 | ◌័ | សំយោគសញ្ញា | Samyok Sannya | Khmer Sign Samyok Sannya | U+17D0 | Creates a short a / oa sound in Sanskrit/Pali loanwords |
| 7 | ◌៑ | វិរាម | Viriam | Khmer Sign Viriam | U+17D1 | Obsolete vowel killer (suppresses inherent vowel in older texts) |
| 8 | ◌្ | ជើង | Coeng | Khmer Sign Coeng | U+17D2 | Invisible control character that turns the next consonant into a subscript |
| 9 | ◌៓ | — | Bathamasat | Khmer Sign Bathamasat | U+17D3 | Obsolete lunar calendar sign (deprecated in modern text) |
| 10 | ◌៉ | មូសិកទន្ត | Muusikatoan | Khmer Sign Muusikatoan | U+17C9 | Register shifter: turns 7 O-series consonants (ង, ញ, ប, ម, យ, រ, វ) into A-series |
| 11 | ◌៊ | ត្រីស័ព្ទ | Triisap | Khmer Sign Triisap | U+17CA | Register shifter: turns 4 A-series consonants (ប, ស, ហ, អ) into O-series |

## Practical Encoding Examples

Khmer Unicode uses logical (phonetic) order rather than visual order. Regardless of whether a vowel appears to the left, above, below, or around a consonant, you always encode the syllable in the exact order it is spoken:

\(\text{Base Consonant} \rightarrow [\text{Subscript(s)}] \rightarrow [\text{Register Shifter}] \rightarrow [\text{Dependent Vowel}] \rightarrow [\text{Final Diacritic / Consonant}]\)

### 1. Left-Wrapping Vowel (ស្រី — srei, "woman")

Even though the vowel ◌្រ wraps to the left and ◌ី sits on top, the base consonant ស comes first.

| Step | Character | Name | Unicode |
|------|-----------|------|---------|
| 1 | ស | Khmer Letter Sa | U+179F |
| 2 | ◌្ | Khmer Sign Coeng | U+17D2 |
| 3 | រ | Khmer Letter Ro (becomes subscript ◌្រ) | U+179A |
| 4 | ◌ី | Khmer Vowel Sign Ii | U+17B8 |

Result: ស + ្ + រ + ី = ស្រី

### 2. Split / Two-Part Vowel (ខេត្ត — khaet, "province")

Vowels like ◌េ sit visually to the left of the cluster, while ◌្ត sits underneath the final consonant ត.

| Step | Character | Name | Unicode |
|------|-----------|------|---------|
| 1 | ខ | Khmer Letter Kha | U+1781 |
| 2 | ◌េ | Khmer Vowel Sign E | U+17C1 |
| 3 | ត | Khmer Letter Ta | U+178F |
| 4 | ◌្ | Khmer Sign Coeng | U+17D2 |
| 5 | ត | Khmer Letter Ta (becomes subscript ◌្ត) | U+178F |

Result: ខ + េ + ត + ្ + ត = ខេត្ត

### 3. Register Shifter Collision (ស៊ី — sii, "to eat")

When Triisap (U+17CA) collides with an upper vowel (◌ី), the font automatically renders Triisap as a small hook underneath (◌ុ), but the Unicode sequence still uses U+17CA before the vowel.

| Step | Character | Name | Unicode |
|------|-----------|------|---------|
| 1 | ស | Khmer Letter Sa | U+179F |
| 2 | ◌៊ | Khmer Sign Triisap (visually shifts below) | U+17CA |
| 3 | ◌ី | Khmer Vowel Sign Ii | U+17B8 |

Result: ស + ៊ + ី = ស៊ី (Do not use U+17BB [sra u] for the lower hook!)

### 4. Stacked Double Subscripts (ស្ត្រី — strei, "woman / female" formal)

A single base consonant can hold two subscript consonants in sequence before taking a vowel.

| Step | Character | Name | Unicode |
|------|-----------|------|---------|
| 1 | ស | Khmer Letter Sa | U+179F |
| 2 | ◌្ | Khmer Sign Coeng | U+17D2 |
| 3 | ត | Khmer Letter Ta (1st subscript ◌្ត) | U+178F |
| 4 | ◌្ | Khmer Sign Coeng | U+17D2 |
| 5 | រ | Khmer Letter Ro (2nd subscript ◌្រ) | U+179A |
| 6 | ◌ី | Khmer Vowel Sign Ii | U+17B8 |

Result: ស + ្ + ត + ្ + រ + ី = ស្ត្រី

### 5. Compound Vowel + Diacritic (ខ្ញុំ — khnhom, "I / me")

Compound vowels like ◌ុំ are encoded as two separate code points (◌ុ + ◌ំ) placed after the subscript cluster.

| Step | Character | Name | Unicode |
|------|-----------|------|---------|
| 1 | ខ | Khmer Letter Kha | U+1781 |
| 2 | ◌្ | Khmer Sign Coeng | U+17D2 |
| 3 | ញ | Khmer Letter Nyo (subscript ◌្ញ) | U+1789 |
| 4 | ◌ុ | Khmer Vowel Sign U | U+17BB |
| 5 | ◌ំ | Khmer Sign Nikahit | U+17C6 |

Result: ខ + ្ + ញ + ុ + ំ = ខ្ញុំ

### 6. Silent Robat & Surrounding Vowel (ព័ត៌មាន — poatamean, "news")

In the first syllable (ព័), U+17D0 (Samyok Sannya) sits on top. In the second syllable (ត៌), U+17CC (Robat) sits on top to mark the ត as silent.

| Step | Character | Name | Unicode |
|------|-----------|------|---------|
| 1 | ព | Khmer Letter Po | U+1796 |
| 2 | ◌័ | Khmer Sign Samyok Sannya | U+17D0 |
| 3 | ត | Khmer Letter Ta | U+178F |
| 4 | ◌៌ | Khmer Sign Robat | U+17CC |
| 5 | ម | Khmer Letter Mo | U+1798 |
| 6 | ◌ា | Khmer Vowel Sign Aa | U+17B6 |
| 7 | ន | Khmer Letter No | U+1793 |

Result: ព + ័ + ត + ៌ + ម + ា + ន = ព័ត៌មាន

---

## Theoretical Underpinnings

1. **Syllable-centered orthography** — Khmer's akshara system makes the orthographic syllable (not the phoneme) the natural decoding unit.

2. **Progressive feature addition** — Mirrors synthetic phonics and blending pedagogy: onset to nucleus to coda, with register and diacritics as modifiers.

3. **Explicit grapheme-phoneme mapping** — Lookup tables (combined/single vowels, shifters, diacritics) instantiate the orthographic depth of Khmer: one grapheme to one spoken instructional phrase.

4. **Canonical letter names** — Addresses the schwa reduction problem in TTS/learners: bare consonants default to reduced vowel; letter names enforce full vowel quality.

5. **Diagnostic pattern taxonomy** — P1 to P5 provides a curriculum ladder from simple CV to multi-syllable words with clusters.

6. **Prosodic scaffolding** — Timed pauses scaffold working memory during spelling aloud, reducing cognitive load.

---

## Summary: What a Learner Acquires

| Skill Stage | Linguistic Competence | Pedagogical Milestone |
|-------------|----------------------|----------------------|
| Normalization | Recognize canonical vs. malformed grapheme sequences | Write it properly |
| Segmentation | Chunk text into syllable units | Break it into syllables |
| Slot analysis | Identify onset, nucleus, coda, register, diacritic | Name the parts |
| Blending | Synthesize syllable from parts in fixed order | Build it sound by sound |
| Letter naming | Produce canonical consonant names with full vowel | Say the letter names |
| Word assembly | Chain syllables to whole word | Put syllables together |
| Prosody | Spelling with appropriate rhythm | Spell it fluently |

The pipeline thus models a complete **Khmer literacy acquisition trajectory** from grapheme recognition through fluent spelling aloud, grounded in the script's linguistic structure and informed by synthetic phonics pedagogy.