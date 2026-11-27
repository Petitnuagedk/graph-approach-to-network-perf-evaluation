#!/usr/bin/env python3
"""Small offline comparison of three MPC status-selection objectives.

This does not run ns-3 and does not alter the registered B0 acceptance artifact.
It samples one fixed MPC pool, then uses a deterministic bounded greedy selector
for each objective so the objective comparison is paired on the same candidate
pool.
"""
import argparse
import csv
import hashlib
import json
import random
import subprocess
import sys
from pathlib import Path

import networkx as nx

B0 = Path(__file__).resolve().parent
CAMPAIGN = B0.parent
A1 = CAMPAIGN.parent / "alpha" / "A1" / "results"
PIN = B0 / "pinned_A0R2_5a497f5"
PAIR_TOOL = B0 / "flow_pair_manifest"
PYTHON = "/home/hledirach/Documents/J2/.venv/bin/python"
FRAMES = 300
P_EDGE = 0.5
POOL_SEED = 11
FLOW_SEED = 137691609
TARGET_LIFE = 0.5
TARGET_STABILITY = 0.8
CANDIDATES_PER_STEP = 256
RESTARTS = 2

sys.path.insert(0, str(PIN))
from yadygaga.frameGenerator import FrameGenerator


def rows(path):
    with path.open(newline="") as handle:
        return list(csv.DictReader(handle))


def load_graph():
    graph = nx.Graph()
    graph.add_nodes_from(range(42))
    graph.add_edges_from(
        (int(row["u"]), int(row["v"]))
        for row in rows(A1 / "edge_lists" / "geodesic_N42_r1.csv")
    )
    return graph


def load_pairs():
    covariates = {row["graph_id"]: row for row in rows(A1 / "graph_covariates.csv")}
    row = covariates["geodesic_N42_r1"]
    raw = subprocess.check_output(
        [str(PAIR_TOOL), "42", row["probe_S"], row["probe_R"], str(FLOW_SEED)],
        text=True,
    )
    return [(int(source), int(destination)) for _, source, destination, _ in csv.reader(raw.splitlines())]


def status_masks(pool):
    return list(pool["cases"].items())


def select_timeline(entries, pair_count, objective, seed):
    """Select exactly FRAMES statuses while respecting pool multiplicities."""
    if objective == "aggregate_mean":
        # This is the exact minimum possible aggregate lifetime for the fixed
        # pool: choose the 300 available statuses with the fewest up pairs.
        # It is therefore a useful lower-bound comparison, not a heuristic.
        bag = [status for status, indices in entries for _ in indices]
        rng = random.Random(seed)
        rng.shuffle(bag)
        return sorted(bag, key=lambda status: sum(status))[:FRAMES]

    remaining = {status: len(indices) for status, indices in entries}
    statuses = list(remaining)
    rng = random.Random(seed)
    counts = [0] * pair_count
    runs = [0] * pair_count
    previous = [False] * pair_count
    timeline = []
    target_up = round(FRAMES * TARGET_LIFE)
    target_runs = round(1 + (1 - TARGET_STABILITY) * (target_up - 1))

    def score(status):
        new_counts = [count + int(up) for count, up in zip(counts, status)]
        new_runs = [run + int(up and not was_up) for run, up, was_up in zip(runs, status, previous)]
        if objective == "per_pair_exact":
            return (
                sum(abs(value - target_up) for value in new_counts)
                + 0.4 * sum(abs(value - target_runs) for value in new_runs)
            )
        total_error = abs(sum(new_counts) - pair_count * target_up)
        run_error = abs(sum(new_runs) - pair_count * target_runs)
        # Aggregate mean plus pair-distribution safeguards. The penalty is
        # deliberately finite: this is a comparison objective, not a proof.
        outside = sum(value < round(FRAMES * 0.45) or value > round(FRAMES * 0.55)
                      for value in new_counts)
        floor_violations = sum(value < round(FRAMES * 0.35) for value in new_counts)
        return total_error + 0.08 * run_error + 3.0 * outside + 10.0 * floor_violations

    for _ in range(FRAMES):
        available = [status for status in statuses if remaining[status]]
        if not available:
            raise RuntimeError("MPC pool exhausted before 300 selected frames")
        candidates = available if len(available) <= CANDIDATES_PER_STEP else rng.sample(available, CANDIDATES_PER_STEP)
        best = min(candidates, key=lambda status: (score(status), rng.random()))
        remaining[best] -= 1
        timeline.append(best)
        for index, up in enumerate(best):
            if up:
                counts[index] += 1
                if not previous[index]:
                    runs[index] += 1
            previous[index] = up
    return timeline


def summarize(timeline, objective):
    pair_count = len(timeline[0])
    lives = [sum(row[index] for row in timeline) / FRAMES for index in range(pair_count)]
    run_counts = []
    for index in range(pair_count):
        states = [row[index] for row in timeline]
        run_counts.append(sum(up and (pos == 0 or not states[pos - 1]) for pos, up in enumerate(states)))
    return {
        "objective": objective,
        "mean_life": sum(lives) / pair_count,
        "min_life": min(lives),
        "p05_life": sorted(lives)[max(0, int(0.05 * pair_count) - 1)],
        "max_life": max(lives),
        "pairs_within_5pct_absolute": sum(abs(value - TARGET_LIFE) <= 0.05 for value in lives) / pair_count,
        "pairs_above_0_35": sum(value >= 0.35 for value in lives) / pair_count,
        "mean_up_runs": sum(run_counts) / pair_count,
        "min_up_runs": min(run_counts),
        "max_up_runs": max(run_counts),
        "timeline_sha256": hashlib.sha256(json.dumps(timeline, separators=(",", ":")).encode()).hexdigest(),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--trials", type=int, default=100_000)
    parser.add_argument("--restarts", type=int, default=RESTARTS)
    parser.add_argument("--output", type=Path, default=B0 / "mpc_objective_comparison.json")
    args = parser.parse_args()

    pairs = load_pairs()
    pool = FrameGenerator().generateMPCFrames(
        load_graph(), pairs, trials=args.trials, p_edge=P_EDGE, seed=POOL_SEED
    )
    entries = status_masks(pool)
    results = []
    for objective in ("per_pair_exact", "aggregate_mean", "aggregate_mean_with_safeguards"):
        candidates = [summarize(select_timeline(entries, len(pairs), objective, 1000 + restart), objective)
                      for restart in range(args.restarts)]
        results.append(min(candidates, key=lambda row: (abs(row["mean_life"] - TARGET_LIFE),
                                                         -row["pairs_within_5pct_absolute"])))

    output = {
        "status": "comparison_only",
        "graph_id": "geodesic_N42_r1",
        "pair_count": len(pairs),
        "frames": FRAMES,
        "trials": args.trials,
        "pool_seed": POOL_SEED,
        "objectives": results,
        "interpretation": "Heuristic offline comparison on one fixed pool; not an infeasibility proof.",
    }
    args.output.write_text(json.dumps(output, indent=2) + "\n")
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
