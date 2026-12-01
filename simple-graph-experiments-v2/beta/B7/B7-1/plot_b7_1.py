#!/usr/bin/env python3
"""B7-1 seed/noise plots following the B6 topology-coloured plotting style."""
from __future__ import annotations
import csv, json, math, statistics
from collections import defaultdict
from pathlib import Path
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
DATA = HERE / "b7_1_analysis" / "per_replay.csv"
OUT = HERE / "b7_1_analysis" / "plots"
FAMILIES = ("geodesic", "rgg", "ws", "er", "ba")
PROTOCOLS = ("aodv", "olsr")
SEEDS = (42, 43, 44)
COLORS = {"geodesic":"#0072B2", "rgg":"#D55E00", "ws":"#009E73", "er":"#CC79A7", "ba":"#E69F00"}
METRICS = {
    "probe_pdr": ("Probe PDR", "ratio"),
    "background_pdr_median": ("Background median PDR", "ratio"),
    "goodput_mbps": ("Goodput (Mbps)", "value"),
    "eed_mean_s": ("Mean end-to-end delay (s)", "value"),
    "control_bytes": ("Control bytes", "value"),
    "oracle_uptime_ratio": ("Oracle uptime ratio", "ratio"),
}

def num(value):
    try:
        x = float(value)
        return x if math.isfinite(x) else math.nan
    except (TypeError, ValueError):
        return math.nan

def load():
    with DATA.open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))

def groups(rows, n, protocol, metric):
    out = defaultdict(list)
    for row in rows:
        if int(row["N"]) == n and row["protocol"] == protocol:
            value = num(row[metric])
            if math.isfinite(value):
                out[(row["family"], float(row["A"]))].append((int(row["seed"]), value))
    return out

def plot_metric(rows, n, protocol, metric, title, kind):
    grouped = groups(rows, n, protocol, metric)
    fig, ax = plt.subplots(figsize=(10.5, 6.4), constrained_layout=True)
    for family in FAMILIES:
        points = sorted((a, vals) for (fam, a), vals in grouped.items() if fam == family)
        for a, vals in points:
            ys = [v for _, v in vals]
            ax.scatter([a] * len(ys), ys, color=COLORS[family], alpha=.42, s=28, zorder=2)
            mean = statistics.mean(ys)
            sd = statistics.stdev(ys) if len(ys) > 1 else 0.0
            ax.errorbar(a, mean, yerr=sd, color=COLORS[family], marker="o", markersize=6,
                        capsize=3, linewidth=1.5, zorder=3)
    ax.set_xlabel("Adversity A (literal BP0 metric)")
    ax.set_ylabel(title)
    ax.set_title(f"B7-1 E-only seed variation: {title} vs adversity — {protocol.upper()}, N={n}")
    ax.grid(True, alpha=.25)
    handles = [plt.Line2D([0], [0], color=COLORS[f], marker="o", label=f.upper()) for f in FAMILIES]
    ax.legend(handles=handles, ncol=3, fontsize=8)
    ax.spines["top"].set_visible(False); ax.spines["right"].set_visible(False)
    ax.text(.01, -.16, "Points: seeds 42–44; markers/error bars: mean ± sample SD; descriptive only.", transform=ax.transAxes, fontsize=8)
    path = OUT / f"N{n}" / protocol / f"{metric}_vs_A.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=180); plt.close(fig)

def dashboard(rows, n, protocol):
    fig, axes = plt.subplots(2, 3, figsize=(15, 8.5), constrained_layout=True)
    grouped_metrics = {key: groups(rows, n, protocol, key) for key in METRICS}
    for ax, key in zip(axes.flat, METRICS):
        title, _ = METRICS[key]
        grouped = grouped_metrics[key]
        for family in FAMILIES:
            points = sorted((a, vals) for (fam, a), vals in grouped.items() if fam == family)
            x = [a for a, _ in points]
            y = [statistics.mean(v for _, v in vals) for _, vals in points]
            ax.plot(x, y, marker="o", color=COLORS[family], label=family.upper())
        ax.set_title(title, fontsize=10); ax.grid(True, alpha=.22); ax.set_xlabel("A")
    axes[0, 0].legend(ncol=2, fontsize=7)
    fig.suptitle(f"B7-1 E-only seed-mean dashboard — {protocol.upper()}, N={n}")
    path = OUT / f"N{n}" / protocol / "dashboard.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=180); plt.close(fig)

def main():
    rows = load()
    for n in (42, 92):
        for protocol in PROTOCOLS:
            for metric, (title, kind) in METRICS.items():
                plot_metric(rows, n, protocol, metric, title, kind)
            dashboard(rows, n, protocol)
    metadata = {"rows": len(rows), "sizes": [42, 92], "protocols": list(PROTOCOLS), "families": list(FAMILIES), "seeds": list(SEEDS), "plots_per_protocol": len(METRICS) + 1, "error_bars": "sample SD across available seeds", "style": "B6 topology-coloured plots"}
    (OUT / "plot_metadata.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(metadata, indent=2))

if __name__ == "__main__":
    main()
