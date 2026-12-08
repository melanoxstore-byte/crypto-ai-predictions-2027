#!/usr/bin/env python3
"""Check that main.py meets the bounty gate.

Gate checked (sealed scorer, RULES.txt):
  1. main.py exits successfully, from any working directory.
  2. /output/entry.txt is UTF-8 text of 1 to 200 characters.
  3. The text is not only white space, and is a single line.
  4. Two runs produce byte-identical output (deterministic).

Local runs use a temporary output directory via PREDICTION_OUTPUT_DIR,
since /output belongs to the grader's sandbox.

Usage:
    python3 check.py
"""

import os
import subprocess
import sys
import tempfile
from pathlib import Path

MAX_CHARS = 200

EXPECTED = (
    "By December 2027, AI agents will sign more stablecoin payments "
    "than humans do, and the biggest payer on-chain will be software, "
    "not a person."
)


def run_once(out_dir: Path) -> Path:
    env = dict(os.environ, PREDICTION_OUTPUT_DIR=str(out_dir))
    here = Path(__file__).resolve().parent
    result = subprocess.run(
        [sys.executable, str(here / "main.py")],
        capture_output=True,
        text=True,
        env=env,
        check=False,
    )
    if result.returncode != 0:
        print(f"FAIL: main.py exited with code {result.returncode}")
        print(result.stderr, end="")
        sys.exit(1)
    if result.stderr:
        print(f"FAIL: main.py wrote to stderr: {result.stderr!r}")
        sys.exit(1)
    entry = out_dir / "entry.txt"
    if not entry.is_file():
        print("FAIL: main.py wrote no entry.txt")
        sys.exit(1)
    return entry


def main() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        first = run_once(Path(tmp) / "run1").read_bytes()
        second = run_once(Path(tmp) / "run2").read_bytes()

    if first != second:
        print("FAIL: two runs produced different output")
        return 1

    try:
        text = first.decode("utf-8")
    except UnicodeDecodeError:
        print("FAIL: entry.txt is not UTF-8 text")
        return 1

    body = text[:-1] if text.endswith("\n") else text
    if text.endswith("\n\n") or "\n" in body:
        print("FAIL: entry.txt must be exactly one line")
        return 1
    if not 1 <= len(body) <= MAX_CHARS:
        print(f"FAIL: line is {len(body)} chars, must be 1-{MAX_CHARS}")
        return 1
    if not body.strip():
        print("FAIL: line is only white space")
        return 1
    if body != EXPECTED:
        print(f"FAIL: line differs from the intended prediction:\n{body!r}")
        return 1

    print(f"OK: 1 line, {len(body)} chars (gate 1-{MAX_CHARS}), deterministic")
    print(f"OK: {body}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
