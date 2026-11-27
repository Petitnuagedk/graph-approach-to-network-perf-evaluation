# Stage B-R1 — minimal viable constrained-trace construction

**Status:** preregistration; offline only. **Protocol variants: 0.** No ns-3, Beta, B1, sampler edit, generator edit, or historical-artifact edit.

## Frozen inputs

Use the existing stored `geodesic_N42_r1` pool: `p_edge=0.5`, pool seed 11, 100,000 trials, 44 ordered pairs, 9,495 distinct status masks. Reuse without regeneration unless stored-pool hash verification fails. Select one representative stored graph per status by lowest trial index. The current G0 provenance mismatch remains OPEN; no revert or re-pin. Construction results use pool statuses and are not calls to `MPCTimelineBlockGenerator`; `run_mpc_b0.py` bypasses that class. The construction is therefore pool-based and has no `indep`/`sync` timeline-builder mode; if compared with the class, it corresponds to neither. The unmodified sampler remains the source of graph-realized statuses.

## Numeric gates and deterministic budgets

- Step 1 composition: solve the exact scipy HiGHS LP for `L*` in {0.3,0.4,0.5,0.6,0.7,0.8,0.9}; record scipy version, support, up-count distribution, and expected pair-Hamming distance. Flag `extreme-mixture` at `L*=0.5` if more than 50% of LP mass is at up-count <=8 or >=36.
- Step 2 temporal LP: grid `L*` in {0.3,0.5,0.7,0.8,0.9}, stability in {0.8,0.9}, and Hamming threshold `h` in {2,4,6,8,10,14}. Directed edges include self-loops and all status pairs with bit distance <=h. No subsampling. If memory is exceeded, record the cap and stop the affected h/cells; no silent substitution. Minimize life `eps` under stationary flow, conservation, and per-pair flip-rate upper bounds. Gate G1 is PASS per cell iff some tested h<=14 has `eps<=0.05` and every pair flip rate <= preregistered `r`.
- Step 3 local search: only G1-pass cells. Start from a deterministic random walk sampled from the LP flow using seed 3100 + cell index; use single-position replacements and segment swaps, preserving consecutive distance <= selected h. Lexicographic objective: max life error, max run-count error, total transitions. Fixed budget: 50,000 iterations per cell, seed fixed by cell index, no retries. G2 tolerance PASS iff mean absolute life error <=0.05, worst pair <=0.10, and every pair run count is in [0.5K,2K]. Exact tier additionally requires every pair life error <=0.05 and run count within +/-25% of K.
- Step 4 stability 1.0: nested-interval CP-SAT exact search for L* {0.5,0.8,0.9}, fixed seed 4100 + cell index, deterministic 100,000-node budget, no wall-time stopping rule except 60s child-process safety cap. Outcomes are FEASIBLE, NOT FOUND within budget, or PROVEN INFEASIBLE only with solver proof. G3 PASS iff exact life tolerance and exactly one up-run for every pair.
- Step 5 subsets: background-pair subset seeds {5101,5102,5103,5104,5105}; k {1,5,10,20,30,43}; probe always included. Repeat life LP and temporal LP at L* {0.5,0.8}, stability 0.9, with best h from the full-pair temporal grid. G4 is descriptive: report frontier and largest k where all five declared subsets pass eps<=0.05.
- Step 6: map Phase 1 life {0.1,...,0.9} excluding (0.8,0.9), stability {0.8,1.0}, persistency {0.1,...,0.9}. Classify exact tier, tolerance tier, unresolved, or structurally infeasible (`K>D+1`). Persistency is only measured unless construction provides control; report covariate-only explicitly.

## Definitions

For status `s`, `x[s,p]` is the pair reachability bit. For temporal flow `f(s,t)`, `pi_s` is inflow. `U=round(300L*)`, `D=300-U`, `K=round(1+(1-stability)(U-1))`, clamped to 1..U, and `r=(2K-1)/299`. Step 3 persistency is the fraction, per pair, of adjacent up-frame pairs whose shortest-path group in the stored representative frame graphs is unchanged; it is logged as a covariate and is not presumed controlled.

## Outputs and accounting

`run.sh` is the execution entry point. Per-run data are CSV; one `MANIFEST.sha256`, one `gates.md`, and a report <=150 lines are required. Sample SD uses `ddof=1`. All post-result decisions are labelled “written after BR1 results”. Stop after the report. No Beta launch and no B1.
