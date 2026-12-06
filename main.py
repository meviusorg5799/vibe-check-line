#!/usr/bin/env python3
"""Write the Vibe Check entry line to the output directory.

Reads entry.txt beside this script, validates it against the gate
(UTF-8, 1-199 characters, not only whitespace, single line), and writes
it with a trailing newline to /output/entry.txt, or to
$MAKEFUN_OUTPUT_DIR/entry.txt when that variable is set.
"""

import os
import sys
from pathlib import Path


def fail(message: str) -> "SystemExit":
    print(f"error: {message}", file=sys.stderr)
    return SystemExit(1)


def main() -> int:
    source = Path(__file__).parent / "entry.txt"
    if not source.is_file():
        raise fail(f"source entry not found: {source}")

    try:
        text = source.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        raise fail(f"source entry is not valid UTF-8: {exc}")

    # Strip one trailing newline (and a CR before it) so the shipped file
    # may end with a line terminator; anything else stays as-is.
    if text.endswith("\r\n"):
        text = text[:-2]
    elif text.endswith("\n") or text.endswith("\r"):
        text = text[:-1]

    if "\n" in text or "\r" in text:
        raise fail("entry must be a single line")
    if not text.strip():
        raise fail("entry must not be empty or only whitespace")
    if not 1 <= len(text) <= 199:
        raise fail(f"entry must be 1-199 characters, got {len(text)}")
    # Reject control characters (tabs included): the gate reads the file as
    # one plain text line, so anything unprintable is almost certainly a
    # corrupted source rather than intended content.
    bad = [c for c in text if ord(c) < 0x20 or ord(c) == 0x7F]
    if bad:
        raise fail(f"entry contains control character U+{ord(bad[0]):04X}")

    payload = (text + "\n").encode("utf-8")
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    # Write bytes, not text, so the output is identical on every platform
    # (no newline translation, no locale encoding surprises).
    (out_dir / "entry.txt").write_bytes(payload)
    print(f"wrote {len(payload)} bytes ({len(text)} characters) to {out_dir / 'entry.txt'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
