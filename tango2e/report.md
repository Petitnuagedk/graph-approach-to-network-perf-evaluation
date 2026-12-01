# Addendum — alternate topology: rgg N=42

The E-only B5 continuation completed all 12 feasible and 4 infeasible cells for `rgg_N42_r1`. Tango2-E analyzed the stratum with seeds 42 and 43–47, using the corrected static-skeleton realized-pi denominator and no Y or ns-3 work.

Effective levels were 7 and pooled replication SD(ddof=1) was 0.0102258. The nearest-rank A/N values were 1.05225, 1.13802, 1.32718, 1.33682, and 1.62749; adjacent gaps were 0.0857724, 0.189160, 0.00964353, and 0.290663. The effective-level gate passed, but the rank-gap gate failed because the third gap was below `2 * SD` (0.0204516). `eta2(pi)=0.3484`, `eta2(L)=0.6594`, and the `lambda>0.9` share was 0.

This shows that the E method's separation is topology-dependent: rgg N=42 does not reproduce the clean geodesic-N42 rank separation. Detailed outputs are in [rgg_N42/report.md](rgg_N42/report.md), [rgg_N42/e1_baseline.csv](rgg_N42/e1_baseline.csv), [rgg_N42/e1_replication.csv](rgg_N42/e1_replication.csv), and [rgg_N42/e_result.json](rgg_N42/e_result.json). No further topology was substituted or run.
# Tango2-E report

**Status:** E1/E2 completed; registered gates passed for the one completed stratum. Zero ns-3 runs and zero protocol variants.

Preregistration SHA-256 after the diagnostic amendment: `9988eef64b135b9492d48788dd742cd8182cc207389c9c6277b219e773dcf1e5`. The pre-amendment hash was preserved in the amendment. BP0 source hash: `6aa4f9386eb5091d4f799f2f337e902b1cd4ed0b74dde9676bc722b63d97ed35`.
The exact E code uses p10=1/L, p01=pi*p10/(1-pi), Bernoulli(pi) initial edge states, and skeleton-restricted edges. Infeasible cells are recorded as `infeasible_p01_gt_1`.

The grid has 12 feasible and 4 infeasible cells per stratum. Infeasible cells: (pi=0.7,L=2.0), (pi=0.9,L=2.0), (pi=0.9,L=4.0), (pi=0.9,L=8.0).
Only geodesic N=42 E was complete at the snapshot (12 feasible files); no second completed E stratum existed and none was substituted.

Effective levels: 8. Pooled replication SD (ddof=1): 0.00924407. Rank A/N values: 1.07723, 1.14152, 1.31855, 1.44289, 1.64956. Adjacent gaps: 0.0642847, 0.177032, 0.124336, 0.20667.
Gates: effective levels >=5: PASS; all rank gaps >2 SD: PASS.
eta2(pi)=0.2879; eta2(L)=0.8350; lambda>0.9 share=0.0833. Four descriptive monotonicity violations occurred: fixed L=4 (one), L=8 (one), and L=16 (two); fixed-pi monotonicity had none.

The value 1.15574 was a measurement bug, not a generator ratio: BP0's `mean_edge_up_fraction` divides by the number of edges in the first generated frame, rather than by the 120-edge static skeleton. The first-frame denominator can be smaller, so the historical field can exceed one. It is retained as historical evidence but is not a realized pi fraction. The corrected audit divides total active edge-time by 300 times the static skeleton edge count; corrected realized pi is 0.283222–0.901722. The largest absolute relative error from requested pi is about 5.59%, below the previously noted 7.6% up-duration error. Regenerated mean up-duration was 1.99958–15.7175; S-R usable probe-uptime was 0.183333–1.0. Full correction data are in [e_pi_audit.csv](e_pi_audit.csv).

Five nearest-rank cells used for the E rank summary:

| pi | L | A/N | S-R uptime |
|---:|---:|---:|---:|
| 0.3 | 16 | 1.077232 | 0.250000 |
| 0.5 | 16 | 1.141517 | 0.980000 |
| 0.3 | 4 | 1.318549 | 0.303333 |
| 0.3 | 2 | 1.442885 | 0.263333 |
| 0.5 | 2 | 1.649555 | 0.923333 |

Separate Y T1 reference, geodesic N=42, 680 feasible cells: nearest-rank A/N values 0.894121, 1.51537, 1.60126, 1.64260, 1.67261. E and Y were not pooled and no shared plot was created.

The E gate passed on the available completed stratum, but only one E stratum was available. At the audit boundary, no other E stratum had 12 feasible files plus four infeasible outcomes; therefore no BA/ER/N=162 substitution or partial-stratum extension was run. The audit stops pending completion of each exact stratum and authorization for the extension.

## Multi-pair S-R robustness audit

The registered result used one A1-selected S-R pair. A secondary audit reused the same 12 snapshots across all 861 unordered node pairs; it generated no new frames. For the five rank cells, all-pair median uptimes were: (pi=0.3,L=16) 0.3733, (0.5,16) 0.9600, (0.3,4) 0.3667, (0.3,2) 0.3633, and (0.5,2) 0.9533. Their all-pair 5th–95th percentile ranges were respectively 0.2167–0.6167, 0.9100–1.0000, 0.2800–0.5733, 0.2800–0.5733, and 0.9300–0.9733. The registered pair remains the primary measure; full per-cell and per-pair results are in [e_multipair_sr.csv](e_multipair_sr.csv) and [e_multipair_pair_uptime.csv](e_multipair_pair_uptime.csv). This confirms that S-R uptime is pair-dependent, especially for low-pi cells, but does not alter the rank-cell A/N analysis.
