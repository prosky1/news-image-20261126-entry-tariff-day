#!/usr/bin/env python3
"""Entrypoint for the news-image-20261126 entry.

Per RULES.txt: write one image to /output/entry.png (or to the directory
named by MAKEFUN_OUTPUT_DIR when that variable is set). The file must be a
PNG of at most 1 MiB and at most 1024x1024 pixels, and two runs of this
program must write the same bytes. Only the Python standard library is
guaranteed in the grading container, so nothing here imports a third-party
package at module level.

Strategy: when Pillow is importable, re-render the picture through the
bundled draw.py; otherwise fall back to the entry.png shipped beside this
file. Whichever bytes are produced must hash to EXPECTED_SHA256, so both
paths emit byte-identical output. The payload is validated (PNG magic,
IHDR dimensions, size cap, digest) before it is published atomically.
"""

import binascii
import hashlib
import os
import struct
import sys

EXPECTED_SHA256 = "42ec005a020013041d23ca13ea97ea575edc7ee1532caa94e4daf034176b4568"
MAX_BYTES = 1048576  # 1 MiB, per RULES.txt
MAX_SIDE = 1024      # pixels per side, per RULES.txt
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"

HERE = os.path.dirname(os.path.abspath(__file__))


def output_dir():
    """Directory the grader reads entry.png from."""
    return os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"


def bundled_png_path():
    return os.path.join(HERE, "entry.png")


def read_bundled():
    with open(bundled_png_path(), "rb") as fh:
        return fh.read()


def render_fresh(work_dir):
    """Render via draw.py/Pillow into work_dir; return bytes or None.

    Any failure (Pillow absent, draw.py missing, render error) yields None
    so the caller can fall back to the bundled image.
    """
    if HERE not in sys.path:
        sys.path.insert(0, HERE)
    try:
        import draw
    except Exception:
        return None
    scratch = os.path.join(work_dir, ".render-scratch.png")
    try:
        draw.render(scratch)
        with open(scratch, "rb") as fh:
            return fh.read()
    except Exception:
        return None
    finally:
        try:
            os.unlink(scratch)
        except OSError:
            pass


def digest(data):
    return hashlib.sha256(data).hexdigest()


def pick_payload(work_dir):
    """Prefer a fresh render, but only when it matches the target digest."""
    fresh = render_fresh(work_dir)
    if fresh is not None and digest(fresh) == EXPECTED_SHA256:
        return fresh, "render"
    return read_bundled(), "bundled"


def walk_chunks(data):
    """Walk every PNG chunk, verifying CRCs and a terminating IEND.

    RULES.txt requires a whole image: every chunk with its checksum and
    the image data its header describes. A truncated or corrupt stream
    must never reach the output directory.
    """
    pos = len(PNG_MAGIC)
    seen_iend = False
    while pos < len(data):
        if pos + 8 > len(data):
            raise ValueError("truncated chunk header at offset %d" % pos)
        (length,) = struct.unpack(">I", data[pos:pos + 4])
        ctype = data[pos + 4:pos + 8]
        end = pos + 8 + length
        if end + 4 > len(data):
            raise ValueError("chunk %r at offset %d overruns the file"
                             % (ctype, pos))
        (stored_crc,) = struct.unpack(">I", data[end:end + 4])
        actual_crc = binascii.crc32(data[pos + 4:end]) & 0xFFFFFFFF
        if actual_crc != stored_crc:
            raise ValueError("CRC mismatch in chunk %r at offset %d"
                             % (ctype, pos))
        pos = end + 4
        if ctype == b"IEND":
            seen_iend = True
            break
    if not seen_iend:
        raise ValueError("no IEND chunk: the image stream is incomplete")
    if pos != len(data):
        raise ValueError("%d trailing bytes after IEND" % (len(data) - pos))


def check_png(data):
    """Validate the payload against the RULES.txt gate limits."""
    if len(data) > MAX_BYTES:
        raise ValueError("payload is %d bytes, over the 1 MiB cap" % len(data))
    if not data.startswith(PNG_MAGIC):
        raise ValueError("payload does not start with the PNG magic bytes")
    if len(data) < 24 or data[12:16] != b"IHDR":
        raise ValueError("payload has no IHDR chunk where one belongs")
    width, height = struct.unpack(">II", data[16:24])
    if not (1 <= width <= MAX_SIDE and 1 <= height <= MAX_SIDE):
        raise ValueError("dimensions %dx%d exceed the 1024x1024 cap" % (width, height))
    walk_chunks(data)
    if digest(data) != EXPECTED_SHA256:
        raise ValueError("payload digest does not match the expected entry image")
    return width, height


def publish(data, dest_dir):
    """Write data to <dest_dir>/entry.png atomically (temp file + rename)."""
    os.makedirs(dest_dir, exist_ok=True)
    final = os.path.join(dest_dir, "entry.png")
    tmp = os.path.join(dest_dir, ".entry.png.tmp")
    with open(tmp, "wb") as fh:
        fh.write(data)
    os.replace(tmp, final)
    return final


def main():
    dest_dir = output_dir()
    os.makedirs(dest_dir, exist_ok=True)
    data, source = pick_payload(dest_dir)
    width, height = check_png(data)
    path = publish(data, dest_dir)
    print("wrote %s (%s, %dx%d, %d bytes, sha256 %s)"
          % (path, source, width, height, len(data), digest(data)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
