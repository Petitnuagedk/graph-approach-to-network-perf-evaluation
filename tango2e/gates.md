# Addendum — alternate topology — rgg N=42 — 2026-11-30

- **Status:** executed; stopped after this stratum.
- **Completion:** 12 feasible E cells and 4 infeasible cells completed and hash-verified.
- **Resolution:** effective levels = 7, so the level-count gate **PASS**. Pooled SD(ddof=1) = 0.0102258; the third nearest-rank gap = 0.00964353, below `2 * SD = 0.0204516`, so the rank-gap gate **FAIL**.
- **Interpretation:** E rank separation is topology-dependent. The rgg N=42 result does not reproduce the geodesic N=42 separation. No adaptation, substitution, Y pooling, ns-3 run, or protocol variant was performed.
# Tango2-E gates

## 2026-11-30 — Edge-Markovian adversity range

- **Status:** executed; E0 and E1 completed; E2 recorded; stop pending authorization.
- **Prerequisite:** PASS. The frozen preregistration, BP0 source, graph skeleton, feasibility table, completed files, and scratch hashes were definite and verified.
- **Completion:** one completed E stratum, geodesic N=42, with 12 feasible cells; four registered cells were infeasible because `p01 > 1`. No second completed stratum existed and none was substituted.
- **Resolution gates:** PASS. Effective levels = 8 (threshold >= 5); all four nearest-rank adjacent gaps exceeded `2 * pooled SD`, with pooled SD(ddof=1) = 0.00924407.
- **Descriptive findings:** `eta2(pi)=0.2879`, `eta2(L)=0.8350`, and `lambda>0.9` share = 0.0833. Four fixed-L monotonicity violations were recorded; fixed-pi monotonicity had none.
- **Protocol constraints:** zero ns-3 runs, zero protocol variants, no pooling with Y, and no modification of B5 or historical artifacts.
- **Decision:** PASS for the available completed stratum; stop before any wider grid, second stratum, or Tango2 follow-on.

## Amendment — Correct static-skeleton denominator for realized pi — 2026-11-30

- **Status:** executed diagnostic correction.
- **Finding:** the historical `mean_edge_up_fraction` field used `frames[0].number_of_edges()` as denominator. It is therefore denominator-relative and can exceed one; `1.15574` is not a fraction and is not used for fidelity conclusions.
- **Corrected result:** static geodesic N=42 skeleton has 120 edges; corrected realized pi range is 0.283222–0.901722, with maximum absolute relative error about 5.59%.
- **Decision:** rank-cell values remain valid; corrected requested-versus-realized comparison supersedes the mislabeled historical field. Additional E strata remain pending exact completion and will be analyzed stratum-by-stratum without substitution.

## Amendment — Multi-pair S-R robustness audit — 2026-11-30

- **Status:** executed diagnostic audit.
- **Scope:** all 861 unordered node pairs over the 12 existing geodesic N=42 E snapshots; no regenerated frames and no protocol variants.
- **Finding:** the registered A1 pair is one pair, not an all-pairs average. S-R uptime is pair-dependent; the five rank-cell all-pair median uptimes range from 0.3633 to 0.9600, with wider dispersion in low-pi cells.
- **Decision:** retain the registered pair as primary, report the all-pair distribution as secondary robustness evidence, and do not change A/N ranks or gates.