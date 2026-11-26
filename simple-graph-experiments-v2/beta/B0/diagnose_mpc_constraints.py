#!/usr/bin/env python3
"""Diagnose MPC blockage in three separate phases.

This script is intentionally diagnostic: a phase marked ``inconclusive`` means
its heuristic search did not prove infeasibility. No protocol run is launched.
"""
from __future__ import annotations

import csv
import json
import random
import sys
from pathlib import Path

from ortools.sat.python import cp_model

B0 = Path(__file__).resolve().parent
A1 = B0.parent.parent / "alpha" / "A1" / "results"
sys.path.insert(0, str(B0))
from compact_mpc import CompactMPCFramePool

N = 42
TRIALS = 1000000
P_EDGE = 0.5
POOL_SEED = 11
SEARCH_SEED = 42
FRAMES = 300
TARGET_UP = 150
TARGET_RUNS = 31
PATH_PERSISTENCY = 0.8
GRAPH_ID = "geodesic_N42_r1"
FLOW_SEED = 137691609
PAIR_TOOL = B0 / "flow_pair_manifest"


def rows(path):
    with path.open(newline="") as handle:
        return list(csv.DictReader(handle))


def load_graph():
    import networkx as nx
    graph = nx.Graph()
    graph.add_nodes_from(range(N))
    for row in rows(A1 / "edge_lists" / f"{GRAPH_ID}.csv"):
        graph.add_edge(int(row["u"]), int(row["v"]))
    return graph


def load_pairs():
    covariates = {r["graph_id"]: r for r in rows(A1 / "graph_covariates.csv")}
    import subprocess
    raw = subprocess.check_output([
        str(PAIR_TOOL), str(N), covariates[GRAPH_ID]["probe_S"],
        covariates[GRAPH_ID]["probe_R"], str(FLOW_SEED)
    ], text=True)
    return [(int(s), int(d)) for _, s, d, _ in csv.reader(raw.splitlines())]


def mask_bits(mask, width):
    return [1 if mask & (1 << i) else 0 for i in range(width)]


def frame_count_search(pool, rng):
    """Select 300 distinct frames by minimizing the current count deficit."""
    candidates = list(range(pool.trials))
    rng.shuffle(candidates)
    selected = []
    counts = [0] * pool.pair_count
    for _ in range(FRAMES):
        best = None
        best_score = None
        sample = candidates if len(candidates) <= 5000 else rng.sample(candidates, 5000)
        for index in sample:
            bits = mask_bits(pool.idx_to_status[index], pool.pair_count)
            score = sum((TARGET_UP - counts[i] - bits[i]) ** 2 for i in range(pool.pair_count))
            score += 0.01 * sum(bits)
            if best_score is None or score < best_score:
                best_score, best = score, index
        selected.append(best)
        candidates.remove(best)
        for i, bit in enumerate(mask_bits(pool.idx_to_status[best], pool.pair_count)):
            counts[i] += bit
    return selected, counts


def run_count_phase(pool, rng):
    masks = list(pool.cases)
    frequencies = {mask: len(pool.cases[mask]) for mask in masks}

    def solve(relaxed):
        model = cp_model.CpModel()
        variables = {
            mask: model.NewIntVar(0, frequencies[mask], f"x_{mask}")
            for mask in masks
        }
        model.Add(sum(variables.values()) == FRAMES)
        deviations = []
        for pair_index in range(pool.pair_count):
            up = sum(
                variables[mask]
                for mask in masks
                if mask & (1 << pair_index)
            )
            if relaxed:
                deviation = model.NewIntVar(0, FRAMES, f"deviation_{pair_index}")
                model.AddAbsEquality(deviation, up - TARGET_UP)
                deviations.append(deviation)
            else:
                model.Add(up == TARGET_UP)
        if relaxed:
            model.Minimize(sum(deviations))
        solver = cp_model.CpSolver()
        solver.parameters.random_seed = SEARCH_SEED
        solver.parameters.max_time_in_seconds = 300
        status = solver.Solve(model)
        if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
            return {"solver_status": solver.StatusName(status), "exact": False}
        selected_counts = {mask: solver.Value(var) for mask, var in variables.items()}
        counts = [
            sum(selected_counts[mask] for mask in masks if mask & (1 << pair_index))
            for pair_index in range(pool.pair_count)
        ]
        return {
            "solver_status": solver.StatusName(status),
            "exact": all(count == TARGET_UP for count in counts),
            "counts": counts,
            "total_deviation": sum(abs(count - TARGET_UP) for count in counts),
            "selected_mask_count": sum(value > 0 for value in selected_counts.values()),
            "selected_counts": selected_counts,
        }

    exact_solution = solve(relaxed=False)
    exact_status = exact_solution.get("solver_status")
    exact_proven_infeasible = exact_status == "INFEASIBLE"
    exact_solution_found = exact_solution.get("exact", False)
    relaxed_solution = None if exact_solution_found else solve(relaxed=True)
    if exact_solution_found:
        selected = []
        for mask, amount in exact_solution["selected_counts"].items():
            selected.extend(list(pool.cases[mask])[:amount])
        counts = exact_solution["counts"]
    else:
        selected, counts = [], []
    if exact_solution_found:
        status = "pass"
    elif exact_proven_infeasible:
        status = "infeasible"
    else:
        status = "unknown"
    return {
        "status": status,
        "exact": exact_solution_found,
        "exact_solver": {k: v for k, v in exact_solution.items() if k != "selected_counts"},
        "relaxed_solver": ({k: v for k, v in relaxed_solution.items() if k != "selected_counts"}
                           if relaxed_solution else None),
        "heuristic_min_up": min(counts) if counts else None,
        "heuristic_max_up": max(counts) if counts else None,
        "heuristic_mean_up": sum(counts) / len(counts) if counts else None,
        "selected": selected,
        "counts": counts,
    }


def run_phase(pool, selected, rng):
    """Beam-search an ordering of count-selected frames toward 31 runs/pair."""
    # The beam is deliberately bounded; failure is not a proof of impossibility.
    if len(selected) != FRAMES:
        return {"status": "blocked", "exact": False, "reason": "count phase did not produce 300 exact-count frames"}
    beam = [(0, [], [0] * pool.pair_count, [0] * pool.pair_count, [0] * pool.pair_count)]
    remaining = set(selected)
    for _ in range(FRAMES):
        next_beam = []
        for _, sequence, previous, runs, up_counts in beam:
            choices = list(remaining if not sequence else set(selected) - set(sequence))
            if len(choices) > 250:
                choices = rng.sample(choices, 250)
            for index in choices:
                mask = pool.idx_to_status[index]
                bits = mask_bits(mask, pool.pair_count)
                new_runs = [runs[i] + (bits[i] and not previous[i]) for i in range(pool.pair_count)]
                new_counts = [up_counts[i] + bits[i] for i in range(pool.pair_count)]
                score = sum((new_runs[i] - TARGET_RUNS) ** 2 for i in range(pool.pair_count))
                score += sum((new_counts[i] - TARGET_UP) ** 2 for i in range(pool.pair_count))
                next_beam.append((score, sequence + [index], bits, new_runs, new_counts))
        next_beam.sort(key=lambda item: item[0])
        beam = next_beam[:100]
        if not beam:
            break
    if not beam:
        return {"status": "inconclusive", "exact": False, "reason": "beam exhausted"}
    _, sequence, previous, runs, _ = beam[0]
    counts = [0] * pool.pair_count
    for index in sequence:
        for i, bit in enumerate(mask_bits(pool.idx_to_status[index], pool.pair_count)):
            counts[i] += bit
    exact = len(sequence) == FRAMES and all(c == TARGET_UP for c in counts) and all(r == TARGET_RUNS for r in runs)
    return {"status": "pass" if exact else "inconclusive", "exact": exact, "up_counts": counts, "up_runs": runs, "selected": sequence}


def path_phase(pool, sequence):
    ratios = []
    for pair_index in range(pool.pair_count):
        paths = [pool.path(pair_index, index) for index in sequence]
        transitions = [(paths[i - 1], paths[i]) for i in range(1, len(paths)) if paths[i - 1] is not None and paths[i] is not None]
        retained = sum(old == new for old, new in transitions) / len(transitions) if transitions else 0.0
        ratios.append(retained)
    return {
        "status": "pass" if all(r >= PATH_PERSISTENCY for r in ratios) else "inconclusive",
        "minimum_retention": min(ratios, default=0.0),
        "mean_retention": sum(ratios) / len(ratios) if ratios else 0.0,
        "target": PATH_PERSISTENCY,
    }


def main():
    graph = load_graph()
    pairs = load_pairs()
    pool = CompactMPCFramePool(graph, pairs, TRIALS, P_EDGE, POOL_SEED)
    rng = random.Random(SEARCH_SEED)
    count = run_count_phase(pool, rng)
    temporal = run_phase(pool, count["selected"], rng)
    path = path_phase(pool, temporal.get("selected", [])) if temporal.get("selected") else {"status": "blocked", "reason": "temporal phase did not produce a sequence"}
    output = {
        "graph_id": GRAPH_ID, "trials": TRIALS, "pairs": len(pairs),
        "unique_status_masks": len(pool.cases),
        "marginal_up_min": min(sum(mask_bits(pool.idx_to_status[i], len(pairs))[j] for i in range(TRIALS)) for j in range(len(pairs))),
        "marginal_up_max": max(sum(mask_bits(pool.idx_to_status[i], len(pairs))[j] for i in range(TRIALS)) for j in range(len(pairs))),
        "count_feasibility": {k: v for k, v in count.items() if k != "selected"},
        "temporal_feasibility": {k: v for k, v in temporal.items() if k != "selected"},
        "path_persistence": path,
    }
    out = B0 / "mpc_constraint_diagnostic.json"
    out.write_text(json.dumps(output, indent=2) + "\n")
    print(out)
    print(json.dumps({k: output[k] for k in ("count_feasibility", "temporal_feasibility", "path_persistence")}, indent=2))


if __name__ == "__main__":
    main()
