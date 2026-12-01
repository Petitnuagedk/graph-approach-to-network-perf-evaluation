# B7 gates

## B7-0

Status: preregistered; computation pending. This stage is offline and spends 0 protocol variants. The B7-0.1 integrity audit must fail closed if a required B6 build or binary comparison hash is absent. B7-0.2 must report the seed path and stop before B7-1 if run-seed changes are provably ineffective. B7-0.3 is descriptive and has no numerical gate. B7-0.4 reports B7-1 and B7-2 accounting against the amended 1,200 Beta cap.

## B7-0 completion — stop

Status: EXECUTED OFFLINE, STOPPED BEFORE B7-1. Preregistration SHA-256 is `37f1709e5576d37829bf36cd5c87377dad1610b475c804a8447a388c1626917b`. The sensitivity contains 180 rows: 12 feasible geodesic N=42 E cells, seeds 43–47, and F=20, 120, 300. No protocol variant or ns-3 process was spent. The seed audit found no paired existing replay that can establish run-seed invariance. The integrity audit found no recorded ns-3 binary comparison hash, so protocol execution remains fail-closed. B7-1 is not authorized; await explicit authorization and a separately hashed preregistration.

## B7-1 preparation — awaiting final review

Prepared after user authorization, but not executed. The paired design fixes the ten B6 rank-0 E cells (one per family-size stratum), both AODV and OLSR, and varies only run seeds 42, 43, and 44: 60 maximum protocol variants. The prepared preregistration SHA-256 is `67bf3f7156490b469d7fa0c12e71ad393cf2bd566845f5ba8734604e0db54a5b`. The current ns-3 executable hash is recorded there; historical B6 binary comparison remains unavailable and is disclosed. Await final review before launch.

## B7-1 execution and noise gate — stopped

The amended interruption-only continuation completed 11/11 new variants successfully. Across the original launch and continuation, 58/60 planned replays have valid result files; `B7_1_er_N92_r1_r0_aodv_s44` and `B7_1_ba_N42_r1_r0_aodv_s42` remain incomplete. No retry is authorized. For complete cells, ICC(2,1) for probe PDR is 0.8518 for AODV and 0.9943 for OLSR; background-median PDR is 0.9931 and 0.9974, respectively. The preregistration specified no numerical ICC pass threshold, so this is a descriptive noise estimate, not a pass/fail claim. B7-1 is stopped at the registered budget and no further protocol variants are authorized; proceed only to the preauthorized offline/proposal B7-2 path.

## B7-1 plotting — completed

B6-style topology-coloured plots were generated for N=42 and N=92, both protocols, six performance metrics, and one dashboard per protocol. Seed-level points and mean ± sample-SD error bars are shown; the plots are descriptive and use the available valid replay outputs.

## B7-1 assessment and B7-2 preparation — 2026-12-01

B7-1 is judged adequate for the registered descriptive seed/noise audit, but not as evidence for adversity prediction. OLSR and AODV background PDR were highly reproducible; AODV probe PDR showed meaningful seed sensitivity. Because no ICC threshold was preregistered, this is not a formal pass/fail decision. B7-2 preparation therefore retains three seeds and requires seed-level dispersion reporting.

B7-2 is prepared but **not authorized and not executed**. The prepared design uses all 12 feasible E cells per family-size stratum, F=500, five families, two sizes, two protocols, and seeds 42–44: 720 proposed variants. Execution requires separate authorization after review of `b7_2_prereg.md` and the verified plan.
