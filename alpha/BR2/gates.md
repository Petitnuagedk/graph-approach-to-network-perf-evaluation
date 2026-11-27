# BR2 gates

Protocol variants: 0.

| Gate | Result | Evidence |
|---|---|---|
| Preregistration | PASS | `prereg_hash.log`; hash recorded before computation |
| Status graph | FAIL / temporally sparse | h=2 largest fraction 0.0111 and mean degree 0.2554; h=4 mean degree 1.3432 |
| Corrected temporal LP | INDETERMINATE / resource limit | All 48 preregistered cells retained in `temporal_lp.csv`; no silent subsampling; no epsilon returned |
| Constructive circulation | NOT RUN | No temporal LP cell passed or returned an epsilon |
| Subset fallback | PARTIAL | Life LP ran for all 30 subset rows; corrected temporal fallback not run because best full-pair h was not established |
| G0 provenance | OPEN | Preserved from prior stages |
| K=1 CP-SAT | SKIPPED | Explicit user instruction |

The full-pool sparse LP attempt exceeded the offline resource envelope before producing a cell result. This is a resource result, not an infeasibility claim. Post-result interpretation is written after BR2 results.
