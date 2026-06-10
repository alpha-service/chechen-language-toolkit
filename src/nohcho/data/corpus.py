"""Parallel corpus loading.

Format: UTF-8 TSV, one pair per line: `<source>\t<target>`.
Blank lines and lines starting with `#` are skipped. Malformed lines fail loud.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ParallelPair:
    source: str
    target: str


def load_parallel_tsv(path: str | Path) -> list[ParallelPair]:
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"corpus not found: {path}")

    pairs: list[ParallelPair] = []
    with path.open(encoding="utf-8") as fh:
        for lineno, raw in enumerate(fh, start=1):
            line = raw.rstrip("\n")
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            parts = line.split("\t")
            if len(parts) != 2 or not parts[0].strip() or not parts[1].strip():
                raise ValueError(f"{path}:{lineno}: expected '<source>\\t<target>', got {line!r}")
            pairs.append(ParallelPair(source=parts[0].strip(), target=parts[1].strip()))

    if not pairs:
        raise ValueError(f"corpus {path} contains no usable pairs")
    return pairs
