# B7-2 preregistration: adversity–performance sweep

Status: **prepared, not authorized, not executed**. This document operationalizes the previously recorded B7-2 proposal and does not authorize an ns-3 run. B7-1 artifacts remain read-only. Source class is E only; source Y is excluded and must not be pooled.

## Question

Does the registered literal adversity score `A` predict protocol performance under the selected B7-2 temporal setting `F=500`? The primary performance outcomes are background median PDR and probe PDR. Secondary outcomes are goodput, mean end-to-end delay, control bytes, and oracle uptime ratio.

This is an adversity sweep, unlike B7-1. B7-1 fixed one B6 rank-0 cell per family and size to estimate seed/noise variation. B7-2 must contain multiple adversity values per family-size stratum so that topology-specific descriptive curves can be estimated.

## Proposed design

Use the 12 feasible E parameter cells in each of the ten family-size strata from the completed B5 candidate ledger. Do not select only the five B6 ranks. Use families geodesic, rgg, ws, er, and ba; sizes N=42 and N=92; protocols AODV and OLSR; and run seeds 42, 43, and 44. The proposed maximum is:

`12 feasible cells × 5 families × 2 sizes × 2 protocols × 3 seeds = 720 protocol variants`.

The 12 cells in each stratum are the B6 runner's verified feasible E parameter rows. Their frame matrices must be regenerated at `F=500` using the registered Edge-Markovian generator and original source parameters; B6's `F=300` frames and adversity values must not be reused. After regeneration, recompute literal `A`, `A/N`, lambda, and H-bar, verify feasibility, and order the resulting rows by realized `A` for plotting and analysis. Candidate identities, generator parameters, frame hashes, graph hashes, and probe pairs must be frozen before execution. No new candidate selection, replacement, interpolation, clamping, or retry is allowed.

## Fixed execution settings

- Source: E only.
- Requested frame count: `F=500`.
- Run seeds: 42, 43, 44.
- Flow seed: deterministic from the registered B6 derivation; it is not varied independently.
- Routing protocols: AODV and OLSR.
- Warm-up: 120 frames for N=42 and 180 frames for N=92.
- `phi`: 0.05 for N=42 and 0.015 for N=92.
- Interpolation: false.
- Channel and launcher settings: unchanged from the verified B7-1/B6 command unless explicitly amended.
- Current ns-3 executable identity: `7a2ecf7ceaa98da97e23f6b9730dada01e3548458617d8ba454d57d15d0dfa7e`.

## Analysis plan

For every cell and protocol, retain all three seed-level observations. Report the seed mean, sample SD with `ddof=1`, and the three individual values. Plot the six primary/secondary metrics against realized `A`, with topology-family colors, seed points, mean ± sample-SD error bars, and a descriptive cross-family summary. Do not treat the three seeds as independent adversity levels.

The primary summaries are:

1. Within-family performance versus `A`, separately for N and protocol.
2. Cross-family descriptive curves with uncertainty shown from seed variation and, separately, between-family spread.
3. Spearman association between `A` and each outcome within family-size-protocol strata, reported with sample size and no causal or significance claim.
4. Sensitivity of conclusions to seed aggregation and to the two incomplete B7-1 observations, which remain excluded rather than imputed.

No numerical pass/fail threshold is registered. Results are descriptive and predictive-association claims must be limited to the sampled E source, graph realizations, protocols, and F=500 setting.

## Gates and stop rules

Before execution, verify the preregistration hash, current ns-3 hash, all regenerated F=500 frame hashes, all ten graph hashes, probe pairs, source-parameter mapping, recomputed feasibility, and the 720-row plan. If any required input or identity is missing or ambiguous, stop before spending a variant. Every attempted variant, including failure, counts against the 1,200 amended Beta cap. Existing B6 and B7-1 outputs are not overwritten or rerun.

Execution requires separate explicit authorization after review of this prepared preregistration and plan. Preparation spends zero protocol variants. B7-2 must not be launched by this document alone.
