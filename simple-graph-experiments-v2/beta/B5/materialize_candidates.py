#!/usr/bin/env python3
"""Materialize the registered B5 Y/E candidate pools; never launches ns-3."""
from __future__ import annotations

import csv
import gzip
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

import networkx as nx

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
A1 = ROOT / "J2" / "simple-graph-experiments-v2" / "alpha" / "A1" / "results"
PIN = ROOT / "simple-graph-experiments-v2" / "simple-graph-experiments-v2" / "alpha" / "A0R2" / "YaDyGaGa"
# The workspace has the pinned copy under the canonical Alpha tree.
if not PIN.is_dir():
    PIN = ROOT / "J2" / "simple-graph-experiments-v2" / "alpha" / "A0R2" / "YaDyGaGa"
OUT = HERE / "candidate_inputs"
F = 300
FAMILIES = ("geodesic", "rgg", "ws", "er", "ba")
SIZES = (42, 92, 162)
Y_LEVELS = tuple(round(i / 10, 1) for i in range(1, 11))
E_PI = (0.3, 0.5, 0.7, 0.9)
E_L = (2.0, 4.0, 8.0, 16.0)

spec = importlib.util.spec_from_file_location("bp0_reference", ROOT / "J2" / "alpha" / "BP0" / "run_bp0.py")
if spec is None or spec.loader is None:
    raise RuntimeError("cannot load BP0 metric reference")
reference = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reference)
reference.YROOT = PIN
reference.F = F
sys.path.insert(0, str(PIN))


def sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def graphs():
    cov = {r["graph_id"]: r for r in csv.DictReader((A1 / "graph_covariates.csv").open())}
    for family in FAMILIES:
        for size in SIZES:
            graph_id = f"{family}_N{size}_r1"
            graph = nx.Graph()
            graph.add_nodes_from(range(size))
            with (A1 / "edge_lists" / f"{graph_id}.csv").open(newline="") as stream:
                for row in csv.DictReader(stream):
                    graph.add_edge(int(row["u"]), int(row["v"]))
            if graph.number_of_nodes() != size or not nx.is_connected(graph):
                raise RuntimeError(f"invalid graph input: {graph_id}")
            yield family, size, graph_id, graph, int(cov[graph_id]["probe_S"]), int(cov[graph_id]["probe_R"]), sha(A1 / "edge_lists" / f"{graph_id}.csv")


def write_frames(path: Path, frames):
    path.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(path, "wt", encoding="utf-8") as stream:
        for index, graph in enumerate(frames):
            edges = sorted([min(u, v), max(u, v)] for u, v in graph.edges())
            stream.write(json.dumps({"frame": index, "nodes": list(graph.nodes()), "edges": edges}, separators=(",", ":")) + "\n")


def main():
    if OUT.exists() and any(OUT.iterdir()):
        raise RuntimeError(f"refusing to overwrite non-empty candidate directory: {OUT}")
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    for family, size, graph_id, graph, source, destination, graph_hash in graphs():
        print(f"starting {graph_id}", flush=True)
        for life in Y_LEVELS:
            for stability in Y_LEVELS:
                for persistency in Y_LEVELS:
                    row_id = f"Y_{graph_id}_{life:.1f}_{stability:.1f}_{persistency:.1f}_0.5_42"
                    record = {"row_id": row_id, "source_class": "Y", "generator": "YaDyGaGa", "family": family, "N": size, "graph_id": graph_id, "graph_sha256": graph_hash, "path_life": life, "stability": stability, "persistency": persistency, "p_edge": 0.5, "seed": 42}
                    try:
                        frames, status = reference.gen_y(family, graph, source, destination, life, stability, persistency, 0.5, 42)
                        record["status"] = status
                        if frames is not None:
                            metrics = reference.metric_trace(frames, (source, destination))
                            record.update(metrics)
                            frame_path = OUT / "Y" / f"{row_id}.jsonl.gz"
                            write_frames(frame_path, frames)
                            record["frame_path"] = str(frame_path.relative_to(HERE))
                            record["frame_sha256"] = sha(frame_path)
                    except Exception as exc:
                        record.update({"status": "failed_exception", "reason": repr(exc)})
                    rows.append(record)
        for pi in E_PI:
            for duration in E_L:
                row_id = f"E_{graph_id}_{pi:.1f}_{duration:g}_42"
                record = {"row_id": row_id, "source_class": "E", "generator": "edge_markovian", "family": family, "N": size, "graph_id": graph_id, "graph_sha256": graph_hash, "pi": pi, "mean_up_duration": duration, "seed": 42}
                try:
                    frames, status, durations = reference.gen_e(graph, source, destination, pi, duration, 42)
                    record["status"] = status
                    record["edge_realized_up_durations"] = json.dumps(durations)
                    if frames is not None:
                        record.update(reference.metric_trace(frames, (source, destination)))
                        frame_path = OUT / "E" / f"{row_id}.jsonl.gz"
                        write_frames(frame_path, frames)
                        record["frame_path"] = str(frame_path.relative_to(HERE))
                        record["frame_sha256"] = sha(frame_path)
                except Exception as exc:
                    record.update({"status": "failed_exception", "reason": repr(exc)})
                rows.append(record)
        print(f"finished {graph_id}; rows={len(rows)}", flush=True)
    fields = sorted({key for row in rows for key in row})
    with (HERE / "candidate_ledger.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore")
        writer.writeheader(); writer.writerows(rows)
    print(json.dumps({"rows": len(rows), "y_rows": 15000, "e_rows": 240, "ns3_started": False}, indent=2))


if __name__ == "__main__":
    main()
