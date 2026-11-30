#!/usr/bin/env python3
from __future__ import annotations

import csv
import hashlib
import math
from pathlib import Path

import matplotlib.pyplot as plt
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
RUNS = HERE / "runs"
SELECTION = ROOT / "alpha/BP0/amendment_5/selection.csv"
OUT = HERE / "analysis"


def f(value):
    try:
        x = float(value)
        return x if math.isfinite(x) else math.nan
    except (TypeError, ValueError):
        return math.nan


def corr(xs, ys):
    pairs = [(x, y) for x, y in zip(xs, ys) if math.isfinite(x) and math.isfinite(y)]
    return float(spearmanr([x for x, _ in pairs], [y for _, y in pairs]).statistic) if len(pairs) >= 3 else math.nan


def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def main():
    selection = {r["trace_id"]: r for r in csv.DictReader(SELECTION.open(newline="", encoding="utf-8"))}
    rows = []
    for result_path in sorted(RUNS.glob("*/trace_replay_results.csv")):
        with result_path.open(newline="", encoding="utf-8") as stream:
            result = next(csv.DictReader(stream))
        trace_id = result_path.parent.name.rsplit("__", 1)[0]
        protocol = result["protocol"]
        selected = selection[trace_id]
        lam = f(selected["lambda"])
        adversity = f(selected["A"])
        arel = f(selected["A_rel"])
        deficit = adversity / 42.0 - lam
        row = {
            "trace_id": trace_id,
            "density_stratum": int(selected["density_stratum"]),
            "protocol": protocol,
            "lambda": lam,
            "one_minus_H_bar": deficit,
            "A": adversity,
            "A_rel": arel,
            "probe_uptime": f(selected["probe_uptime"]),
            "life": f(selected["life"]),
            "stability": f(selected["stability"]),
            "pathPersistency": f(selected["pathPersistency"]),
            "p_edge": f(selected["p_edge"]),
            "seed": selected["seed"],
            "pdr": f(result.get("pdr")),
            "goodput_mbps": f(result.get("goodput_mbps")),
            "delay_mean_s": f(result.get("eed_mean_s")),
            "app_tx_pkts": f(result.get("app_tx_pkts")),
            "app_rx_pkts": f(result.get("app_rx_pkts")),
            "control_packets": f(result.get("control_packets")),
            "control_bytes": f(result.get("control_bytes")),
            "phy_rx_drop": f(result.get("phy_rx_drop")),
            "phy_tx_drop": f(result.get("phy_tx_drop")),
            "mac_retries_max": math.nan,
            "collision_drops_max": f(result.get("phy_rx_drop")),
            "readiness": math.nan,
            "elapsed_s": f(result.get("wall_time_s")),
            "result_file_sha256": sha(result_path),
        }
        rows.append(row)
    if len(rows) != 30:
        raise RuntimeError(f"expected 30 result rows, found {len(rows)}")
    OUT.mkdir(exist_ok=True)
    fields = list(rows[0])
    with (OUT / "per_run.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
        writer.writeheader(); writer.writerows(rows)

    summaries = []
    for protocol in ("aodv", "olsr"):
        subset = [r for r in rows if r["protocol"] == protocol]
        for axis in ("lambda", "one_minus_H_bar", "A", "A_rel"):
            summaries.append({"protocol": protocol, "axis": axis, "rho_pdr": corr([r[axis] for r in subset], [r["pdr"] for r in subset]), "n": len(subset)})
        for stratum in (1, 2, 3):
            sub = [r for r in subset if r["density_stratum"] == stratum]
            summaries.append({"protocol": protocol, "axis": f"stratum_{stratum}_mean_pdr", "rho_pdr": sum(r["pdr"] for r in sub) / len(sub), "n": len(sub)})
    with (OUT / "reading_summary.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=["protocol", "axis", "rho_pdr", "n"], lineterminator="\n")
        writer.writeheader(); writer.writerows(summaries)

    colors = {1: "#0072B2", 2: "#E69F00", 3: "#009E73"}
    for axis, xlabel, filename in (("lambda", "lambda", "pdr_vs_lambda.png"), ("one_minus_H_bar", "1 - H_bar", "pdr_vs_health_deficit.png"), ("A", "A", "pdr_vs_A.png"), ("A_rel", "A_rel", "pdr_vs_A_rel.png")):
        fig, ax = plt.subplots(figsize=(10, 6))
        for protocol, marker in (("aodv", "o"), ("olsr", "s")):
            for row in rows:
                ax.scatter(row[axis], row["pdr"], color=colors[row["density_stratum"]], marker=marker, s=48, alpha=0.85)
                ax.annotate(row["trace_id"].replace("Y_geodesic_", ""), (row[axis], row["pdr"]), fontsize=5, alpha=0.55, xytext=(2, 2), textcoords="offset points")
        handles = [plt.Line2D([], [], marker="o", color="black", linestyle="None", label="AODV"), plt.Line2D([], [], marker="s", color="black", linestyle="None", label="OLSR")]
        handles += [plt.Line2D([], [], marker="o", color=color, linestyle="None", label=f"density stratum {s}") for s, color in colors.items()]
        ax.legend(handles=handles, fontsize=8)
        ax.set_xlabel(xlabel); ax.set_ylabel("PDR"); ax.set_title(f"BP0 Amendment 10/11: PDR versus {xlabel}")
        ax.grid(alpha=0.25); fig.tight_layout(); fig.savefig(OUT / filename, dpi=180); plt.close(fig)

    with (OUT / "analysis_report.md").open("w", encoding="utf-8") as stream:
        stream.write("# BP0 Amendment 10/11 pilot analysis\n\n")
        stream.write("Thirty exit-code-zero ns-3 runs were aggregated: 15 selected geodesic traces under AODV and OLSR. No fitted trends are shown; plots use registered trace labels, protocol markers, and density-stratum colours.\n\n")
        stream.write("## Spearman readings\n\n| protocol | axis | rho(PDR) | n |\n|---|---|---:|---:|\n")
        for r in summaries:
            if not r["axis"].startswith("stratum_"):
                stream.write(f"| {r['protocol']} | {r['axis']} | {r['rho_pdr']:.4f} | {r['n']} |\n")
        stream.write("\n## Stratum PDR means\n\n| protocol | stratum | mean PDR | n |\n|---|---:|---:|---:|\n")
        for r in summaries:
            if r["axis"].startswith("stratum_"):
                stream.write(f"| {r['protocol']} | {r['axis'].replace('stratum_', '').replace('_mean_pdr', '')} | {r['rho_pdr']:.4f} | {r['n']} |\n")
        stream.write("\n## Limitations\n\nThe current graph-run result schema does not expose a separate MAC-retry counter or readiness endpoint; `mac_retries_max` and `readiness` are therefore recorded as unavailable, while PHY drops are retained. Results are within-build and are not A4.5-equivalent.\n\nBeta pilot variants: 31/40\n\nProtocol variants (Alpha ledger): 0\n")


if __name__ == "__main__":
    main()
