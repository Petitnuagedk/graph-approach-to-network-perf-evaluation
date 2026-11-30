# BP0 Amendment 7 prerequisite stop report

| Item | Result |
|---|---|
| Amendment 7 preregistration | SHA-256 2ed636ca84bd27555957a85829e472ddbb48554e159208018a1b66793cbaa711 |
| Last directory-pattern search | A4.5 directory FOUND; stop rule triggered |
| A4.5 geodesic N=42 seed-42 AODV/OLSR | Found under `simple-graph-experiments-v2/alpha/A4/A4.5/runs/` |
| P0 | NOT RUN; registered P0 may proceed after authorization |
| R0 | NOT RUN; not substituted after A4.5 was found |
| Pilot | NOT RUN |

P0 (equivalence to A4.5) is NOT RUN because the A4.5 record and build identity were not found. It is replaced by gate R0 below, a within-build reference. R0 is not equivalence to A4.5 and must never be cited as A4.5. This Amendment 7 statement was superseded by the final search finding: A4.5 outputs were found, so no R0 replacement was executed.

Search covered `alpha/`, `beta/`, `simple-graph-experiments-v2/alpha/A4/A4.5`, `simple-graph-experiments-v2/beta/`, `/home/hledirach/Documents/ns-3-dev`, and `/home/hledirach/Documents/sp1-sp2`, using directory names `a45`, `A4.5`, `static_all_up`, and `baseline`. The relevant directory is `simple-graph-experiments-v2/alpha/A4/A4.5`; its manifest SHA-256 is `a183514eda482e489490cec018e64dc4c4ea67fe8603c414ab223ae40f600585`.

A4.5 reference files: AODV config SHA-256 `fe84414f819f1c940368390c9e8f0a71aeab665d6a456f5711ee399423bbe9fc`; AODV result SHA-256 `c1d11eaaedbdb877351c2d1a9785c1e0b17b8b0d96b73ce501a22e1ff9266be4`; OLSR config SHA-256 `a2dbef06f728c835472719d62110a0ff82d9e19270a7dd1b5dd12e5959725b93`; OLSR result SHA-256 `f880fa43c2c726d1b994697dd363609080258a3a00e445a3cabc3a7616ab46dd`.

Config records seed 42, interpolation false, 1-second frames, zero requested/effective warm-up, warmup_mode first, and `ns3_version: unknown`; source_git_hash is null. AODV counts include IP tx/rx 394749/475279 and control packets 24649; OLSR IP tx/rx 353492/427210 and control packets 15875. The A4.5 report states 420 repeated static frames, not the Amendment 5 assumption of warm-up plus 300 trace frames. Exact background/probe decomposition is present in the detailed result files and must be reviewed before P0.

A3b/Phase 7 candidates were located but no legacy golden run was performed: `simple-graph-experiments-v2/alpha/A3b/a3b_report.md` SHA-256 `b2fd39a30e19b356d232b2a88598a74472d52e070e99abd4eccb6f49b132f51c`; `a3b_summary.json` SHA-256 `8dd30ef5403815674507e9da429dfa3eacb72cce120007da44edf09e0440f8ae`; Phase 7 B0 report SHA-256 `d8d720dcffbb6ad193f78c4a0ede6c5e85919fc8c9a02828a3d60c866f050dda`.

Beta pilot variants: 0/40
Protocol variants (Alpha ledger): 0

Decision: stop as required when A4.5 was found. No ns-3 run, R0, P0, pilot, Beta launch, B1, sampler change, or retry occurred. Build identity was not independently recovered; A4.5 config records `unknown` and null source hash. Next action requires reviewing A4.5 identity/frame-accounting inconsistency and authorization before registered P0.
