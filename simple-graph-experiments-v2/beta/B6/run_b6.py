#!/usr/bin/env python3
"""Prepare, and only with --execute run, the amended B6 E-only ns-3 sweep.

Default mode is plan-only: it validates the completed B5 E ledger, selects the
five preregistered adversity ranks per stratum, materializes fresh frames.csv
inputs, and writes a command plan. It never starts ns-3 without --execute.
"""
from __future__ import annotations
import argparse, csv, gzip, hashlib, json, os, subprocess, time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
B5 = REPO / "simple-graph-experiments-v2/beta/B5"
A1 = REPO / "simple-graph-experiments-v2/alpha/A1/results"
LEDGER = B5 / "candidate_ledger_reduced.jsonl"
F = 300
SIZES = (42, 92)
FAMILIES = ("geodesic", "rgg", "ws", "er", "ba")
PROTOCOLS = ("aodv", "olsr")
WARMUP = {42: 120, 92: 180}
PHI = {42: 0.05, 92: 0.015}
TARGETS = (0.00, 0.25, 0.50, 0.75, 1.00)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def read_ledger() -> list[dict]:
    with LEDGER.open(encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def select_cells() -> list[dict]:
    all_rows = read_ledger()
    covariates = {r["graph_id"]: r for r in rows(A1 / "graph_covariates.csv")}
    selected = []
    for family in FAMILIES:
        for n in SIZES:
            gid = f"{family}_N{n}_r1"
            cell = [r for r in all_rows if r.get("source_class") == "E" and
                    r.get("graph_id") == gid and r.get("status") == "success"]
            if len(cell) != 12:
                raise RuntimeError(f"{gid}: expected 12 feasible E rows, found {len(cell)}")
            total = [r for r in all_rows if r.get("source_class") == "E" and r.get("graph_id") == gid]
            if len(total) != 16:
                raise RuntimeError(f"{gid}: expected 16 E rows including infeasible outcomes, found {len(total)}")
            ordered = sorted(cell, key=lambda r: (float(r["A"]), float(r.get("pi", 0)),
                                                   float(r.get("mean_up_duration", 0)), r["row_id"]))
            if gid not in covariates:
                raise RuntimeError(f"missing probe covariates: {gid}")
            for rank, target in enumerate(TARGETS):
                index = round(target * (len(ordered) - 1))
                source = ordered[index]
                selected.append({
                    "candidate_rank": rank,
                    "target_rank": target,
                    "row_id": source["row_id"],
                    "source_class": "E",
                    "family": family,
                    "N": n,
                    "graph_id": gid,
                    "graph_sha256": source["graph_sha256"],
                    "pi": source["pi"],
                    "mean_up_duration": source["mean_up_duration"],
                    "A": source["A"],
                    "lambda": source["lambda"],
                    "H_bar": source["H_bar"],
                    "frame_path": source["frame_path"],
                    "frame_sha256": source["frame_sha256"],
                    "probe_S": covariates[gid]["probe_S"],
                    "probe_R": covariates[gid]["probe_R"],
                })
    if len(selected) != 50 or len({r["row_id"] for r in selected}) != 50:
        raise RuntimeError("selection is not exactly 50 unique E cells")
    return selected


def load_frame_rows(relative_path: str) -> list[dict]:
    path = B5 / relative_path
    if not path.is_file():
        raise RuntimeError(f"missing registered frame: {path}")
    with gzip.open(path, "rt", encoding="utf-8") as f:
        frames = [json.loads(line) for line in f if line.strip()]
    if len(frames) != F or [x["frame"] for x in frames] != list(range(F)):
        raise RuntimeError(f"invalid frame numbering/count: {path}")
    return frames


def graph_edges(graph_id: str) -> tuple[int, set[tuple[int, int]], str]:
    edge_file = A1 / "edge_lists" / f"{graph_id}.csv"
    if not edge_file.is_file():
        raise RuntimeError(f"missing graph input: {edge_file}")
    edge_rows = rows(edge_file)
    n = int(graph_id.split("_N", 1)[1].split("_", 1)[0])
    edges = {(min(int(r["u"]), int(r["v"])), max(int(r["u"]), int(r["v"]))) for r in edge_rows}
    return n, edges, sha256(edge_file)


def write_frames_csv(selection: dict, input_dir: Path) -> Path:
    n, static_edges, graph_hash = graph_edges(selection["graph_id"])
    if graph_hash != selection["graph_sha256"]:
        raise RuntimeError(f"graph hash mismatch: {selection['graph_id']}")
    frames = load_frame_rows(selection["frame_path"])
    if sha256(B5 / selection["frame_path"]) != selection["frame_sha256"]:
        raise RuntimeError(f"frame hash mismatch: {selection['row_id']}")
    path = input_dir / f"{selection['row_id']}.csv"
    labels = [f"Node_{i}" for i in range(n)]
    with path.open("w", encoding="utf-8") as f:
        f.write(",".join(labels) + "\n")
        # B5 registered the A4.5 warm-up as a repeated static all-up graph.
        for block in range(WARMUP[n] + F):
            if block < WARMUP[n]:
                edges = static_edges
            else:
                frame = frames[block - WARMUP[n]]
                edges = {(min(int(u), int(v)), max(int(u), int(v))) for u, v in frame["edges"]}
            for i in range(n):
                f.write(",".join("1" if i != j and (min(i, j), max(i, j)) in edges else "0" for j in range(n)) + "\n")
            if block != WARMUP[n] + F - 1:
                f.write("\n")
    return path


def command(row: dict, frames: Path, out: Path, ns3: Path) -> list[str]:
    seed_text = f"B6|E|{row['graph_id']}|{row['candidate_rank']}"
    flow_seed = int(hashlib.sha256(seed_text.encode()).hexdigest()[:8], 16)
    args = (f"scratch/graph-run --framesCsv={frames} --outDir={out} "
            f"--routing={row['protocol']} --flows=Node_{row['probe_S']}:Node_{row['probe_R']} "
            f"--dataRate=50kbps --packetSize=1024 --lossThresholdDb=150 "
            f"--interpolate=false --defaultLossDb=1000000 --txPowerDbm=20 "
            f"--linkUpLossDb=10 --linkDownLossDb=125 --fps=1 --seed=42 "
            f"--warmup=0 --warmupMode=first --instrumentation=true "
            f"--flowFraction={PHI[int(row['N'])]:.17g} --flowSeed={flow_seed} "
            "--a3bForwardLog=false --dumpRoutes=true")
    return [str(ns3 / "ns3"), "run", args]


def resource_guard() -> None:
    info = {line.split(":", 1)[0]: int(line.split()[1]) for line in Path("/proc/meminfo").read_text().splitlines()}
    used_swap = info.get("SwapTotal", 0) - info.get("SwapFree", 0)
    if info.get("MemAvailable", 0) < 8 * 1024 * 1024 or used_swap != 0:
        raise RuntimeError(f"resource guard failed: MemAvailable={info.get('MemAvailable')} kB, swap_used={used_swap} kB")


def main() -> None:
    parser = argparse.ArgumentParser(description="B6 E-only selection, input preparation, and gated ns-3 replay")
    parser.add_argument("--execute", action="store_true", help="actually launch ns-3; default is preparation only")
    parser.add_argument("--ns3-dir", type=Path, help="ns-3 root containing ./ns3; required with --execute")
    parser.add_argument("--workers", type=int, choices=(1, 2), default=2)
    args = parser.parse_args()
    if args.execute and args.ns3_dir is None:
        parser.error("--ns3-dir is required with --execute")
    if args.ns3_dir is not None and not (args.ns3_dir / "ns3").is_file():
        parser.error(f"not an ns-3 root: {args.ns3_dir}")

    output = HERE / "runs_e_only"
    prepared = output.exists() and (output / "selected_cells.csv").is_file() and (output / "plan.csv").is_file()
    if output.exists() and any(output.iterdir()) and not prepared:
        raise RuntimeError(f"refusing to reuse ambiguous output root: {output}")
    inputs = output / "inputs"
    results = output / "ns3-results"
    output.mkdir(parents=True, exist_ok=True)
    inputs.mkdir(exist_ok=True); results.mkdir(exist_ok=True)
    selected = select_cells()
    if not prepared:
        with (output / "selected_cells.csv").open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(selected[0])); writer.writeheader(); writer.writerows(selected)

    plans = []
    for i, cell in enumerate(selected, 1):
        frames = inputs / f"{cell['row_id']}.csv"
        if not frames.is_file():
            frames = write_frames_csv(cell, inputs)
        for protocol in PROTOCOLS:
            row = {**cell, "protocol": protocol, "run_id": f"B6_E_{cell['graph_id']}_r{cell['candidate_rank']}_{protocol}"}
            out = results / row["run_id"]
            plans.append({**row, "frames_csv": str(frames), "output_dir": str(out)})
        print(f"prepared {i}/{len(selected)} cells", flush=True)
    if not prepared:
        with (output / "plan.csv").open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(plans[0])); writer.writeheader(); writer.writerows(plans)
    if not args.execute:
        print(json.dumps({"mode": "plan-only", "selected_cells": 50, "protocol_variants": 100, "output": str(output)}, indent=2))
        return

    resource_guard()
    if len(plans) != 100:
        raise RuntimeError("refusing to execute: expected exactly 100 E protocol variants")
    (output / "execution_metadata.json").write_text(json.dumps({
        "preregistration_sha256": sha256(B5 / "prereg.md"),
        "scope": "E-only; five families; N=42,92; five selected ranks; AODV and OLSR",
        "protocol_variants": 100,
        "workers": args.workers,
        "ns3_root": str(args.ns3_dir.resolve()),
        "warmup_frames": WARMUP,
    }, indent=2) + "\n", encoding="utf-8")
    def run_one(row: dict) -> dict:
        resource_guard()
        out = Path(row["output_dir"]); out.mkdir()
        cmd = command(row, Path(row["frames_csv"]), out, args.ns3_dir.resolve())
        started = time.time()
        with (out / "process.log").open("w", encoding="utf-8") as log:
            code = subprocess.call(cmd, stdout=log, stderr=subprocess.STDOUT)
        record = {**row, "exit_code": code, "status": "success" if code == 0 else "failed",
                  "elapsed_s": time.time() - started, "command": " ".join(cmd)}
        return record
    ledger = []
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = {pool.submit(run_one, row): row for row in plans}
        for done, future in enumerate(as_completed(futures), 1):
            record = future.result()
            ledger.append(record)
            print(f"ns-3 progress: {done}/{len(plans)} {record['run_id']} {record['status']}", flush=True)
    ledger.sort(key=lambda r: r["run_id"])
    with (output / "protocol_ledger.jsonl").open("w", encoding="utf-8") as f:
        for row in ledger:
            f.write(json.dumps(row, sort_keys=True) + "\n")
    print(json.dumps({"mode": "executed", "protocol_variants": len(ledger),
                      "success": sum(r["status"] == "success" for r in ledger),
                      "failed": sum(r["status"] == "failed" for r in ledger)}, indent=2))


if __name__ == "__main__":
    main()
