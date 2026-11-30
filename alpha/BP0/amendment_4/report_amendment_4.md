# BP0 Amendment 4 post-mortem

| Gate decision | Status |
|---|---|
| S2 | PASS |
| S3 | FAIL; unchanged | geodesic rho(A,Dbar) Y=0.1046, E=0.1766 |

Written after BP0 results; descriptive only. Existing outputs were read-only; no generation, P0, or ns-3 run. S3 was not rescued or relaxed.
Geodesic Dbar: see dbar_distribution.csv for zero fractions, quantiles, and tie counts; ties/near-zero values are assessed there.
Rank correlations: rank_correlations.csv. Y and E are never pooled.
Within-stratum ranges/SDs and density-dominated flags: within_strata.csv.
Variance partition (descriptive R2): variance_partition.csv.
Per-term plots with legends: per_term_Y_geodesic.png and per_term_E_geodesic.png; analogous plots exist for all families.
Proposal, post hoc: future tracking covariates mean E_glob and probe uptime; proposal thresholds rho>=0.6 for tracking and |rho|<0.3 for flatness.
Proposal, post hoc: report lambda and 1-H_bar as a two-axis diagnostic alongside scalar A; no adoption.
PROVENANCE: see PROVENANCE.md.
Beta pilot variants: 0/40
Protocol variants (Alpha ledger): 0

Stop: no P0 and no ns-3.
Decisions needed: waive S3 for the pilot as an explicit deviation or amend the gate; two-axis plot versus scalar A; A versus A_rel; G0; Beta cap.
