#!/usr/bin/env python3
from __future__ import annotations
import csv, gzip, hashlib, json, statistics
from pathlib import Path
import networkx as nx

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SNAP = HERE / "scratch_snapshot"
BASE = HERE / "e1_baseline.csv"
FRAME_COUNT = 300

def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()

def load_frame(path: Path) -> nx.Graph:
    # The snapshot is JSONL, with one graph per frame.
    return nx.Graph(json.loads(line) for line in [])

def read_frames(path: Path) -> list[nx.Graph]:
    frames = []
    with gzip.open(path, "rt", encoding="utf-8") as f:
        for line in f:
            row = json.loads(line)
            g = nx.Graph()
            g.add_nodes_from(row["nodes"])
            g.add_edges_from(tuple(edge) for edge in row["edges"])
            frames.append(g)
    if len(frames) != FRAME_COUNT:
        raise RuntimeError(f"wrong frame count in {path}: {len(frames)}")
    return frames

def pair_uptime(frame: nx.Graph, pairs: list[tuple[int, int]]) -> dict[tuple[int, int], bool]:
    # A pair is usable when at least one shortest path exists in the frame.
    connected = dict(nx.all_pairs_shortest_path_length(frame))
    return {(u, v): v in connected.get(u, {}) for u, v in pairs}

def main() -> None:
    with (ROOT / "simple-graph-experiments-v2/alpha/A1/results/edge_lists/geodesic_N42_r1.csv").open() as f:
        edge_rows = list(csv.DictReader(f))
    static_edges = {(min(int(r["u"]), int(r["v"])), max(int(r["u"]), int(r["v"]))) for r in edge_rows}
    pairs = [(u, v) for u in range(42) for v in range(u + 1, 42)]
    if len(pairs) != 861 or len(static_edges) != 120:
        raise RuntimeError("unexpected geodesic N=42 skeleton")
    baseline = list(csv.DictReader(BASE.open()))
    detail = []
    summary = []
    for index, row in enumerate(baseline, 1):
        path = SNAP / f"{row['row_id']}.jsonl.gz"
        if not path.exists():
            raise FileNotFoundError(path)
        frames = read_frames(path)
        counts = {pair: 0 for pair in pairs}
        for frame in frames:
            usable = pair_uptime(frame, pairs)
            for pair, ok in usable.items():
                counts[pair] += int(ok)
        values = [counts[pair] / FRAME_COUNT for pair in pairs]
        for (u, v), value in zip(pairs, values):
            detail.append({"row_id": row["row_id"], "pi": row["pi"], "L": row["L"], "u": u, "v": v, "uptime": value})
        ordered = sorted(values)
        q = lambda p: ordered[round(p * (len(ordered) - 1))]
        summary.append({
            "row_id": row["row_id"], "pi": row["pi"], "L": row["L"], "A_over_N": row["an"],
            "registered_pair_uptime": row["probe_uptime"], "pair_count": len(pairs),
            "min_uptime": min(values), "p05_uptime": q(.05), "p25_uptime": q(.25),
            "median_uptime": q(.5), "mean_uptime": statistics.mean(values),
            "p75_uptime": q(.75), "p95_uptime": q(.95), "max_uptime": max(values),
        })
        print(f"progress {index}/{len(baseline)} cells ({index / len(baseline):.0%})", flush=True)
    for name, rows in (("e_multipair_sr.csv", summary), ("e_multipair_pair_uptime.csv", detail)):
        with (HERE / name).open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=sorted({key for row in rows for key in row}))
            writer.writeheader(); writer.writerows(rows)
    print(json.dumps({"cells": len(summary), "pairs_per_cell": len(pairs), "static_edges": len(static_edges)}, indent=2))

if __name__ == "__main__":
    main()
