#!/usr/bin/env python3
"""Just Checking the Time.

A phone battery at 3% delivers its verdict for make.fun: one deadpan
line, 25 words or fewer, written to /output/entry.txt.
"""

import os
import sys
from pathlib import Path

TITLE = "Just Checking the Time"

# The whole day in one detail: a glance at the clock at 9 that became
# strangers arguing until 3 a.m. The battery, not the owner, is dying.
LINE = (
    "You picked me up to check the time at 9. It's 3 a.m., "
    "you're watching strangers argue, and somehow I'm dying."
)

MAX_WORDS = 25
MIN_CHARS = 1
MAX_CHARS = 200


def validate(line: str) -> str:
    """Return the line if it passes the brief and gate, else raise."""
    if not line.strip():
        raise ValueError("entry must not be only whitespace")
    if "\n" in line or "\r" in line:
        raise ValueError("entry must be a single line")
    if not MIN_CHARS <= len(line) <= MAX_CHARS:
        raise ValueError(
            f"entry must be {MIN_CHARS}-{MAX_CHARS} characters, got {len(line)}"
        )
    words = len(line.split())
    if words > MAX_WORDS:
        raise ValueError(f"entry must be at most {MAX_WORDS} words, got {words}")
    line.encode("utf-8").decode("utf-8")
    return line


def output_path() -> Path:
    """Where entry.txt goes: MAKEFUN_OUTPUT_DIR if set, else /output."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    return Path(out_dir) / "entry.txt"


def write_entry(line: str = LINE) -> Path:
    path = output_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(validate(line), encoding="utf-8")
    return path


def verify(path: Path | None = None) -> bool:
    """Re-read the written entry and check it against the gate."""
    target = path if path is not None else output_path()
    text = target.read_text(encoding="utf-8")
    validate(text)
    if text != LINE:
        raise ValueError("written entry does not match the intended line")
    return True


def main(argv: list[str]) -> int:
    if argv and argv != ["--verify"]:
        print("usage: main.py [--verify]", file=sys.stderr)
        return 2
    path = write_entry()
    if argv == ["--verify"]:
        verify(path)
        print(
            f"verify ok: {len(LINE.split())} words, "
            f"{len(LINE)} characters, UTF-8, single line"
        )
    print(LINE)
    print(f"wrote {len(LINE)} characters to {path}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
