# BP0 Amendment 3 post-processing report

| Gate | Result | Basis |
|---|---|---|
| S1'' | PASS | Independent preflight and corrected tests passed |
| S2 | PASS | pooled geodesic bins >=3: 5/5 |
| S3 | FAIL | geodesic A-Dbar: Y=0.10459791133754608, E=0.17662204498896314 |
| S4 | PASS | Amendment 3 output manifest verified |

Generation audit: Y empty-pool=208; E infeasible p01>1=60; successful Y/E=752/180.
Y losses cluster in empty up/down pools; E losses are high-pi/short-L infeasible cells.
Step B: see stepB_static_baselines.csv; geodesic correlations are reported there.
S2 source-separated ranges/histograms/parameter correlations: see s2_bins.csv; pooled only is the gate.
S3 cells, disclosure statistics, and dominance flags: see s3_cells.csv.
E requested pi/L and realized edge fraction/up-duration data: see e_realized_durations.csv.
PROVENANCE: see PROVENANCE.md.
Beta pilot variants: 0/40
Protocol variants (Alpha ledger): 0

Decision: S2/S3 geodesic FAIL; stop and write widening/metric proposal; no P0 or pilot.
Decisions needed: literal A versus skeleton-relative A_rel before ns-3 data; pilot extension; widening if S2 failed; G0 resolution; Beta cap.
