#!/usr/bin/env python3
"""Entrypoint for news-image-20261126 entry (variant B, 'Tariff Day').

Copies the pre-drawn entry.png into the output directory.
The output directory is taken from MAKEFUN_OUTPUT_DIR when set,
otherwise /output. Python 3.13 standard library only.
"""
import os
import shutil
import sys


PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1024 * 1024  # kit limit: entry image must be <= 1 MiB


def check_source(src: str) -> int:
    """Guard: the entry image must exist, be a PNG, and fit the kit size cap."""
    if not os.path.isfile(src):
        print(f"error: entry image not found: {src}", file=sys.stderr)
        return 1
    size = os.path.getsize(src)
    if size == 0 or size > MAX_BYTES:
        print(f"error: entry image size {size} bytes outside 1..{MAX_BYTES}",
              file=sys.stderr)
        return 1
    with open(src, "rb") as fh:
        if fh.read(len(PNG_MAGIC)) != PNG_MAGIC:
            print("error: entry image is not a PNG file", file=sys.stderr)
            return 1
    return 0


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    rc = check_source(src)
    if rc != 0:
        return rc
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    print(f"copied {src} -> {dst} ({os.path.getsize(dst)} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
