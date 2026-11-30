# Amendment 10 — dynamic accounting clarification, launcher fix, within-build pilot

Status: completed within-build pilot and descriptive aggregation.

- Source recovery: 15/15 selected JSONL traces found and SHA-256 verified.
- Derived inputs: 15 dense CSVs, each 120 dynamic prefix frames plus 300 source frames = 420 frames.
- Dry-run: PASS; 30 variants; only `framesCsv`, `outDir`, and `routing` differed from the A4.5 command form.
- Initial launch: 30/30 pre-launch resource-guard stops because used swap was 1,147,192 kB.
- Amendment 11 retry: 30/30 exit-code-zero ns-3 runs; 15 traces under AODV and OLSR.
- Every run applied 420 frames and produced `trace_replay_results.csv`.
- Primary plots: `analysis/pdr_vs_lambda.png` and `analysis/pdr_vs_health_deficit.png`.
- Secondary plots: `analysis/pdr_vs_A.png` and `analysis/pdr_vs_A_rel.png`.
- Aggregates: `analysis/per_run.csv` and `analysis/reading_summary.csv`.
- AODV Spearman rho(PDR, lambda)=0.4321; rho(PDR, 1-H_bar)=-0.9250; rho(PDR,A)=0.1393; rho(PDR,A_rel)=-0.3607.
- OLSR Spearman rho(PDR, lambda)=-0.2571; rho(PDR, 1-H_bar)=-0.4643; rho(PDR,A)=-0.5429; rho(PDR,A_rel)=-0.8357.
- AODV mean PDR by density strata 1/2/3: 0.5007 / 0.4724 / 0.3939.
- OLSR mean PDR by density strata 1/2/3: 0.1211 / 0.1256 / 0.0723.
- No fitted trends were used; trace labels, protocol markers, and stratum colours are retained.
- The current result schema does not expose a separate MAC-retry counter or readiness endpoint; these are recorded unavailable. PHY drops are retained.
- Determinism check: not entered.
- A4.5 equivalence: not claimed; this is within-build only.
- Beta pilot variants: 31/40.
- Protocol variants (Alpha ledger): 0.

Decision: stop the registered pilot. Any extension to other families, E-source traces, or a changed metric/reading rule requires a new amendment.
