# Stage B-R0 — realizability diagnosis

**Status:** preregistration; offline only. **Protocol variants: 0.**

## Scope

Graph `geodesic_N42_r1`; 44 ordered transmitting pairs (the 43 `phi=0.05` background pairs plus the probe pair, with the probe included once); existing pinned YaDyGaGa sampler only; `p_edge=0.5`; pool seed 11; 100,000 trials; 300-frame target horizon. No ns-3, no selector/library edits, no new sampler, and no protocol variants.

## Frozen numeric gates

- **G0 provenance:** PASS only if the current pinned-tree hashes match the registered Beta hashes and the registered tree/commit identity, and no unapproved copy differs. Any mismatch is FAIL; do not revert or re-pin.
- **G1 pool diagnostic:** pre-set flag `sampler-starved` if fewer than 1.0% of distinct sampled statuses/trials have up-count in [15,29], inclusive.
- **G2 LP:** solve exact scipy HiGHS LP for each target `L*` in {0.1,0.2,0.3,0.4,0.5,0.6,0.7,0.8,0.9}; PASS at `L*=0.5` iff `eps* <= 0.05`, where `eps*` is the L-infinity pair-marginal error. The gate is not based on mean error. Report the first target where `eps* > 0.05`.
- **G3 integer rounding:** run only if G2 passes. PASS iff all 44 realized 300-frame lives are within `0.5 +/- 0.05`. Record deterministic solver/node budget and best bound/gap.
- **G4 union pool:** run only if G2 fails. Add five independent 100,000-trial pools using existing sampler at `p_edge` {0.1,0.2,0.3,0.4,0.5}, seeds {101,102,103,104,105}, in isolated child processes with a 60-second timeout and no retries. PASS iff union-pool LP `eps* <= 0.05` at `L*=0.5`; report which p_edge supplies positive LP weight. If FAIL, stop.

## Definitions and methods

`x[s,p]` is the Boolean reachability status for pair `p` in distinct status `s`. The pool histogram uses all generated trial statuses, while the LP uses one variable per distinct status and no heuristic selection. The LP minimizes `eps` subject to `|sum_s w_s*x[s,p]-L*| <= eps`, `sum_s w_s=1`, and `w_s>=0`. Binding pairs satisfy the optimal absolute-error constraint within `1e-8`.

Step 3, if authorized by G2, is an integer program over status multiplicities, with integer counts summing to 300 and objective minimizing the maximum pair error. Fixed deterministic solver/node/iteration settings must be recorded before execution. No time ordering, stability, or persistency claim is made.

The `0.89` provenance is a read-only audit question; if the record does not define it precisely, report it as undefined rather than assigning a meaning.

## Fixed commands and outputs

`run.sh` is the sole execution entry point. Per-run and per-pool data are CSV. Outputs include `pool_histogram.csv`, `lp_frontier.csv`, `lp_weights.csv` if solved, `g4_pool_histogram.csv` and `g4_lp_frontier.csv` if needed, one `MANIFEST.sha256`, `gates.md`, `report.md`, and `proposals.md`. Sample SD uses `ddof=1` where applicable.

No result-dependent threshold, seed, pool size, or p_edge value may be changed after this preregistration.
