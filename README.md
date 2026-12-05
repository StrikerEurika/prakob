# Prakob (ប្រកប)

Rule-based Khmer syllable decomposition, phonetic spelling template engine, and pre-trained TTS web prototype.

## Architecture

1. **Presentation Layer (`src/prakob/static/`)**: Clean web UI (**KhmerSpell / ប្រកប**) with color-coded syllable slots, progressive spelling breakdown, Unicode memory inspector (highlighting invisible `U+17D2` Coeng signs), SSML viewer, and audio player.
2. **Application Logic Layer (`src/prakob/`)**:
   - `normalizer.py`: Strips zero-width artifacts (`U+200B`/`U+200C`) and reorders mis-typed clusters into canonical Unicode L2/22-290 order (`ខែ្មរ` → `ខ្មែរ`, `េ`+`ា` → `ោ`).
   - `parser.py`: Segments unspaced Khmer text into orthographic syllables using the one-character lookahead rule and extracts 6 linguistic slots (`initial`, `shifter`, `subscript`, `vowel`, `final`, `diacritic`).
   - `engine.py`: Applies Longest-Match-First lookup tables (Priority 1 combined vowels like `ោះ`/`ាំ` before Priority 2 single vowels), injects progressive blends, formats punctuation pauses, and generates Azure-compatible SSML.
   - `api.py`: FastAPI REST API (`POST /api/spell`, `GET /api/examples`, `GET /api/health`, `GET /audio/cache/{filename}`).
3. **Speech Synthesis Layer (`src/prakob/tts.py`)**: Pluggable pre-trained Khmer TTS backends (`azure`, `edge`, `mms`, or `none`) with content-hashed caching under `audio_cache/`.

## Quick Start

```bash
# Install dependencies
uv sync --extra dev

# Run the web prototype
uv run prakob serve --port 8000

# Spell a word from the CLI
uv run prakob spell "សាលារៀន"

# Run the test suite
uv run pytest
```

## Note for my Future Self

Bump version in pyproject.toml and __version__ in src/prakob/__init__.py, then:

```
git add -A && git commit -m "v0.1.1"
git tag v0.1.1 && git push origin main --tags
uv build
gh release create v0.1.1 dist/* --title "v0.1.1" --notes "..."
uv publish --token pypi-...
```

## Test

```txt
Input:      សាលារៀន
Normalized: សាលារៀន
TTS Text:   ស ដាក់ស្រៈ អា, សា; ល ដាក់ស្រៈ អា, លា; រ ដាក់ស្រៈ អៀ, រៀ; ប្រកបនឹង ន, រៀន; អានថា សាលារៀន
```

## Demo Videos

Sample renders of the engine and TTS backends (see [`assets/`](assets/)):

### All 33 Khmer consonants

<video src="assets/prakob_khmer_alphabets_all_33_small.mp4" controls preload="metadata"></video>

[▶ Play video](assets/prakob_khmer_alphabets_all_33.mp4)

### Optional TTS Backends

- **Edge Neural TTS (default fallback):** Included via `edge-tts` (`km-KH-SreymomNeural`, `km-KH-PisethNeural`).
- **Azure AI Speech (SSML precision):** Install `uv sync --extra azure` and set `AZURE_SPEECH_KEY` and `AZURE_SPEECH_REGION`.
- **Local Offline VITS (`facebook/mms-tts-khm`):** Install `uv sync --extra mms`.
