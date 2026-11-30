#!/usr/bin/env python3
from __future__ import annotations

import csv
import hashlib
import os
import shlex
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
NS3 = Path("/home/hledirach/Documents/sp1-sp2")
SELECTION = ROOT / "alpha/BP0/amendment_5/selection.csv"
INPUTS = HERE / "inputs"
OUT = HERE / "runs"
A45 = ROOT / "simple-graph-experiments-v2/alpha/A4/A4.5/inputs/geodesic_N42_r1__F420.csv"


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def commands():
    rows = list(csv.DictReader(SELECTION.open(newline="", encoding="utf-8")))
    result = []
    for r in rows:
        tid = r["trace_id"]
        frame = INPUTS / f"{tid}__F420.csv"
        for routing in ("aodv", "olsr"):
            run_id = f"{tid}__{routing}"
            out = OUT / run_id
            runtime = (
                f"scratch/graph-run --framesCsv={frame} --outDir={out} "
                f"--routing={routing} --flows=Node_0:Node_16 --dataRate=50kbps "
                "--packetSize=1024 --lossThresholdDb=150 --interpolate=false "
                "--defaultLossDb=1000000 --txPowerDbm=20 --linkUpLossDb=10 "
                "--linkDownLossDb=125 --fps=1 --seed=42 --warmup=0 "
                "--warmupMode=first --instrumentation=true --flowFraction=0.05 "
                "--flowSeed=2854691897 --a3bForwardLog=false --dumpRoutes=true"
            )
            result.append({"run_id": run_id, "trace_id": tid, "routing": routing, "frame": frame, "out": out, "runtime": runtime})
    return result


def dry_run():
    rows = commands()
    OUT.mkdir(parents=True, exist_ok=True)
    for r in rows:
        r["out"].mkdir(parents=True, exist_ok=True)
    first = rows[0]["runtime"]
    a45 = (
        f"scratch/graph-run --framesCsv={A45} --outDir=<A4.5-run-directory> "
        "--routing=aodv --flows=Node_0:Node_16 --dataRate=50kbps --packetSize=1024 "
        "--lossThresholdDb=150 --interpolate=false --defaultLossDb=1000000 "
        "--txPowerDbm=20 --linkUpLossDb=10 --linkDownLossDb=125 --fps=1 --seed=42 "
        "--warmup=0 --warmupMode=first --instrumentation=true --flowFraction=0.05 "
        "--flowSeed=2854691897 --a3bForwardLog=false --dumpRoutes=true"
    )
    token_a = shlex.split(a45)
    token_b = shlex.split(first)
    allowed = {"--framesCsv=" + str(A45), "--outDir=<A4.5-run-directory>", "--routing=aodv"}
    diffs = [(i, a, b) for i, (a, b) in enumerate(zip(token_a, token_b)) if a != b]
    diffs += [(i, "<missing>", b) for i, b in enumerate(token_b[len(token_a):], len(token_a))]
    if len(token_a) != len(token_b):
        raise SystemExit(f"token-count mismatch: A4.5={len(token_a)} pilot={len(token_b)}")
    unexpected = [(i, a, b) for i, a, b in diffs if not (a.startswith("--framesCsv=") or a.startswith("--outDir=") or a.startswith("--routing="))]
    if unexpected:
        raise SystemExit(f"unexpected token diff: {unexpected}")
    lines = ["# Amendment 10 dry run", f"variants={len(rows)}", f"output_root={OUT}", f"A4.5_frame_sha256={sha(A45)}", "", "Allowed token differences: framesCsv, outDir, routing", f"token_count={len(token_a)}", "", "First command:", "./ns3 run " + first, "", "All output directories created; ns-3 was not invoked."]
    (HERE / "dry_run.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("DRY-RUN PASS: 30 variants, token count", len(token_a), "and output directories created")


def run_one(row):
    meminfo = {line.split(":")[0]: line.split()[1] for line in Path("/proc/meminfo").read_text().splitlines()}
    available = int(meminfo.get("MemAvailable", 0))
    swap_used = int(meminfo.get("SwapTotal", 0)) - int(meminfo.get("SwapFree", 0))
    if available < 8 * 1024 * 1024 or swap_used != 0:
        return {"run_id": row["run_id"], "status": "not_started", "error": f"memory guard available={available} swap_used={swap_used}"}
    row["out"].mkdir(parents=True, exist_ok=True)
    if any(row["out"].iterdir()):
        return {"run_id": row["run_id"], "status": "not_started", "error": "output directory is not empty"}
    command_hash = hashlib.sha256(row["runtime"].encode()).hexdigest()
    (row["out"] / "command.txt").write_text("./ns3 run " + row["runtime"] + "\n", encoding="utf-8")
    started = time.time()
    with (row["out"] / "process.log").open("w", encoding="utf-8") as log:
        code = subprocess.call(["./ns3", "run", row["runtime"]], cwd=NS3, stdout=log, stderr=subprocess.STDOUT)
    return {"run_id": row["run_id"], "status": "success" if code == 0 else "failed", "exit_code": code, "elapsed_s": time.time() - started, "command_sha256": command_hash}


def run_all():
    rows = commands()
    results = []
    with ThreadPoolExecutor(max_workers=4) as pool:
        futures = {pool.submit(run_one, row): row for row in rows}
        for future in as_completed(futures):
            result = future.result()
            results.append(result)
            print(result, flush=True)
    with (HERE / "attempts_amendment_11.csv").open("w", newline="", encoding="utf-8") as f:
        fields = sorted({key for row in results for key in row})
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        writer.writeheader(); writer.writerows(sorted(results, key=lambda x: x["run_id"]))


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in {"dry-run", "run"}:
        raise SystemExit("usage: run_pilot.py dry-run|run")
    dry_run() if sys.argv[1] == "dry-run" else run_all()
