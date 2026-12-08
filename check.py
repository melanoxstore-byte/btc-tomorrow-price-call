#!/usr/bin/env python3
"""Check that main.py meets the bounty gate.

Gate checked (sealed scorer, RULES.txt):
  1. main.py exits successfully, from any working directory.
  2. /output/entry.txt is UTF-8 text of 1 to 400 characters.
  3. The text is not only white space, and is one or two sentences.
  4. Two runs produce byte-identical output (deterministic).

Plus the brief's own requirements, checked locally:
  5. The call names tomorrow, BTC, a direction with a price path,
     one catalyst, and an exact invalidation price.
  6. The invalidation is a concrete dollar price, not a vague direction.

Local runs use a temporary output directory via BTC_OUTPUT_DIR,
since /output belongs to the grader's sandbox.

Usage:
    python3 check.py
"""

import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

MAX_CHARS = 400

EXPECTED = (
    "Tomorrow BTC breaks $48,770 and runs to $50,000 as the Fed delivers "
    "its fully priced quarter-point hike on 9 December and traders buy "
    "the relief that its 2027 projections add no further hikes. "
    "Dead on an hourly close below $46,200, the floor of the post-crash "
    "range, which instead reopens the $40,800 crash low."
)


def run_main(outdir: Path) -> subprocess.CompletedProcess:
    here = Path(__file__).resolve().parent
    env = dict(os.environ, BTC_OUTPUT_DIR=str(outdir))
    return subprocess.run(
        [sys.executable, str(here / "main.py")],
        capture_output=True,
        text=True,
        env=env,
        check=False,
    )


def main() -> int:
    here = Path(__file__).resolve().parent
    with tempfile.TemporaryDirectory() as d1, tempfile.TemporaryDirectory() as d2:
        r1 = run_main(Path(d1))
        r2 = run_main(Path(d2))
        if r1.returncode != 0 or r2.returncode != 0:
            print(f"FAIL: main.py exited {r1.returncode}/{r2.returncode}")
            print(r1.stderr, end="")
            print(r2.stderr, end="")
            return 1
        if r1.stderr or r2.stderr:
            print(f"FAIL: main.py wrote to stderr: {r1.stderr!r} {r2.stderr!r}")
            return 1
        b1 = (Path(d1) / "entry.txt").read_bytes()
        b2 = (Path(d2) / "entry.txt").read_bytes()
        if b1 != b2:
            print("FAIL: two runs produced different output (not deterministic)")
            return 1
        text = b1.decode("utf-8")
        if text != EXPECTED:
            print("FAIL: output differs from the expected call")
            print(f"got:      {text!r}")
            print(f"expected: {EXPECTED!r}")
            return 1

    if not 1 <= len(text) <= MAX_CHARS:
        print(f"FAIL: call is {len(text)} chars, must be 1-{MAX_CHARS}")
        return 1
    if not text.strip():
        print("FAIL: call is only white space")
        return 1
    if text.count(".") != 2:
        print(f"FAIL: expected exactly 2 sentences, got {text.count('.')} periods")
        return 1
    for needle in ("Tomorrow", "BTC", "$50,000", "Fed", "$46,200"):
        if needle not in text:
            print(f"FAIL: call is missing {needle!r}")
            return 1
    if not re.search(r"\$\d{2},\d{3}", text):
        print("FAIL: no concrete dollar invalidation price found")
        return 1

    print(f"OK: 2 sentences, {len(text)} chars (limit {MAX_CHARS}), deterministic")
    print(f"OK: {text}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
