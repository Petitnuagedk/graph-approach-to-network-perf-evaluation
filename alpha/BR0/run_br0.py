#!/usr/bin/env python3
"""BR0 offline pool histogram and marginal-realizability analysis."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import subprocess
import sys
from collections import Counter
from pathlib import Path

import networkx as nx
import numpy as np
from scipy import __version__ as scipy_version
from scipy.optimize import linprog
from scipy.sparse import csr_matrix, lil_matrix

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
A1 = ROOT / "simple-graph-experiments-v2" / "alpha" / "A1" / "results"
PIN = ROOT / "simple-graph-experiments-v2" / "beta" / "B0" / "pinned_A0R2_5a497f5"
PAIR_TOOL = ROOT / "simple-graph-experiments-v2" / "beta" / "B0" / "flow_pair_manifest"
PYTHON = sys.executable
GRAPH_ID = "geodesic_N42_r1"
PAIRS = 44
TRIALS = 100_000
P_EDGE = 0.5
POOL_SEED = 11
FRAMES = 300
TARGETS = [round(x / 10, 1) for x in range(1, 10)]
MIXTURE_SEEDS = {0.1: 101, 0.2: 102, 0.3: 103, 0.4: 104, 0.5: 105}
FLOW_SEED = 137691609


def rows(path):
    with path.open(newline="") as handle:
        return list(csv.DictReader(handle))


def graph_and_pairs():
    graph = nx.Graph()
    graph.add_nodes_from(range(42))
    graph.add_edges_from((int(r["u"]), int(r["v"])) for r in rows(A1 / "edge_lists" / f"{GRAPH_ID}.csv"))
    cov = {r["graph_id"]: r for r in rows(A1 / "graph_covariates.csv")}[GRAPH_ID]
    raw = subprocess.check_output(
        [str(PAIR_TOOL), "42", cov["probe_S"], cov["probe_R"], str(FLOW_SEED)], text=True
    )
    pairs = [(int(s), int(d)) for _, s, d, _ in csv.reader(raw.splitlines())]
    if len(pairs) != PAIRS:
        raise RuntimeError(f"expected {PAIRS} pairs, got {len(pairs)}")
    return graph, pairs


def status_hash(statuses):
    digest = hashlib.sha256()
    for status in statuses:
        digest.update(bytes(int(x) for x in status))
    return digest.hexdigest()


def child_pool(path: Path, p_edge: float, seed: int):
    from yadygaga.frameGenerator import FrameGenerator
    graph, pairs = graph_and_pairs()
    pool = FrameGenerator().generateMPCFrames(graph, pairs, trials=TRIALS, p_edge=p_edge, seed=seed)
    with path.open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["status"])
        for status, indices in pool["cases"].items():
            for _ in indices:
                writer.writerow(["".join("1" if value else "0" for value in status)])
    meta = {
        "p_edge": p_edge, "seed": seed, "trials": TRIALS,
        "distinct_statuses": len(pool["cases"]),
        "status_hash": status_hash([status for status in pool["idx_to_status"].values()]),
    }
    path.with_suffix(".meta.json").write_text(json.dumps(meta, indent=2) + "\n")


def read_statuses(path):
    with path.open(newline="") as handle:
        return [tuple(char == "1" for char in row["status"]) for row in csv.DictReader(handle)]


def histogram(statuses, prefix):
    counts = Counter(sum(status) for status in statuses)
    with (OUT / f"{prefix}_histogram.csv").open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["up_count", "frequency", "fraction"])
        total = len(statuses)
        for up_count in sorted(counts):
            writer.writerow([up_count, counts[up_count], counts[up_count] / total])
    marginals = [sum(status[p] for status in statuses) / len(statuses) for p in range(PAIRS)]
    return {
        "trials": len(statuses),
        "distinct_statuses": len(set(statuses)),
        "up_count_15_29": sum(15 <= sum(status) <= 29 for status in statuses),
        "up_count_15_29_fraction": sum(15 <= sum(status) <= 29 for status in statuses) / len(statuses),
        "mean_pair_marginal": float(np.mean(marginals)),
        "median_pair_marginal": float(np.median(marginals)),
        "min_pair_marginal": min(marginals),
        "max_pair_marginal": max(marginals),
        "sampler_starved": sum(15 <= sum(status) <= 29 for status in statuses) / len(statuses) < 0.01,
    }


def solve_lp(statuses, target, weights=None):
    unique = list(dict.fromkeys(statuses))
    n = len(unique)
    # Variables are w[0:n], eps. Sparse constraints avoid a dense 44*n matrix.
    a_ub = lil_matrix((2 * PAIRS, n + 1), dtype=float)
    b_ub = np.empty(2 * PAIRS)
    for p in range(PAIRS):
        for j, status in enumerate(unique):
            value = float(status[p])
            a_ub[2 * p, j] = value
            a_ub[2 * p + 1, j] = -value
        a_ub[2 * p, n] = -1.0
        a_ub[2 * p + 1, n] = -1.0
        b_ub[2 * p] = target
        b_ub[2 * p + 1] = -target
    a_eq = csr_matrix(np.ones((1, n + 1)))
    a_eq[0, n] = 0.0
    c = np.zeros(n + 1)
    c[n] = 1.0
    result = linprog(
        c, A_ub=csr_matrix(a_ub), b_ub=b_ub, A_eq=a_eq, b_eq=[1.0],
        bounds=[(0.0, None)] * n + [(0.0, None)], method="highs",
    )
    if not result.success:
        raise RuntimeError(f"LP failed for target {target}: {result.message}")
    solution = result.x[:n]
    marginals = np.asarray(solution @ np.asarray(unique, dtype=float))
    errors = np.abs(marginals - target)
    binding = [p for p, error in enumerate(errors) if abs(error - result.x[n]) <= 1e-8]
    return {
        "target": target, "eps": float(result.x[n]), "support_size": int(np.count_nonzero(solution > 1e-9)),
        "binding_pairs": binding, "mean_error": float(np.mean(errors)),
        "status_count": n, "weights": solution, "unique": unique,
    }


def write_frontier(rows_out, name):
    with (OUT / name).open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["target", "eps", "support_size", "binding_pairs", "mean_error", "status_count"])
        writer.writeheader()
        for row in rows_out:
            writer.writerow({**{key: row[key] for key in writer.fieldnames if key not in {"binding_pairs"}}, "binding_pairs": json.dumps(row["binding_pairs"])})


def run_pool(path, p_edge, seed, timeout=None):
    if path.exists():
        return
    env = os.environ.copy()
    env["PYTHONPATH"] = str(PIN)
    subprocess.run([PYTHON, str(Path(__file__).resolve()), "--child", str(path), str(p_edge), str(seed)],
                   cwd=ROOT, env=env, check=True, timeout=timeout)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--child", nargs=3, metavar=("PATH", "P_EDGE", "SEED"))
    args = parser.parse_args()
    if args.child:
        sys.path.insert(0, str(PIN))
        child_pool(Path(args.child[0]), float(args.child[1]), int(args.child[2]))
        return

    sys.path.insert(0, str(PIN))
    base_path = OUT / "pool_p05_statuses.csv"
    run_pool(base_path, P_EDGE, POOL_SEED)
    base = read_statuses(base_path)
    base_summary = histogram(base, "pool")
    lp_rows = [solve_lp(base, target) for target in TARGETS]
    write_frontier(lp_rows, "lp_frontier.csv")
    g2 = next(row for row in lp_rows if row["target"] == 0.5)

    output = {
        "scipy_version": scipy_version,
        "base_pool": {**base_summary, "p_edge": P_EDGE, "seed": POOL_SEED, "status_hash": status_hash(base)},
        "lp_frontier": [{key: row[key] for key in ("target", "eps", "support_size", "binding_pairs", "mean_error", "status_count")} for row in lp_rows],
        "g2": {"status": "PASS" if g2["eps"] <= 0.05 else "FAIL", "eps": g2["eps"]},
    }

    if g2["eps"] > 0.05:
        union = list(base)
        pool_summaries = []
        for p_edge, seed in MIXTURE_SEEDS.items():
            path = OUT / f"pool_p{int(p_edge * 10):02d}_statuses.csv"
            run_pool(path, p_edge, seed, timeout=60)
            statuses = read_statuses(path)
            union.extend(statuses)
            pool_summaries.append({"p_edge": p_edge, "seed": seed, **histogram(statuses, f"pool_p{int(p_edge * 10):02d}")})
        union_lp = [solve_lp(union, target) for target in TARGETS]
        write_frontier(union_lp, "g4_lp_frontier.csv")
        row = next(item for item in union_lp if item["target"] == 0.5)
        output["g4"] = {"status": "PASS" if row["eps"] <= 0.05 else "FAIL", "eps": row["eps"], "pools": pool_summaries}
    (OUT / "br0_metrics.json").write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
