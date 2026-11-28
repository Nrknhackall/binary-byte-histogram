"""Compute a streaming histogram and Shannon entropy for binary files."""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Iterable


def analyze_chunks(chunks: Iterable[bytes]) -> dict[str, object]:
    counts = [0] * 256
    total = 0
    for chunk in chunks:
        for value in chunk:
            counts[value] += 1
            total += 1
    entropy = 0.0
    if total:
        entropy = -sum((count / total) * math.log2(count / total) for count in counts if count)
    return {
        "totalBytes": total,
        "uniqueByteValues": sum(count > 0 for count in counts),
        "entropyBitsPerByte": entropy,
        "counts": counts,
    }


def analyze_file(path: Path, chunk_size: int = 64 * 1024) -> dict[str, object]:
    if chunk_size < 1:
        raise ValueError("chunk size must be positive")
    def chunks():
        with path.open("rb") as stream:
            while data := stream.read(chunk_size):
                yield data
    result = analyze_chunks(chunks())
    result["file"] = path.name
    result["chunkSize"] = chunk_size
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Stream a binary file into a 256-value byte histogram.")
    parser.add_argument("file", type=Path, help="binary file to analyze")
    parser.add_argument("--chunk-size", type=int, default=64 * 1024, help="read buffer size in bytes")
    args = parser.parse_args(argv)
    try:
        result = analyze_file(args.file, args.chunk_size)
    except (OSError, ValueError) as exc:
        print(f"binary-byte-histogram: {exc}", file=sys.stderr)
        return 2
    json.dump(result, sys.stdout, ensure_ascii=True, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
