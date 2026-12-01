# B6 E-only post-analysis

**Status:** completed for 100/100 successful protocol replays. This report is descriptive; it does not rank topologies or establish causality.

## Design

The analysis joins each ns-3 result to its selected B5 E adversity value `A`, source parameters `(pi, L)`, topology family, size, selected rank, and routing protocol. It produces separate `N42/` and `N92/` folders, with separate AODV and OLSR subfolders.

Each protocol folder contains one plot per behavior metric plus a dashboard. Topology families use fixed colors across all figures: geodesic blue, rgg orange, ws green, er purple, and ba yellow. Solid colored lines show the five family-specific selected cells ordered by realized `A`. The dashed gray line is the mean across topology families at each selected rank. Where the family values differ, the gray band spans Q1–Q4 across families; with only one observation per family/rank, this is a cross-topology descriptive band, not a replication confidence interval.

## Metrics plotted

Probe PDR, background median PDR, background PDR p10, goodput, mean end-to-end delay, control bytes, PHY RX drops, AODV RERR packets, oracle uptime ratio, and oracle path-identity retention. The dashboard combines probe PDR, background median PDR, goodput, delay, control bytes, and oracle uptime.

## Descriptive coverage

| N | protocol | rows | mean probe PDR | mean goodput (Mbps) | mean background p10 |
|---:|:---:|---:|---:|---:|---:|
| 42 | AODV | 25 | 0.5952 | 1.4825 | 0.5432 |
| 42 | OLSR | 25 | 0.2702 | 0.7891 | 0.2661 |
| 92 | AODV | 25 | 0.4934 | 1.7820 | 0.4428 |
| 92 | OLSR | 25 | 0.3038 | 1.1142 | 0.2912 |

These means combine five topology families and five selected adversity ranks within each size/protocol and should not be read as a topology ranking or a causal effect of `A`.

## Files

- [summary CSV](b6_analysis_summary.csv)
- [N=42 plots](N42/)
- [N=92 plots](N92/)
- [analysis metadata](analysis_metadata.json)
- [aggregation script](../analyze_b6.py)

The result ledger remains [the B6 protocol ledger](../runs_e_only/protocol_ledger.jsonl). No replay output was overwritten.
