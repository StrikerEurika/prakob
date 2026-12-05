import pytest

from prakob import register_backend, get_registered_backends


class _FakeBackend:
    name = "fake"
    extension = "wav"
    content_type = "audio/wav"

    def is_available(self):
        return True

    def synthesize(self, *, tts_text, ssml, voice, rate, out_path):
        out_path.write_bytes(b"fake")


def test_register_backend():
    register_backend("fake", _FakeBackend)
    assert "fake" in get_registered_backends()
    # cleanup
    from prakob.tts import _BACKENDS

    _BACKENDS.pop("fake", None)
