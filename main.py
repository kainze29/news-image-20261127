#!/usr/bin/env python3
"""news-image-20261127 entry program.

The front page for Friday 27 November 2026 is stored in this repository
as news.jpg. Running this program puts an exact copy of that file at
/output/entry.png, where the judge reads it.

Before copying, the program confirms the file is a whole JPEG: it must
begin with the SOI marker, end with the EOI marker, and stay inside the
bounty's 1 MiB ceiling. Nothing is downloaded, nothing is generated at
run time, and the output is identical on every run.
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


def load_image():
    path = os.path.join(REPO_DIR, IMAGE_NAME)
    if not os.path.isfile(path):
        print(f"cannot find {path}", file=sys.stderr)
        return None
    with open(path, "rb") as handle:
        return handle.read()


def looks_like_whole_jpeg(blob):
    return blob.startswith(START_MARKER) and blob.endswith(END_MARKER)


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
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    target = os.path.join(OUTPUT_DIR, OUTPUT_NAME)
    with open(target, "wb") as handle:
        handle.write(blob)
    digest = hashlib.sha256(blob).hexdigest()
    print(f"wrote {target}: {len(blob)} bytes, sha256 {digest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
