#!/usr/bin/env python3
"""Build Amendment 10's registered 420-frame dense replay inputs.

Historical BP0 JSONL sources are read-only. Each output is the first 120
source frames followed by all 300 source frames, for 420 frames at 1 fps.
"""
from __future__ import annotations

import csv
import gzip
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SOURCE_ROOT = ROOT / "alpha" / "BP0" / "amendment_2" / "traces"
SELECTION = ROOT / "alpha" / "BP0" / "amendment_5" / "selection.csv"
OUT = Path(__file__).resolve().parent / "inputs"
MAPPING = Path(__file__).resolve().parent / "frame_mapping.csv"
N = 42
WARMUP = 120
TRACE = 300


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def load_frames(path: Path) -> list[dict]:
    with gzip.open(path, "rt", encoding="utf-8") as stream:
        frames = [json.loads(line) for line in stream if line.strip()]
    if len(frames) != TRACE:
        raise ValueError(f"{path}: expected {TRACE} frames, found {len(frames)}")
    return frames


def matrix(frame: dict) -> list[list[int]]:
    edges = {tuple(sorted(edge)) for edge in frame["edges"]}
    return [[int(i != j and (i, j) in edges) for j in range(N)] for i in range(N)]


def write_csv(path: Path, frames: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow([f"Node_{i}" for i in range(N)])
        for index, frame in enumerate(frames):
            writer.writerows(matrix(frame))
            if index != len(frames) - 1:
                writer.writerow([])


def main() -> None:
    selection = list(csv.DictReader(SELECTION.open(newline="", encoding="utf-8")))
    rows = []
    for selected in selection:
        trace_id = selected["trace_id"]
        source = SOURCE_ROOT / trace_id / "frames.jsonl.gz"
        if not source.is_file():
            raise FileNotFoundError(source)
        frames = load_frames(source)
        output_frames = frames[:WARMUP] + frames
        output = OUT / f"{trace_id}__F420.csv"
        write_csv(output, output_frames)
        rows.append({
            "trace_id": trace_id,
            "source": str(source.relative_to(ROOT)),
            "source_sha256": sha(source),
            "source_frames": TRACE,
            "warmup_frames": WARMUP,
            "trace_frames": TRACE,
            "output": str(output.relative_to(ROOT)),
            "output_frames": len(output_frames),
            "output_sha256": sha(output),
            "construction": "source[0:120] + source[0:300]",
        })
    with MAPPING.open("w", newline="", encoding="utf-8") as stream:
        fields = list(rows[0])
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"built {len(rows)} inputs; {WARMUP + TRACE} frames each")


if __name__ == "__main__":
    main()
