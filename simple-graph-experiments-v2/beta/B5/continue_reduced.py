#!/usr/bin/env python3
"""Resumable B5 generator-only continuation for N=42 and N=92."""
from __future__ import annotations
import csv, gzip, hashlib, importlib.util, json, sys
from pathlib import Path
import networkx as nx

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3] / "J2"
A1 = REPO / "simple-graph-experiments-v2" / "alpha" / "A1" / "results"
PIN = REPO / "simple-graph-experiments-v2" / "simple-graph-experiments-v2" / "alpha" / "A0R2" / "YaDyGaGa"
if not PIN.is_dir():
    PIN = REPO / "simple-graph-experiments-v2" / "alpha" / "A0R2" / "YaDyGaGa"
REFERENCE_PATH = REPO / "alpha" / "BP0" / "run_bp0.py"
OUT = HERE / "candidate_inputs_reduced"
LEDGER = HERE / "candidate_ledger_reduced.jsonl"
F = 300
FAMILIES = ("geodesic", "rgg", "ws", "er", "ba")
SIZES = (42, 92)
Y_LEVELS = tuple(round(i / 10, 1) for i in range(1, 11))
E_PI = (0.3, 0.5, 0.7, 0.9)
E_L = (2.0, 4.0, 8.0, 16.0)
RUN_Y = False  # B5 E-only clean continuation; existing Y rows remain read-only.

spec = importlib.util.spec_from_file_location("bp0_reference_reduced", REFERENCE_PATH)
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


def load_graphs():
    cov_path = A1 / "graph_covariates.csv"
    with cov_path.open(newline="", encoding="utf-8") as stream:
        cov = {row["graph_id"]: row for row in csv.DictReader(stream)}
    for family in FAMILIES:
        for size in SIZES:
            graph_id = f"{family}_N{size}_r1"
            edge_path = A1 / "edge_lists" / f"{graph_id}.csv"
            graph = nx.Graph(); graph.add_nodes_from(range(size))
            with edge_path.open(newline="", encoding="utf-8") as stream:
                for row in csv.DictReader(stream):
                    graph.add_edge(int(row["u"]), int(row["v"]))
            if graph.number_of_nodes() != size or not nx.is_connected(graph):
                raise RuntimeError(f"invalid graph input: {graph_id}")
            yield family, size, graph_id, graph, int(cov[graph_id]["probe_S"]), int(cov[graph_id]["probe_R"]), sha(edge_path)


def write_frames(path: Path, frames):
    path.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(path, "wt", encoding="utf-8") as stream:
        for index, graph in enumerate(frames):
            edges = sorted([min(u, v), max(u, v)] for u, v in graph.edges())
            stream.write(json.dumps({"frame": index, "nodes": list(graph.nodes()), "edges": edges}, separators=(",", ":")) + "\n")


def load_done():
    done = {}
    if LEDGER.exists():
        with LEDGER.open(encoding="utf-8") as stream:
            for line in stream:
                row = json.loads(line); done[row["row_id"]] = row
    return done


def append_row(row):
    with LEDGER.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(row, sort_keys=True) + "\n")
        stream.flush()


def main():
    if OUT.exists() and any(OUT.iterdir()) and not LEDGER.exists():
        raise RuntimeError("reduced output exists without ledger; refusing ambiguous reuse")
    OUT.mkdir(parents=True, exist_ok=True)
    done = load_done()
    for family, size, graph_id, graph, source, destination, graph_hash in load_graphs():
        print(f"starting {graph_id}", flush=True)
        for life in Y_LEVELS:
            for stability in Y_LEVELS:
                for persistency in Y_LEVELS:
                    row_id = f"Y_{graph_id}_{life:.1f}_{stability:.1f}_{persistency:.1f}_0.5_42"
                    if not RUN_Y:
                        continue
                    if row_id in done:
                        continue
                    row = {"row_id": row_id, "source_class": "Y", "generator": "YaDyGaGa", "family": family, "N": size, "graph_id": graph_id, "graph_sha256": graph_hash, "path_life": life, "stability": stability, "persistency": persistency, "p_edge": 0.5, "seed": 42}
                    try:
                        frames, status = reference.gen_y(family, graph, source, destination, life, stability, persistency, 0.5, 42)
                        row["status"] = status
                        if frames is not None:
                            row.update(reference.metric_trace(frames, (source, destination)))
                            frame_path = OUT / "Y" / f"{row_id}.jsonl.gz"; write_frames(frame_path, frames)
                            row["frame_path"] = str(frame_path.relative_to(HERE)); row["frame_sha256"] = sha(frame_path)
                    except Exception as exc:
                        row.update({"status": "failed_exception", "reason": repr(exc)})
                    append_row(row); done[row_id] = row
        for pi in E_PI:
            for duration in E_L:
                row_id = f"E_{graph_id}_{pi:.1f}_{duration:g}_42"
                if row_id in done:
                    continue
                row = {"row_id": row_id, "source_class": "E", "generator": "edge_markovian", "family": family, "N": size, "graph_id": graph_id, "graph_sha256": graph_hash, "pi": pi, "mean_up_duration": duration, "seed": 42}
                try:
                    frames, status, durations = reference.gen_e(graph, source, destination, pi, duration, 42)
                    row["status"] = status; row["edge_realized_up_durations"] = durations
                    if frames is not None:
                        row.update(reference.metric_trace(frames, (source, destination)))
                        frame_path = OUT / "E" / f"{row_id}.jsonl.gz"; write_frames(frame_path, frames)
                        row["frame_path"] = str(frame_path.relative_to(HERE)); row["frame_sha256"] = sha(frame_path)
                except Exception as exc:
                    row.update({"status": "failed_exception", "reason": repr(exc)})
                append_row(row); done[row_id] = row
                print(f"E progress: {family}_N{size} pi={pi:g} L={duration:g}; ledger_rows={len(done)}", flush=True)
        print(f"finished {graph_id}; ledger_rows={len(done)}", flush=True)
    print(json.dumps({"rows": len(done), "expected_rows": 10160, "ns3_started": False}, indent=2))


if __name__ == "__main__":
    main()
