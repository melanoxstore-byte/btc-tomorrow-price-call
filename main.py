#!/usr/bin/env python3
"""Write tomorrow's BTC call to /output/entry.txt.

Usage:
    python3 main.py

Writes exactly two sentences (311 characters) and nothing else.
The call is guarded by the gate invariant: if it ever leaves the
1-400 character window, or stops being exactly two sentences, the
program refuses to write it instead of silently emitting an invalid
entry.

The output directory can be overridden for local testing with the
BTC_OUTPUT_DIR environment variable; the grader runs with the
default, /output.
"""

import os
import sys
from pathlib import Path

MAX_CHARS = 400

CALL = (
    "Tomorrow BTC breaks $48,770 and runs to $50,000 as the Fed delivers "
    "its fully priced quarter-point hike on 9 December and traders buy "
    "the relief that its 2027 projections add no further hikes. "
    "Dead on an hourly close below $46,200, the floor of the post-crash "
    "range, which instead reopens the $40,800 crash low."
)

OUTPUT_DIR = Path(os.environ.get("BTC_OUTPUT_DIR", "/output"))


def main() -> int:
    if not 1 <= len(CALL) <= MAX_CHARS:
        print(
            f"error: call is {len(CALL)} chars, must be 1-{MAX_CHARS}",
            file=sys.stderr,
        )
        return 1
    if CALL.count(".") != 2:
        print("error: call must be exactly two sentences", file=sys.stderr)
        return 1
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    out = OUTPUT_DIR / "entry.txt"
    out.write_text(CALL, encoding="utf-8")
    os.chmod(out, 0o644)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
