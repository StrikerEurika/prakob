"""Tests for Layer 3 TTS pause formatting and MP3 silence frame compaction."""

from prakob.tts import compact_edge_silence_frames, format_edge_paused_text


def test_format_edge_paused_text_inserts_commas_and_newlines():
    raw = "ស ដាក់ស្រៈ អា, សា; ល ដាក់ស្រៈ អា, លា; អានថា សាលា"
    formatted = format_edge_paused_text(raw)
    assert formatted == (
        "ស, ដាក់ស្រៈ អា\n"
        "សា\n"
        "ល, ដាក់ស្រៈ អា\n"
        "លា\n"
        "អានថា, សាលា"
    )


def test_format_edge_paused_text_handles_coeng_and_diacritics():
    raw = "ក ដាក់ស្រៈ អា, កា; ប្រកបនឹង ត, កាត; ដាក់បន្តក់, កាត់"
    formatted = format_edge_paused_text(raw)
    assert formatted == (
        "ក, ដាក់ស្រៈ អា\n"
        "កា\n"
        "ប្រកបនឹង, ត\n"
        "កាត\n"
        "ដាក់បន្តក់\n"
        "កាត់"
    )


def test_compact_edge_silence_frames_caps_identical_runs():
    # MPEG-2 Layer III, 48 kbps, 24 kHz, no padding -> 144 bytes per frame
    # Header: 0xFF 0xF3 0x64 0xC4
    hdr = bytes.fromhex("fff364c4")
    spoken = hdr + b"\x11" * 140
    silent = hdr + b"\x7c" + b"\x00" * 139

    stream = spoken + (silent * 20) + spoken
    compacted = compact_edge_silence_frames(stream, max_identical_run=6)
    # 1 spoken + 6 silent + 1 spoken = 8 frames * 144 bytes
    assert len(compacted) == 8 * 144


def test_compact_edge_silence_frames_returns_unrecognized_bytes_untouched():
    junk = b"not-an-mp3-stream"
    assert compact_edge_silence_frames(junk) == junk
