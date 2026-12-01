#!/usr/bin/env python3
"""Aggregate completed B6 E-only replays and create topology-coloured plots."""
from __future__ import annotations
import csv, json, math, statistics
from collections import defaultdict
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE / "runs_e_only"
RESULTS = ROOT / "ns3-results"
OUT = HERE / "analysis"
FAMILIES = ("geodesic", "rgg", "ws", "er", "ba")
COLORS = {"geodesic":"#0072B2", "rgg":"#D55E00", "ws":"#009E73", "er":"#CC79A7", "ba":"#E69F00"}
PROTOCOLS = ("aodv", "olsr")
METRICS = {
    "probe_pdr": ("Probe PDR", "ratio"),
    "background_pdr_median": ("Background median PDR", "ratio"),
    "background_pdr_p10": ("Background PDR p10", "ratio"),
    "goodput_mbps": ("Goodput (Mbps)", "value"),
    "eed_mean_s": ("Mean end-to-end delay (s)", "value"),
    "control_bytes": ("Control bytes", "value"),
    "phy_rx_drop": ("PHY RX drops", "value"),
    "aodv_rerr_packets": ("AODV RERR packets", "value"),
    "oracle_uptime_ratio": ("Oracle uptime ratio", "ratio"),
    "oracle_path_identity_retention": ("Oracle path identity retention", "ratio"),
}

def num(x):
    try:
        v = float(x)
        return v if math.isfinite(v) else math.nan
    except (TypeError, ValueError):
        return math.nan

def read_csv(path):
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def q(values, p):
    values = sorted(x for x in values if math.isfinite(x))
    return float(np.quantile(values, p, method="linear")) if values else math.nan

def load():
    plan = {r["run_id"]: r for r in read_csv(ROOT / "plan.csv")}
    ledger = [json.loads(line) for line in (ROOT / "protocol_ledger.jsonl").open(encoding="utf-8")]
    if len(ledger) != 100 or any(r.get("status") != "success" for r in ledger):
        raise RuntimeError("B6 ledger is not exactly 100 successful rows")
    output = []
    for record in ledger:
        run_id = record["run_id"]
        row = dict(plan[run_id])
        result_file = Path(row["output_dir"]) / "trace_replay_results.csv"
        trace = read_csv(result_file)
        if len(trace) != 1:
            raise RuntimeError(f"expected one trace result: {result_file}")
        result = trace[0]
        protocol = row["protocol"]
        flows = read_csv(Path(row["output_dir"]) / "flows.csv")
        pflows = [x for x in flows if x.get("protocol") == protocol]
        probe = [x for x in pflows if x.get("is_probe") == "1"]
        background = [x for x in pflows if x.get("is_probe") != "1"]
        probe_pdr = num(probe[0].get("delivered_unique_packets")) / num(probe[0].get("offered_packets")) if probe and num(probe[0].get("offered_packets")) else math.nan
        bg_pdr = [num(x.get("delivered_unique_packets")) / num(x.get("offered_packets")) for x in background if num(x.get("offered_packets"))]
        row.update({"protocol": protocol, "probe_pdr": probe_pdr,
                    "background_pdr_median": q(bg_pdr, .5), "background_pdr_p10": q(bg_pdr, .1)})
        for key in METRICS:
            if key not in row:
                row[key] = num(result.get(key))
        row["A"] = num(row["A"]); row["candidate_rank"] = int(row["candidate_rank"]); row["N"] = int(row["N"])
        row["pi"] = num(row["pi"]); row["mean_up_duration"] = num(row["mean_up_duration"])
        row["color"] = COLORS[row["family"]]
        output.append(row)
    return output

def write_csv(path, rows):
    fields = ["N", "protocol", "family", "candidate_rank", "target_rank", "run_id", "A", "pi", "mean_up_duration"] + list(METRICS)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore"); w.writeheader(); w.writerows(rows)

def plot_metric(rows, n, protocol, key, title, kind):
    fig, ax = plt.subplots(figsize=(10.5, 6.4), constrained_layout=True)
    subset = [r for r in rows if r["N"] == n and r["protocol"] == protocol]
    for family in FAMILIES:
        data = sorted((r for r in subset if r["family"] == family), key=lambda r: r["A"])
        x = [r["A"] for r in data]; y = [r[key] for r in data]
        ax.plot(x, y, marker="o", linewidth=2, markersize=6, color=COLORS[family], label=family.upper())
    # Across-topology summary at each registered rank: mean with Q1/Q4 band.
    by_rank = defaultdict(list)
    for r in subset:
        if math.isfinite(r[key]): by_rank[r["candidate_rank"]].append(r[key])
    ranks = sorted(by_rank)
    if ranks:
        # Rank-position summary uses the median A of the corresponding rank as x.
        sx = [statistics.mean(r["A"] for r in subset if r["candidate_rank"] == rank) for rank in ranks]
        sy = [statistics.mean(by_rank[rank]) for rank in ranks]
        lo = [q(by_rank[rank], .25) for rank in ranks]; hi = [q(by_rank[rank], .75) for rank in ranks]
        ax.plot(sx, sy, color="#333333", linestyle="--", linewidth=1.5, marker="D", markersize=4, label="all-topology mean")
        if any(lo[i] != hi[i] for i in range(len(lo))): ax.fill_between(sx, lo, hi, color="#777777", alpha=.15, label="Q1–Q4 across families")
    ax.set_xlabel("Adversity A (literal BP0 metric)")
    ax.set_ylabel(title)
    ax.set_title(f"B6 E-only: {title} vs adversity — {protocol.upper()}, N={n}")
    ax.grid(True, alpha=.25); ax.legend(ncol=3, fontsize=8)
    ax.spines["top"].set_visible(False); ax.spines["right"].set_visible(False)
    ax.text(.01, -.16, "Lines: topology families; dashed line: mean across families at each selected rank. Descriptive only.", transform=ax.transAxes, fontsize=8)
    fig.savefig(OUT / f"N{n}" / protocol / f"{key}_vs_A.png", dpi=180); plt.close(fig)

def dashboard(rows, n, protocol):
    subset = [r for r in rows if r["N"] == n and r["protocol"] == protocol]
    fig, axes = plt.subplots(2, 3, figsize=(15, 8.5), constrained_layout=True)
    for ax, key in zip(axes.flat, ("probe_pdr", "background_pdr_median", "goodput_mbps", "eed_mean_s", "control_bytes", "oracle_uptime_ratio")):
        title, _ = METRICS[key]
        for family in FAMILIES:
            data = sorted((r for r in subset if r["family"] == family), key=lambda r: r["A"])
            ax.plot([r["A"] for r in data], [r[key] for r in data], marker="o", color=COLORS[family], label=family.upper())
        ax.set_title(title, fontsize=10); ax.grid(True, alpha=.22); ax.set_xlabel("A")
    axes[0, 0].legend(ncol=2, fontsize=7)
    fig.suptitle(f"B6 E-only network behavior dashboard — {protocol.upper()}, N={n}")
    fig.savefig(OUT / f"N{n}" / protocol / "dashboard.png", dpi=180); plt.close(fig)

def main():
    data = load(); OUT.mkdir(exist_ok=True)
    write_csv(OUT / "b6_analysis_summary.csv", data)
    for n in (42, 92):
        for protocol in PROTOCOLS:
            (OUT / f"N{n}" / protocol).mkdir(parents=True, exist_ok=True)
            for key, (title, kind) in METRICS.items(): plot_metric(data, n, protocol, key, title, kind)
            dashboard(data, n, protocol)
    metadata = {"rows": len(data), "sizes": [42, 92], "protocols": list(PROTOCOLS), "families": list(FAMILIES), "plots_per_protocol": len(METRICS) + 1, "q_band": "Q1-Q4 across topology families at each selected rank when non-degenerate"}
    (OUT / "analysis_metadata.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(metadata, indent=2))

if __name__ == "__main__": main()
