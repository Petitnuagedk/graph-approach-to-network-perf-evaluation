# B7-2 preparation record

Date: 2026-12-01
Status: prepared; zero protocol variants spent; execution not authorized.

## Design frozen for review

- Question: whether literal adversity predicts protocol performance.
- Source: E only.
- Requested temporal setting: F=500.
- Candidate strata: five families × two sizes.
- Candidate rows: 12 feasible B5 E parameter cells per family-size stratum, subject to F=500 regeneration and feasibility recheck.
- Protocols: AODV and OLSR.
- Run seeds: 42, 43, 44.
- Proposed maximum: 12 × 5 × 2 × 2 × 3 = 720 variants.
- Beta cap: amended 1,200; B7-0 spent 0 and B7-1 budget was 60.

## Required pre-execution work

1. Regenerate all candidate frames at F=500 with the registered generator and frozen B5 source parameters. Existing B6 F=300 frame files cannot be reused as B7-2 inputs.
2. Recompute literal adversity and all associated covariates from the regenerated frames.
3. Verify that every intended row remains feasible; do not silently replace rows if feasibility changes.
4. Freeze frame hashes, graph hashes, probe pairs, source parameters, and the 720-row protocol plan.
5. Recheck the current ns-3 hash and B7-2 preregistration hash.
6. Obtain explicit execution authorization before launching any ns-3 process.

## Analysis commitment

Use all three seeds at each adversity point. Retain seed-level data and report seed means and sample SDs. Plot topology-specific curves against realized F=500 adversity, with separate cross-family summaries. Treat AODV probe PDR as noise-sensitive in light of B7-1 ICC(2,1)=0.8518. Do not claim causality or generalization beyond the sampled E source, graph realizations, protocols, and F=500 setting.

## Known limitations carried forward

B7-1 completed 58/60 replays and had no preregistered ICC pass threshold. Its result supports seed-aware reporting but does not validate the B7-2 adversity relationship. The historical B6 binary comparison hash remains unavailable; the current ns-3 identity must be disclosed if execution is later authorized.
