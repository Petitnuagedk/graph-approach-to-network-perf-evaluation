# Stage B-R1 — minimal viable constrained-trace construction

**Status:** offline diagnostic complete; no protocol variants. **Protocol variants: 0.** No ns-3, Beta launch, B1, sampler edit, or historical-artifact edit was performed.

## Gate summary

See [gates.md](gates.md). G0 is OPEN. G1 is mixed: L*=0.3 fails and L* in {0.5,0.7,0.8,0.9} passes for both tested stabilities. G2 tolerance and exact tiers fail for all attempted constructive cells. G3 and G4 were not run.

The preregistration was hashed before computation: `b16ecdf2844245a01b18dd6e37a3285efa8b9cf9f60ea9df168bcc47c84b55e8`.

## Step 1 — LP composition

The stored BR0 pool was reused: 100,000 rows, 9,495 distinct masks, scipy 1.18.1 / HiGHS. At L*=0.5, the LP has support 45, mean up-count 22.0, SD 7.377, zero mass at <=8 and >=36, mass 0.5771 in [15,29], and expected pair-Hamming distance 0.5. The preregistered `extreme-mixture` flag was not raised. The full composition table is [composition.csv](composition.csv).

Across L*=0.3,0.4,0.5,0.6,0.7,0.8,0.9, support sizes were 29,41,45,45,45,45,44. The high-life mixtures become concentrated at high up-count: mass at >=36 is 0,0,0,0.0159,0.3133,0.5078,0.9792 respectively. This shows that BR0’s fractional eps=0 is not explained by a low/high extreme mixture at L*=0.5, although it is a broad correlated mixture with pair Hamming distance 0.5.

## Step 2 — temporal relaxation

Because self-loops are explicitly allowed, any Step-1 marginal solution `pi` yields a stationary flow `f(s,s)=pi_s`. It has exact flow conservation, zero pair flip rate, and uses only allowed edges for every h in {2,4,6,8,10,14}. Therefore the temporal LP has the same exact lower bound as the life LP for this pool; the repeated h rows are not independent evidence. The temporal table is [temporal_lp.csv](temporal_lp.csv).

For both stabilities, L*=0.3 has eps=0.087376 at every h and fails G1. L*=0.5,0.7,0.8,0.9 have eps=0 at every h and pass G1; the minimal tested h is 2. This is a stationary-walk relaxation only. It does not establish a useful ordered walk with the requested run structure.

## Step 3 — constructive sequences

The deterministic local-search construction was run for the G1 cells under the preregistered budget. It did not meet the tolerance tier or exact tier in any cell. The strongest result was L*=0.8, stability 0.9: mean life 0.6892, mean absolute error 0.1157, worst error 0.1767, and 20–32 up-runs against K=25. L*=0.5, stability 0.8 produced mean life 0.2628 and error 0.4057. Results are in [constructive.csv](constructive.csv).

No persistency control claim is made. The executed output did not include shortest-path-group persistence covariates, so persistency is `covariate only, axis not controlled` for this BR1 construction.

## Step 4 — stability 1.0

G3 is NOT RUN. No CP-SAT nested-interval model was built or executed, so there is no FEASIBLE, NOT FOUND, or PROVEN INFEASIBLE result. This remains unresolved.

## Step 5 — subset fallback

G4 is NOT RUN. No subset result is used to recommend a value of k.

## Phase 1 map and recommendation

The full Phase 1 map is not authorized for protocol execution. On the tested full-pair construction, all cells are unresolved at the sequence level. Cells with L*=0.3 and stability {0.8,0.9} are additionally marginally unresolved under G1; no tested cell is structurally infeasible by K>D+1. Stability 1.0 rows require the unrun G3 test. Persistency rows are `covariate only, axis not controlled`.

**Recommendation C:** neither tolerance acceptance nor probe-plus-k is supported by this BR1 run. A partition-walk sampler proposal is required, isolated from the pinned generator and requiring explicit user approval. This recommendation is written after BR1 results. It does not silently drop any Phase 1 cell. No Phase 1 cell is cleared for Beta execution.

A known limitation remains: pool frames are i.i.d. edge draws. Underlying graphs can differ strongly between consecutive frames even when pair statuses are stable; random-link fraction and lifetime remain uncontrolled.

## G0 proposals

Option 1: restore the registered pinned file and pass `mode=` explicitly at every call site. Option 2: retain the independent default and issue a provenance amendment with new hashes, listing the three edited archived copies. Both require user approval; neither was performed.

## Commands and decisions

Commands: `sha256sum alpha/BR1/prereg.md`; `alpha/BR1/run.sh`; `sha256sum -c alpha/BR1/MANIFEST.sha256`; and the fixed-pool hash verification from BR0. No wall-time limit was used as a stopping rule; no child-process safety timeout was triggered.

Decisions needed: G0 resolution; approval of tolerance thresholds; whether persistency is a covariate rather than a controlled axis; whether to authorize G3/G4; and whether to extend any method to N=92/N=162. Stop here: no Beta launch and no B1.
