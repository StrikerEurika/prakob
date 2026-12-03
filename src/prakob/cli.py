"""Command-line interface for Prakob (ប្រកប)."""

from __future__ import annotations

import argparse
import json
import sys

from prakob.engine import spell_text
from prakob.tables import EXAMPLE_WORDS


def _ensure_utf8_stdout() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    _ensure_utf8_stdout()
    parser = argparse.ArgumentParser(
        prog="prakob",
        description="Khmer syllable decomposition and TTS spelling template engine (ប្រកប).",
    )
    sub = parser.add_subparsers(dest="command")

    spell_cmd = sub.add_parser("spell", help="Decompose Khmer text and print template output.")
    spell_cmd.add_argument("text", help="Khmer word or phrase to spell")
    spell_cmd.add_argument("--json", action="store_true", help="Print full structured JSON")
    spell_cmd.add_argument("--ssml", action="store_true", help="Print generated SSML")

    serve_cmd = sub.add_parser("serve", help="Run the FastAPI web prototype.")
    serve_cmd.add_argument("--host", default="127.0.0.1", help="Bind host (default: 127.0.0.1)")
    serve_cmd.add_argument("--port", type=int, default=8000, help="Bind port (default: 8000)")
    serve_cmd.add_argument("--reload", action="store_true", help="Enable auto-reload")

    sub.add_parser("examples", help="Run the engine on the built-in benchmark examples.")

    args = parser.parse_args(argv)

    if args.command == "serve":
        import uvicorn

        uvicorn.run("prakob.api:app", host=args.host, port=args.port, reload=args.reload)
        return 0

    if args.command == "examples":
        for item in EXAMPLE_WORDS:
            res = spell_text(item["word"])
            print(f"[{item['category']}] {item['word']} ({item['meaning']})")
            print(f"  -> {res['full_tts_text']}")
        return 0

    if args.command == "spell":
        res = spell_text(args.text)
        if args.json:
            print(json.dumps(res, ensure_ascii=False, indent=2))
        elif args.ssml:
            print(res["ssml"])
        else:
            print(f"Input:      {res['input']}")
            print(f"Normalized: {res['normalized']}")
            print(f"TTS Text:   {res['full_tts_text']}")
        return 0

    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
