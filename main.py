#!/usr/bin/env python3
"""Write the mannequin apology line to the entry file."""

import os
import sys
import tempfile
from pathlib import Path

LINE = (
    "I once apologized to a mannequin I bumped into, then felt snubbed "
    "when it didn't say \"no worries.\""
)


def encoded_line() -> bytes:
    # The entry is a single visible line within the allowed length.
    if not 1 <= len(LINE) <= 250:
        raise ValueError("entry length is outside 1-250 characters")
    if not LINE.strip():
        raise ValueError("entry must not be only whitespace")
    if "\n" in LINE or "\r" in LINE:
        raise ValueError("entry must fit on one line")
    if any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in LINE):
        raise ValueError("entry must not contain control characters")
    return (LINE + "\n").encode("utf-8")


def destination() -> Path:
    root = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    return Path(root).expanduser() / "entry.txt"


def publish(path: Path, data: bytes) -> None:
    """Replace the entry atomically so no reader sees a partial file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, staging = tempfile.mkstemp(dir=path.parent, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(staging, 0o644)
        os.replace(staging, path)
    except BaseException:
        Path(staging).unlink(missing_ok=True)
        raise


def verify(path: Path, data: bytes) -> None:
    if path.read_bytes() != data:
        raise OSError("written entry does not match the intended bytes")
    if path.stat().st_mode & 0o777 != 0o644:
        raise OSError("written entry does not have mode 0644")


def main() -> int:
    data = encoded_line()
    path = destination()
    publish(path, data)
    verify(path, data)
    return 0


if __name__ == "__main__":
    sys.exit(main())
