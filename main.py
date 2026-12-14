#!/usr/bin/env python3
"""Just Checking the Time.

A phone battery at 3% delivers its verdict for make.fun: one deadpan
line, 25 words or fewer, written to /output/entry.txt.

Why this line, and why it is built the way it is
-------------------------------------------------
The brief asks what a phone battery really thinks of its owner. The
tempting answers are all accusations: you ignore me, you drain me,
you only love me when I am full. Those are true of every battery and
every owner, which is exactly why they are forgettable. A verdict
only lands when it could belong to one specific night.

So the line picks the smallest, most ordinary lie in modern life:
"I am just checking the time." Nobody checks the time for six hours.
The opening clause therefore starts at 9, an innocent hour, when a
glance at the clock still sounds harmless. It ends at 3 a.m., which
needs no explanation at all. The distance between those two times
is the whole story, and the reader fills in every scroll in between
from their own memory. That gap does more work than any adjective.

The middle detail matters just as much. "Watching strangers argue"
is deliberately unglamorous. It is not work, not news, not even a
good video. It is the lowest-value content a person can lose a night
to, and the battery knows it, because the battery paid for it. A
more dramatic detail would let the owner off the hook; this one does
not. Everyone reading it has been that person, in the dark, lit only
by the screen, insisting they will sleep after one more reply.

The closing turn is where the voice flips. "Somehow I'm dying" gives
the battery the dry, exhausted tone of the only witness who cannot
leave. The owner chose every minute of the night; the battery chose
none of it, yet the battery is the one at 3%. The word "somehow"
carries the sarcasm without raising its voice. There is no
exclamation mark, because a battery that has watched this happen a
hundred nights no longer shouts. It just states the facts and dims.

Structure follows that restraint: three short beats, past to present,
cause to consequence. Twenty-one words leave headroom under the
25-word brief, and the spare room is intentional. Padding the line
to use every allowed word would slow the punchline down. Brevity is
not a constraint being obeyed here; it is the deadpan itself.

What this program guarantees
----------------------------
* The judged text is exactly one UTF-8 line, with no trailing
  newline, so what is read is precisely what was written.
* The word count stays inside the 25-word brief.
* The character count stays inside the 1-200 character gate.
* ``--verify`` re-reads the file from disk and re-checks every rule
  against the bytes actually written, not the string in memory.
* ``MAKEFUN_OUTPUT_DIR`` can redirect the output for private test
  runs without touching the default ``/output`` location.
"""

import os
import sys
from dataclasses import dataclass
from pathlib import Path

TITLE = "Just Checking the Time"

# The whole night in one detail: a glance at the clock at 9 that
# became strangers arguing until 3 a.m. The battery, not the owner,
# is dying -- and it has the receipts, because it powered all of it.
LINE = (
    "You picked me up to check the time at 9. It's 3 a.m., "
    "you're watching strangers argue, and somehow I'm dying."
)

# Brief limit: the verdict must fit in 25 words or fewer.
MAX_WORDS = 25

# Gate limits: the entry file must hold between 1 and 200 characters.
MIN_CHARS = 1
MAX_CHARS = 200

# The line is 21 words on purpose. Four spare words keep the ending
# abrupt; spending them would explain a joke that works by not
# explaining itself. This constant documents that choice so a future
# edit does not "improve" the line by filling the allowance.
EXPECTED_WORDS = 21
EXPECTED_CHARS = 109


@dataclass(frozen=True)
class GateReport:
    """Measured facts about a candidate entry line.

    Keeping the measurements in one small immutable record means the
    validator, the verify mode, and the printed summary all read the
    same numbers instead of recounting in three places and drifting.
    """

    words: int
    chars: int
    single_line: bool
    utf8_round_trip: bool

    @property
    def within_word_brief(self) -> bool:
        """True when the word count respects the 25-word brief."""
        return self.words <= MAX_WORDS

    @property
    def within_char_gate(self) -> bool:
        """True when the character count respects the 1-200 gate."""
        return MIN_CHARS <= self.chars <= MAX_CHARS

    @property
    def passes(self) -> bool:
        """True only when every gate rule holds at once."""
        return (
            self.within_word_brief
            and self.within_char_gate
            and self.single_line
            and self.utf8_round_trip
        )


def count_words(line: str) -> int:
    """Count words the way a reader would: split on any whitespace.

    Punctuation stays attached to its word ("a.m.," is one word),
    which matches how the brief's 25-word limit would be judged.
    """
    return len(line.split())


def count_chars(line: str) -> int:
    """Count characters, not bytes, for the 1-200 character gate."""
    return len(line)


def is_single_line(line: str) -> bool:
    """True when the text contains no line-break characters at all.

    Both LF and CR are rejected: a stray carriage return would make
    the judged text differ from the line as authored, even if it
    looked identical on screen.
    """
    return "\n" not in line and "\r" not in line


def survives_utf8(line: str) -> bool:
    """True when the line encodes to UTF-8 and decodes back intact."""
    try:
        return line.encode("utf-8").decode("utf-8") == line
    except (UnicodeEncodeError, UnicodeDecodeError):
        return False


def measure(line: str) -> GateReport:
    """Measure a candidate line once and return the full report."""
    return GateReport(
        words=count_words(line),
        chars=count_chars(line),
        single_line=is_single_line(line),
        utf8_round_trip=survives_utf8(line),
    )


def validate(line: str) -> str:
    """Return the line if it passes the brief and gate, else raise.

    Each failure names the exact rule that broke and the measured
    value, so a rejected edit explains itself instead of failing
    silently at submission time. Checks run cheapest-first and in
    the order a human would debug them: emptiness, shape, size,
    word count, encoding.
    """
    if not line.strip():
        raise ValueError("entry must not be only whitespace")
    if not is_single_line(line):
        raise ValueError("entry must be a single line")
    chars = count_chars(line)
    if not MIN_CHARS <= chars <= MAX_CHARS:
        raise ValueError(
            f"entry must be {MIN_CHARS}-{MAX_CHARS} characters, got {chars}"
        )
    words = count_words(line)
    if words > MAX_WORDS:
        raise ValueError(f"entry must be at most {MAX_WORDS} words, got {words}")
    if not survives_utf8(line):
        raise ValueError("entry must round-trip through UTF-8 unchanged")
    return line


def output_path() -> Path:
    """Where entry.txt goes: MAKEFUN_OUTPUT_DIR if set, else /output.

    The override exists for verification runs in private directories;
    the default is the location the judging harness reads.
    """
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    return Path(out_dir) / "entry.txt"


def write_entry(line: str = LINE) -> Path:
    """Validate, then write the entry with no trailing newline.

    Writing the bare line matters: a trailing newline would become
    part of the judged text and change its character count, so the
    file holds exactly the 109 characters of the verdict itself.
    """
    path = output_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(validate(line), encoding="utf-8")
    return path


def verify(path: Path | None = None) -> GateReport:
    """Re-read the written entry and check it against every rule.

    Verification deliberately starts from the bytes on disk rather
    than trusting the in-memory string. If the write truncated,
    re-encoded, or appended anything, this is where it shows up.
    The re-read text must also match the intended line exactly --
    passing the gate with different words would still be wrong.
    """
    target = path if path is not None else output_path()
    text = target.read_text(encoding="utf-8")
    validate(text)
    if text != LINE:
        raise ValueError("written entry does not match the intended line")
    report = measure(text)
    if report.words != EXPECTED_WORDS or report.chars != EXPECTED_CHARS:
        raise ValueError(
            "written entry drifted from the authored line: "
            f"{report.words} words, {report.chars} characters"
        )
    if not report.passes:
        raise ValueError("written entry fails the gate report")
    return report


def summarise(report: GateReport) -> str:
    """One-line human summary of a passing gate report.

    Kept separate from ``main`` so the wording of the verify output
    lives in exactly one place and can be checked without running
    the whole program end to end.
    """
    shape = "single line" if report.single_line else "multiple lines"
    encoding = "UTF-8" if report.utf8_round_trip else "not UTF-8"
    return (
        f"verify ok: {report.words} words, "
        f"{report.chars} characters, {encoding}, {shape}"
    )


def main(argv: list[str]) -> int:
    """Write the entry, optionally verifying it, and print the line.

    Exit codes: 0 on success, 2 on a usage error. Validation and
    verification failures raise, because a broken entry should stop
    loudly rather than exit quietly with the wrong text on disk.
    """
    if argv and argv != ["--verify"]:
        print("usage: main.py [--verify]", file=sys.stderr)
        return 2
    path = write_entry()
    if argv == ["--verify"]:
        report = verify(path)
        print(summarise(report))
    print(LINE)
    print(f"wrote {len(LINE)} characters to {path}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
