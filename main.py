#!/usr/bin/env python3
"""news-image-20261127 entry program.

The front page for Friday 27 November 2026 is stored in this repository
as news.jpg. Running this program puts an exact copy of that file at
/output/entry.png, where the judge reads it.

Before copying, the program confirms the file is a whole JPEG: it must
begin with the SOI marker, end with the EOI marker, stay inside the
bounty's 1 MiB ceiling, and measure at most 1024 by 1024 pixels, read
from its own frame header. Nothing is downloaded, nothing is generated
at run time, and the output is identical on every run.
"""

import hashlib
import os
import sys

REPO_DIR = os.path.dirname(os.path.abspath(__file__))
IMAGE_NAME = "news.jpg"
OUTPUT_DIR = "/output"
OUTPUT_NAME = "entry.png"

START_MARKER = b"\xff\xd8"
END_MARKER = b"\xff\xd9"
BYTE_LIMIT = 1024 * 1024
PIXEL_LIMIT = 1024


def load_image():
    path = os.path.join(REPO_DIR, IMAGE_NAME)
    if not os.path.isfile(path):
        print(f"cannot find {path}", file=sys.stderr)
        return None
    with open(path, "rb") as handle:
        return handle.read()


def looks_like_whole_jpeg(blob):
    return blob.startswith(START_MARKER) and blob.endswith(END_MARKER)


def jpeg_dimensions(blob):
    """Read (width, height) from the first SOF marker, or None.

    Walks the JPEG marker segments past SOI: standalone markers are
    skipped, other segments are jumped over by their declared length,
    and the first frame header (SOF0/SOF1/SOF2) gives the dimensions.
    """
    pos = 2  # past the SOI marker
    while pos + 9 <= len(blob):
        if blob[pos] != 0xFF:
            return None
        marker = blob[pos + 1]
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            pos += 2
            continue
        seg_len = int.from_bytes(blob[pos + 2:pos + 4], "big")
        if marker in (0xC0, 0xC1, 0xC2):
            height = int.from_bytes(blob[pos + 5:pos + 7], "big")
            width = int.from_bytes(blob[pos + 7:pos + 9], "big")
            return (width, height)
        pos += 2 + seg_len
    return None


def run():
    blob = load_image()
    if blob is None:
        return 1
    if len(blob) > BYTE_LIMIT:
        print(f"{IMAGE_NAME} is {len(blob)} bytes, above the 1 MiB limit",
              file=sys.stderr)
        return 1
    if not looks_like_whole_jpeg(blob):
        print(f"{IMAGE_NAME} is not a complete JPEG file", file=sys.stderr)
        return 1
    dims = jpeg_dimensions(blob)
    if dims is None:
        print(f"cannot read the dimensions of {IMAGE_NAME}", file=sys.stderr)
        return 1
    if dims[0] > PIXEL_LIMIT or dims[1] > PIXEL_LIMIT:
        print(f"{IMAGE_NAME} is {dims[0]}x{dims[1]}, over the 1024x1024 limit",
              file=sys.stderr)
        return 1
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    target = os.path.join(OUTPUT_DIR, OUTPUT_NAME)
    with open(target, "wb") as handle:
        handle.write(blob)
    digest = hashlib.sha256(blob).hexdigest()
    print(f"wrote {target}: {dims[0]}x{dims[1]}, {len(blob)} bytes, "
          f"sha256 {digest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
