# B6 E-only ns-3 replay preparation

**Status:** prepared only; no ns-3 process was launched.

This directory contains the guarded runner for the amended E-only B6 follow-on. It reads the completed B5 E ledger, verifies all ten amended family-size strata contain exactly 12 feasible and 4 infeasible outcomes, selects the five registered adversity ranks within each stratum, and creates fresh replay inputs.

The prepared plan contains:

- 10 family-size strata (`N=42,92` × five families);
- 50 selected E cells, five per stratum;
- 2 protocols per cell (`AODV`, `OLSR`);
- 100 protocol variants total;
- no Y rows, N=162 rows, DSDV, retries, substitutions, or pooling.

The runner is [run_b6.py](run_b6.py). Running it without arguments is plan-only and produced [runs_e_only/plan.csv](runs_e_only/plan.csv). The generated replay matrices are under [runs_e_only/inputs](runs_e_only/inputs), and the selected-cell ledger is [runs_e_only/selected_cells.csv](runs_e_only/selected_cells.csv).

ns-3 execution requires an explicit `--execute` flag and an ns-3 root. The script refuses a non-empty output root, checks the B5 frame and graph hashes, enforces the memory/swap guard, uses at most two workers, and emits progress suitable for non-interactive logs. Do not execute until the B6 preregistration and G0–G3 gate entry authorize protocol execution.

## Post-analysis

The completed replay outputs were aggregated by [analyze_b6.py](analyze_b6.py). The resulting [analysis report](analysis/report.md) contains separate [N=42 plots](analysis/N42/) and [N=92 plots](analysis/N92/), each with AODV and OLSR subfolders. Figures use fixed topology-family colors, family lines, and a cross-topology mean with a Q1–Q4 band where the family values differ. The machine-readable joined data are in [b6_analysis_summary.csv](analysis/b6_analysis_summary.csv).
