# Prakob (ប្រកប) — Khmer Spelling Engine

[![PyPI](https://img.shields.io/pypi/v/prakob)](https://pypi.org/project/prakob/)
[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/StrikerEurika/prakob/blob/main/notebooks/prakob_demo.ipynb)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

Rule-based Khmer syllable decomposition, phonetic spelling template engine, and TTS pipeline.

## Features

- Unicode normalization and canonical cluster reordering
- Orthographic syllable segmentation with 6 linguistic slots
- Progressive spelling template generation
- Azure-compatible SSML output
- Pluggable TTS backends (Edge, Azure, MMS, or BYOM)
- Content-hashed audio caching
- FastAPI web API + CLI + web UI

## Installation

```bash
pip install prakob            # core only
pip install "prakob[edge]"    # + Edge TTS
pip install "prakob[all]"     # everything
```

## Quick start

```python
from prakob import spell_text
result = spell_text("សាលារៀន")
print(result["full_tts_text"])
```

## CLI

```bash
prakob spell "សាលារៀន"
prakob spell "សាលារៀន" --json
prakob serve --port 8000
```

## Web API

- `POST /api/spell`
- `GET /api/examples`
- `GET /api/health`
- `GET /audio/cache/{filename}`

## Bring your own model (BYOM)

Implement `TTSBackend` and call `register_backend(name, cls)`.

## Colab

Click the badge above to run the demo notebook without writing code.

## Documentation

- [Khmer Literacy Methodology](https://github.com/StrikerEurika/prakob/blob/main/docs/khmer_literacy_methodology.md)

## License

MIT
