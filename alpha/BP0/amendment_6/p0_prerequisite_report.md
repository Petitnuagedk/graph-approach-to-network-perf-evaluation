# BP0 Amendment 6 prerequisite audit

| Item | Result |
|---|---|
| A4.5 seed-42 geodesic N=42 AODV/OLSR record | NOT FOUND |
| A4.5 config.json | NOT FOUND |
| Nearest records | A0 YaDyGaGa records only; not A4.5 P0 records |
| Current ns-3 identity | Not comparable to A4.5; identity record absent |
| Current graph-run.cc | Found, SHA-256 9745439728fd4c5ca5f8667c90abb596e5c6746a81b21b9260d0904f0b63a433 |
| P0 counts and frame accounting | Not extractable from A4.5; not recorded in found A0 files |
| Go/no-go | Re-baseline proposed; no P0/pilot |

Search paths are enumerated in `audit_paths.csv`. Workspace searches covered `*A4.5*`, `*A4_5*`, `*seed*42*`, `*P0*`, `graph-run.cc`, and `config.json` under source/report trees. The only N=42 seed-42 records found were `simple-graph-experiments-v2/alpha/A0/results/N42_F120_life0.5_seed42.record.json` (SHA-256 `d417a5723cc06ec6c8b94673a29507e69a8cfb40c35c99bf3d1051e8ffdce608`) and the F60 counterpart (SHA-256 `1012ee5afd5bf232c19cfd682e478462bd07be231acb5e1661ea1378d8f911db`); both are generator records and contain no ns-3 AODV/OLSR counts.

The found ns-3 wrappers are Python build-system wrappers. `--version` is unsupported and returns the wrapper traceback/usage rather than a version. The `version` subcommand is also unsupported. Hashes: `/home/hledirach/Documents/ns-3-dev/ns3` = `8966e60c68a4ef92398db2fbb903ac5e8501dc2aa3a4992d59bff670580e015b`; `/home/hledirach/Documents/sp1-sp2/ns3` = `7a2ecf7ceaa98da97e23f6b9730dada01e3548458617d8ba454d57d15d0dfa7e`. No A4.5 recorded binary hash exists for comparison. No recorded graph-run.cc hash exists for comparison.

No A4.5 config means ns-3 version, binary path, build hash, graph-run source hash, tx/rx/control counts, warm-up frames, trace frames, total frames, and replay method are all NOT RECORDED/NOT EXTRACTABLE. The BP0 frame assumption is therefore NOT COMPARABLE.

Decision: option (c), A4.5 record missing; propose a re-baseline. Any future count-equivalence P0 using current binaries would require a separately preregistered explicit deviation and user approval.

Beta pilot variants: 0/40
Protocol variants (Alpha ledger): 0
No ns-3 execution occurred.
