# B7-1 preregistration: paired protocol seed/noise audit

Status: prepared after user authorization; execution is not yet started. This stage is separate from B7-0 and must be reviewed before launch. Historical B5/B6/BP0/Beta artifacts remain read-only. Source class is E only. No retries, substitutions, clamping, or silent adaptation are permitted.

## Question and design

Primary question: does changing the protocol run seed produce measurable paired performance variation for fixed E traces, and is that variation large enough to affect the adversity-performance analysis? This is a paired same-cell replay: graph, candidate trace, protocol, flow configuration, warm-up, phi, F=300, build, and binary remain fixed; only the registered run seed varies.

The design uses the B6 candidate-rank-0 cell from each of the ten family-size strata, both AODV and OLSR, and seeds 42, 43, and 44. The maximum is therefore $10\times2\times3=60$ protocol variants. The B6 flow-seed derivation remains fixed and deterministic from `B6|E|graph_id|candidate_rank`; no unregistered routing-seed argument may be added. Replay epochs are not independent realizations.

The B6 historical run seed is 42. Seeds 43 and 44 are the two new registered values. The selected cells are the rank-0 rows in B6 `selected_cells.csv`, one for each family and N combination. The B6 warm-up convention remains 120 frames for N=42 and 180 frames for N=92; B6 F remains 300. The B7-2 proposal value F=500 is not used in B7-1.

## Integrity and build identity

The current ns-3 executable is `/home/hledirach/Documents/sp1-sp2/ns3`, SHA-256 `7a2ecf7ceaa98da97e23f6b9730dada01e3548458617d8ba454d57d15d0dfa7e`. No historical B6 binary comparison hash was found. This limitation must be disclosed in the report; the current hash is the required B7-1 execution identity, not proof of historical binary identity. Before launch, verify all selected frame hashes and B6 configuration hashes. If any selected input or build check fails, stop without spending a variant.

## Outcomes and gate

Record every attempted variant append-only, including failures. For each cell, protocol, and metric, report the three seed values, paired differences from seed 42, mean, sample SD with ddof=1, and coefficient of variation where defined. Report ICC(2,1) or the preregistered ICC convention consistently across all cells and metrics, with its exact estimator documented. The primary performance outcomes are background PDR median and probe PDR; adversity `A`, `A/N`, lambda, and H-bar are fixed covariates, not outcomes regenerated here.

The stage stops after at most 60 variants. If the ICC/noise gate fails, no additional ns-3 variants are authorized; continue only with the offline/proposal B7-2 analysis as previously selected by the user. If it passes, stop and await a separate decision before any wider replay. This preregistration does not authorize B7-2 execution.

## Accounting and provenance

Beta cap: amended 1,200. B7-0 spent 0 protocol variants. B7-1 maximum spend is 60, leaving at least 1,140 under the amended cap before unresolved historical accounting. Outputs belong under this B7 directory. The preregistration must be hashed before launch. Execution requires the user's final review of this prepared stage and the separately recorded hash.

## Amendment 2026-12-01 — interruption-only continuation

The initial launch stopped after 47 ledger-recorded successes while two workers had created output directories; no B7-1 ledger was written. Inspection found 49 existing result directories and 11 plan rows with no directory. This amendment authorizes only those 11 never-started plan rows to complete the original 60-variant budget. Existing directories are immutable and will not be rerun; the one incomplete-looking directory is recorded as interrupted/attempted. The continuation must write a separate append-only continuation ledger and stop after the remaining rows. The current ns-3 hash and all fixed design settings remain unchanged.
