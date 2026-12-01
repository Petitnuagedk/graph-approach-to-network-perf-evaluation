# Tango2-E preregistration — Edge-Markovian adversity range

**Registered:** 2026-11-30. **Status:** generator/metric only. **Report variants spent:** 0. No ns-3 executable, protocol variant, B5 output, running materializer, or historical artifact may be modified. All outputs are under `tango2e/`. E and Y remain separate source classes and are never pooled.

## Frozen source and registered inputs

Use the registered E generator exactly from [alpha/BP0/run_bp0.py](../alpha/BP0/run_bp0.py): `gen_e(g,s,d,pi,L,seed)`, with `F=300`, `pi={0.3,0.5,0.7,0.9}`, mean up-duration `L={2,4,8,16}`, and seed 42 for the registered files. The transition probabilities are `p10=1/L` and `p01=pi*p10/(1-pi)`. A cell is infeasible when `p01>1`; it is recorded as infeasible and is not clamped or substituted. Each edge of the supplied static skeleton is simulated independently; its initial state is drawn as `Bernoulli(pi)` using the seeded RNG. No edges outside the skeleton are introduced.

Use the exact BP0 `metric_trace` implementation. The recorded unit is `A/N = lambda + (1-H_bar)`, with `lambda`, `H_bar`, and all stored metric fields retained. This is the coded implementation corresponding to [adversity.tex](../adversity.tex); any implementation detail is reported descriptively, not silently changed.

## E0 preflight

Copy only stable, completed E frame files from B5's reduced E directory to `tango2e/scratch_snapshot/`, verifying gzip/JSONL integrity and recorded frame hashes. Do not copy Y files. Compute the full registered feasibility table and list every `p01>1` cell. Determine whether the materializer skips, records, or stops on infeasible cells from the exact code and existing ledger/files. List completed E strata and counts against the exact feasible-cell count. Verify BP0 source hash, graph skeleton hashes, and the absence/resource status of the materializer boundary.

**E0 gate:** the feasible set, materializer behavior, source identity, and completed-stratum status must be definite. Any hash mismatch or ambiguous/inconsistent infeasible handling stops E0.

## E1 resolution on completed E strata

For every completed E stratum, report `A/N`, `lambda`, and `H_bar` for every feasible `(pi,L)` cell, using the scratch-copied registered file and ledger data. Regenerate every feasible cell with seeds 43, 44, 45, 46, and 47 on the two smallest completed E strata. If fewer than two completed strata exist, report that fact and analyze only the available completed strata; do not substitute another stratum.

Use per-cell sample standard deviation with `ddof=1` and report pooled SD. Sort feasible cells by `A/N`; start a new effective level when the gap to the previous level exceeds `2 × pooled SD`. The effective-level count is the number of resulting levels. Apply B5's registered nearest-rank rule to feasible E cells and report rank-cell `A/N` values and adjacent gaps. Do not redefine the T1 rules.

Report descriptive eta-squared for `pi` and `L`, the share of cells with `lambda>0.9`, realized pi and realized mean up-duration from traces versus requested values, and S-R usable uptime with its range. Report monotonicity violations at fixed `L` and fixed `pi`; monotonicity is descriptive only. If more than 70% of adversity variance is explained by `pi` alone, flag E ranks as mostly density/connectivity ranks rather than temporal-dynamics ranks.

**E1 gates per completed stratum:** at least 5 effective levels under the T1 rule, and every adjacent B5 rank-cell pair differs by more than `2 × pooled SD` in `A/N`. A failed gate stops E1; no adaptation is permitted.

## E2 report and stop

Report per-stratum gate outcomes, E effective-level counts, and separate Y T1 reference rows without pooling or shared plots. Interpret outcomes only descriptively: passing E can carry adversity stratification; failure with few feasible cells indicates the registered grid cannot supply five ranks; failure by noise indicates replication is needed. Any wider grid is only a proposal for later authorization. Create per-run CSV data, `MANIFEST.sha256`, `run.sh`, and a report of at most 120 lines. Append one gate entry to `tango2e/gates.md` and stop at the end awaiting authorization.

**Common gates:** maximum two workers; run at `nice 19`; do not launch if `MemAvailable<8 GiB` or swap is active; sample B5 materializer write rate before and during; reduce to one worker if the rate falls by more than 15%; no silent retries, clamping, substitution, or overwriting.

## Amendment — Correct static-skeleton denominator for realized pi

**Date:** 2026-11-30. **Status:** authorized diagnostic correction. **Scope:** audit the recorded `mean_edge_up_fraction` field and produce a corrected requested-versus-realized pi comparison without regenerating E traces, changing rank-cell values, or modifying B5 inputs. **Decision:** the existing BP0 metric field is not a realized fraction of the registered static skeleton when its denominator is `frames[0].number_of_edges()`; recompute realized pi as total active edge-time divided by `F * static_skeleton_edges`. Preserve the original field as historical evidence, label it as denominator-relative, and use only the corrected value for fidelity conclusions. **Superseded preregistration text SHA-256:** `c5a63bae3eb170a00db90096397c66cf686ed4dfa279782e1de18f8768ffd63d`.

The requested extension remains stratum-by-stratum. Analyze additional E strata only after their exact 12 feasible files and four infeasible ledger outcomes are complete; do not substitute a different family or size. Any corrected audit must retain a visible progress indicator for work expected to exceed one minute and must stop before any wider grid or Tango2 follow-on.

## Amendment — Multi-pair S-R robustness audit

**Date:** 2026-11-30. **Status:** authorized diagnostic audit. **Scope:** replace the single registered A1 probe pair only for a descriptive robustness check using every unordered node pair in the completed geodesic N=42 skeleton. Reuse the 12 existing E frame files; do not regenerate frames, add protocol variants, alter rank-cell `A/N`, or pool E with Y. For each pair, report usable uptime across the 300 frames and summarize the five nearest-rank cells by the distribution of pair uptimes. **Decision:** retain the registered pair as the primary result and treat all-pair values as a secondary robustness analysis. **Superseded preregistration text SHA-256:** `9988eef64b135b9492d48788dd742cd8182cc207389c9c6277b219e773dcf1e5`.

The audit must process all 861 unordered pairs, preserve the static skeleton and frame hashes, show a progress indicator suitable for non-interactive logs, and stop after the completed stratum. It does not authorize extension to incomplete strata or any Tango2 follow-on.

## Amendment — Alternate-topology E stratum

**Date:** 2026-11-30. **Status:** authorized, pending prerequisite. **Scope:** run Tango2-E on the first newly completed non-geodesic E stratum produced by the registered B5 continuation, preserving its exact family and size (no substitution). The preferred target is `rgg_N42_r1` if it is the first non-geodesic stratum to reach all 12 feasible cells plus 4 infeasible outcomes; otherwise the first exact non-geodesic completed stratum is used and recorded. Use the same frozen E grid, BP0 `gen_e`, `metric_trace`, seeds 42 and 43–47, corrected static-skeleton realized-pi denominator, and separate per-stratum outputs. **Decision:** do not launch until the target ledger stratum is complete and stable; do not modify B5 or its inputs. **Superseded preregistration text SHA-256:** `c67795e5d85da2c0b93b34591dcfec03953b7290d66b6ec45e954bb838d4cd53`.

The run must show meaningful progress for work exceeding one minute, use at most two workers at `nice 19`, require `MemAvailable >= 8 GiB` and zero active swap, verify all frame hashes, and stop after this one alternate topology. No Y rows, ns-3 runs, protocol variants, pooling with geodesic E, or Tango2 follow-on are authorized by this amendment.
