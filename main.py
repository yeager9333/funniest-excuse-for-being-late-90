#!/usr/bin/env python3
"""Ship the one-line late excuse to the grader's output folder.

This program does exactly one job: read ``entry.txt`` sitting next to it
and drop a byte-identical copy at ``$MAKEFUN_OUTPUT_DIR/entry.txt``.
Standard library only, no network, no clock, no randomness -- so every
run produces the same output.

The excuse itself lives in ``entry.txt``; nothing here hard-codes it.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

SOURCE_NAME = "entry.txt"
DEST_NAME = "entry.txt"
MAX_BYTES = 1 << 20  # 1 MiB ceiling for the entry file.


def die(message: str) -> "NoReturn":
    """Complain loudly on stderr and exit non-zero."""
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(1)


def load_entry(here: Path) -> bytes:
    """Read and sanity-check the entry file, returning its raw bytes."""
    source = here / SOURCE_NAME
    if not source.is_file():
        die(f"{SOURCE_NAME} not found next to main.py")
    blob = source.read_bytes()
    if len(blob) > MAX_BYTES:
        die(f"{SOURCE_NAME} is {len(blob)} bytes, over the 1 MiB cap")
    try:
        text = blob.decode("utf-8")
    except UnicodeDecodeError:
        die(f"{SOURCE_NAME} is not valid UTF-8 plain text")
    if "\x00" in text:
        die(f"{SOURCE_NAME} contains NUL bytes, so it is not plain text")
    if not text.strip():
        die(f"{SOURCE_NAME} is empty or only whitespace")
    return blob


def place_copy(blob: bytes) -> Path:
    """Write the bytes into the output dir and prove the copy matches."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        die("MAKEFUN_OUTPUT_DIR is not set")
    target_dir = Path(out_dir)
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / DEST_NAME
    target.write_bytes(blob)
    if target.read_bytes() != blob:
        die("verification failed: output differs from entry.txt")
    return target


def main() -> int:
    here = Path(__file__).resolve().parent
    blob = load_entry(here)
    target = place_copy(blob)
    print(f"wrote {target} ({len(blob)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
