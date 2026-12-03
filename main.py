"""Cutest Kitten Picture Showdown entry.

Ships one pre-rendered, AI-generated kitten picture (kitten.jpg, 1024x1024)
and copies it to $MAKEFUN_OUTPUT_DIR/entry.png (falling back to /output).
The grader image has no Pillow, so this program uses only the standard
library: it reads the JPEG/PNG header bytes itself to check the picture
is whole, 1024 by 1024, and at most 1 MiB before writing it out.
"""

import os
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "kitten.jpg"
MAX_BYTES = 1_048_576
WANT_W, WANT_H = 1024, 1024


def png_size(data):
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    if len(data) < 33 or data[12:16] != b"IHDR":
        raise ValueError("not a whole PNG: bad IHDR")
    w, h = struct.unpack(">II", data[16:24])
    return w, h


def jpeg_size(data):
    if data[:2] != b"\xff\xd8":
        return None
    if data[-2:] != b"\xff\xd9":
        raise ValueError("not a whole JPEG: missing trailing EOI marker")
    i = 2
    while i + 9 < len(data):
        if data[i] != 0xFF:
            raise ValueError("not a whole JPEG: bad marker")
        marker = data[i + 1]
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            i += 2
            continue
        seg_len = struct.unpack(">H", data[i + 2:i + 4])[0]
        if marker in (0xC0, 0xC1, 0xC2):
            h, w = struct.unpack(">HH", data[i + 5:i + 9])
            return w, h
        i += 2 + seg_len
    raise ValueError("not a whole JPEG: no SOF frame found")


def main():
    data = SOURCE.read_bytes()
    if not data:
        raise ValueError("kitten.jpg is empty")
    if len(data) > MAX_BYTES:
        raise ValueError(f"kitten.jpg is {len(data)} bytes, over the 1 MiB cap")
    size = png_size(data) or jpeg_size(data)
    if size is None:
        raise ValueError("kitten.jpg is neither a whole PNG nor a whole JPEG")
    if size != (WANT_W, WANT_H):
        raise ValueError(f"kitten.jpg is {size[0]}x{size[1]}, not 1024x1024")
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / "entry.png"
    out.write_bytes(data)
    if out.read_bytes() != data:
        raise ValueError("entry.png does not match kitten.jpg byte for byte")
    print(f"wrote {out} ({len(data)} bytes, {size[0]}x{size[1]})")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        raise SystemExit(1)
