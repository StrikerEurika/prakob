[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/StrikerEurika/prakob/blob/main/notebooks/prakob_demo.ipynb)

Rule-based Khmer syllable decomposition, phonetic spelling template engine, and TTS pipeline.

## Installation

```bash
# Core (spelling engine only, no heavy deps)
pip install prakob

# With Edge TTS (default audio backend)
pip install "prakob[edge]"

# With everything
pip install "prakob[all]"
```

## Quick start

```python
from prakob import spell_text, build_ssml

result = spell_text("សាលារៀន")
print(result["full_tts_text"])
print(result["ssml"])
```

CLI:

```bash
prakob spell "សាលារៀន"
prakob spell "សាលារៀន" --json
prakob serve --port 8000
```

## Web API

Run `prakob serve`, then:

- `POST /api/spell` — body `{text, tts_backend, voice, rate, include_audio}`
- `GET /api/examples`
- `GET /api/health`
- `GET /audio/cache/{filename}`

## Bring your own model (BYOM)

Implement the `TTSBackend` protocol and register it:

```python
from prakob import register_backend

class MyKhmerTTS:
    name = "mytts"
    extension = "wav"
    content_type = "audio/wav"
    def is_available(self): return True
    def synthesize(self, *, tts_text, ssml, voice, rate, out_path):
        ...

register_backend("mytts", MyKhmerTTS)
```

Then pass `tts_backend="mytts"` to the API or use it via the registry.

## Testing in Colab

```python
!pip install prakob[all]
from prakob import spell_text
spell_text("កម្ពុជា")
```

## Publishing

```bash
uv build
uv publish --token pypi-...
```

## License

MIT
