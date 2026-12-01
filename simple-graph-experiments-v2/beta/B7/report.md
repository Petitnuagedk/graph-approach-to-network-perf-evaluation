# B7-0 preflight report

- Preregistration SHA-256: `37f1709e5576d37829bf36cd5c87377dad1610b475c804a8447a388c1626917b`.
- Variants spent: 0; no ns-3 process launched.
- B6 uses F=300 and run seed 42; its flow seed is deterministic from B6, E, graph ID, and candidate rank. Routing seed is not separately parameterized in the B6 command.
- The existing repository contains no paired B6 runs differing only in run seed, so seed invariance cannot be established offline; B7-1 remains unauthorized.
- F sensitivity was computed for 12 feasible geodesic N=42 E cells, seeds 43-47, and F=20,120,300. See `b7_0_f_sensitivity.csv`.
- Integrity audit found no recorded ns-3 binary comparison hash; this is a fail-closed blocker for protocol execution, not for this offline stage.
- The amended repository Beta cap is 1,200. The requested 135/300 versus 335/340 discrepancy was not found; 335/340 is Alpha accounting and not charged to Beta.
- B7-1 maximum is 60 variants. The all-12-cell, five-family, two-size, two-protocol, three-seed proposal is 720 variants before any additional replication.
- B7-2 is proposal-only and uses user-selected F=500.

## B7-1 assessment before B7-2 preparation

B7-1 is adequate for its intended descriptive seed/noise audit, but not for the primary B7 adversity-prediction question. It completed 58/60 planned replays, with two incomplete AODV outputs left unretried under the registered stop rule. OLSR probe and background PDR were highly reproducible (ICC(2,1) 0.9943 and 0.9974); AODV background PDR was also highly reproducible (0.9931), while AODV probe PDR showed meaningful seed sensitivity (0.8518). No ICC pass threshold was registered, so the audit is neither a formal pass nor fail. The practical decision is to retain three seeds and report seed dispersion in B7-2, rather than treating seed noise as negligible.

B7-2 has now been prepared as a separate, unexecuted preregistration at `b7_2_prereg.md`. It uses all 12 feasible E cells in each family-size stratum, F=500, both protocols, and seeds 42–44, for a proposed maximum of 720 variants. This restores a genuine adversity sweep; it does not authorize execution.

## F=20 short-run note

The complete-up-run summary and pooled ddof=1 SD by cell and F are in the CSV; no numerical gate was applied.

Status: stop after B7-0 and await authorization.
