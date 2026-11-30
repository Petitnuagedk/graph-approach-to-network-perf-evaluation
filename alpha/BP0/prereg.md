# BP0 — adversity first-look pipeline and amendment register

**Canonical preregistration:** this file is the only BP0 preregistration. Amendments are append-only sections below. Historical result files remain read-only.

## Base protocol — adversity first-look pipeline

**Status:** PRE-BETA pilot; offline generation/measurement followed by a small ns-3 pilot only if all gates pass. Protocol variants are not Alpha variants and are not pooled with Beta analysis.

### Scope and standing rules

Five A1 N=42 realization-1 families: geodesic, rgg, ws, er, ba. Probe pair is the A1 designated pair. F=300. Source Y is the A0-R2 patched YaDyGaGa copy with `behavior="patched"`; source E is the existing Edge-Markovian implementation, unchanged, and every E output is labelled `edge_markovian`. Only the probe pair is constrained. Missing or infeasible traces are results, not repair targets.

No existing generator, archive, graph-run.cc, or historical artifact is edited. New code and outputs are under `alpha/BP0/`. No retries with changed thresholds, silent substitutions, clamping, or protocol ranking. Child processes have a 60-second safety cap; timeout is a recorded failure. ns-3 runs have no timeout and are user-terminated. Sample SD uses `ddof=1`. G0 remains OPEN because the pinned timeline generator has the known sync-to-indep default change; no revert or re-pin.

### Metric and trace grids

Use `adversity.tex` exactly: lambda over all unordered node pairs and shortest-path edge-set changes for t=1..F-1; per-frame global efficiency; health `H_t=E_glob*(1-C_D(LCC))`; `A=N*(lambda+(1-H_bar))`. `d_max` is maximum degree among nodes in the frame's LCC. `C_D=0` when LCC size <3. Sensitivity uses deficit weights `w` in `{0.5,1,2}`: `A_w=N*(lambda+w*(1-H_bar))`.

Y grid: life `{0.2,0.4,0.6,0.8}`, stability `{0.8,0.9}`, pathPersistency `{0.25,1.0}`, p_edge `{0.3,0.5,0.7,0.9}`, seeds `{42,43,44}`: 192 cells per family, 960 total. E grid: pi `{0.3,0.5,0.7,0.9}`, L `{2,4,8,16}`, seeds `{42,43,44}`: 240 cells per family, 1,200 total. Infeasible cells are recorded, not repaired.

Per trace record serialized frames, SHA-256, source, requested and realized parameters, seed, status/reason, probe uptime, up-run count, transitions, lambda, H-bar, mean efficiency, mean clustering, A-term shares, edge-up fraction, edge-flip rate, Dbar, and persistency covariates.

### Gates and pilot

S1 requires the corrected unit tests and vectorized/reference agreement to 1e-9. S2 requires four of five equal-width A bins to contain at least three geodesic traces. S3 requires geodesic `rho(A,Dbar)>=0.6`; the gate is not relaxed by descriptive diagnostics. S4 requires hashed outputs and manifest verification. Any failed gate stops the registered path.

The original conditional pilot used interpolation OFF, 7B, 802.11g, 20 dBm, 50 kbps, 1024 B, phi=5%, seed 42, and a 120 s warm-up plus 300 s measurement window. The Beta-pilot cap is 40 variants; the Alpha ledger is unchanged. No Beta launch, B1, sampler change, or pooling is allowed.

## Amendment register

Each amendment below is the authoritative record of the named amendment. The old separate preregistration files were consolidated here on 2026-11-27; their pre-consolidation SHA-256 values are retained for audit.

### Amendment 1 — S1 test correction

Corrected the contradictory static-path expectation without changing the literal metric, thresholds, or gate. Original S1 failure remains historical and unedited. SHA-256 before computation: `23b3913470f281f5c0e2ecd7c6641c25200b97e9a7d8ddf0d6e1855b66a80ec0`.

### Amendment 2 — C4 expectation correction

Corrected the unordered/ordered-pair arithmetic expectation without changing implementation, metric, thresholds, or gates. Amendment 1 failure remains historical and unedited. SHA-256 before computation: `f5a9165a2b9267dd485a6d1be692712b289a8534ef9dd39e1c319bc0c0a18611`.

### Amendment 3 — post-processing of existing traces

Applied S2, S3, S4, and the corrected S1 Step B to existing Amendment 2 outputs. No generation, ns-3 execution, threshold change, pooling, or prior-output edit. SHA-256: `c6cc7676e105df8d8cd0a7c61df4350524a122771cb6b00849b1ab8e4a7b6939`.

### Amendment 4 — S3 post-mortem and dynamics-vs-density diagnostic

Added descriptive diagnostics only. S2 PASS and S3 FAIL remain unchanged; Y and E are never pooled. SHA-256: `5780a15f79b899948bdfa944357f37d40f31aaeaaa3ea0db5f31e6eecf80ed91`.

### Amendment 5 — S3 waiver record and matched-density pilot

Recorded the explicit user waiver of S3 for pilot consideration. S3 remains FAIL and is not relaxed; the waiver does not establish that A measures dynamics. Immutable selection contains 15 traces. SHA-256: `7a9e9f4de865d1f85560b9e8fbb2bd27be94bc63c2041318e5308c45609104c6`.

### Amendment 6 — locate P0 prerequisites

Performed a read-only A4.5 prerequisite audit. No ns-3 execution, P0, or pilot; zero variants. SHA-256: `7d2881c4a63f0f6142fc28e9293ca3642aa62e19a58b897d46b6375afb5961fc`.

### Amendment 7 — re-baseline in place of P0

Proposed a within-build R0 because A4.5 identity was not recorded. R0 was later superseded by Amendment 8. It was never treated as A4.5 equivalence. SHA-256: `2ed636ca84bd27555957a85829e472ddbb48554e159208018a1b66793cbaa711`.

### Amendment 8 — P0 at A4.5 accounting

Registered P0 using A4.5's 420 repeated static frames, zero warm-up, and `warmup_mode=first`. One AODV attempt failed before simulation because launcher arguments were constructed incorrectly; it is INVALID, not a count mismatch, and is charged as one Beta variant. OLSR was not attempted. SHA-256: `e79f2d9db665cfaae19ab7b7599107ac42b3de37ab162afe392ce81ea2521437`.

### Amendment 9 — P0 skipped, launcher fix, pilot

P0 was skipped by user decision. Read-only prerequisite review stopped before launcher work because the existing A4.5 preregistration did not define dynamic replay accounting. Charge: zero. SHA-256: `0cd385960ece1ef3f1f01754077ec2a6316598f2068f19b82ce5b9848e5653ec`.

### Amendment 10 — dynamic accounting clarification, launcher fix, within-build pilot

P0 remains skipped. User clarification specifies 120 dynamic warm-up frames plus 300 dynamic trace frames at 1 fps, 420 total, measurement window `[120,420]` s. The planned pilot is 15 selected traces × AODV/OLSR = 30 variants, with no determinism check unless separately authorized. It is within-build only and cannot be compared with A4.5 as equivalent. Pre-run SHA-256: `e5230cecebe4af354412135c7edfae6a9eab61e92a360b36c2323d0be909fc26`.

## Current blocker — plain-language explanation

The pilot needs a concrete `frames.csv` for each of the 15 selected traces. The selection record has trace IDs, summary metrics, and frame hashes, but no replayable frame path. The workspace contains other dynamic-frame files, but they have different names and provenance. Using one of them would silently change the registered trace and could make the pilot appear to test the selected traces when it would not. Therefore the correct action is to stop, not guess.

No Amendment 10 launcher or simulation was run. Amendment 10 charge is zero. Amendment 8's invalid attempt remains one charge, so the ledger is `1/40`, not `31/40`. Protocol variants (Alpha ledger): `0`.

## Post-stop discovery — selected frames recovered

The earlier stop report's statement that no frame mapping existed is superseded by a read-only search correction on 2026-11-27. All 15 selected trace IDs map directly to historical files under `alpha/BP0/amendment_2/traces/<trace_id>/frames.jsonl.gz`. Each file contains 300 JSONL frames and each compressed-file SHA-256 matches the `frame_sha256` recorded in `alpha/BP0/amendment_2/traces.csv` (15/15 paths, frame counts, and hashes verified). The files are therefore recoverable inputs; they remain read-only.

This resolves the trace-location blocker, but does not yet authorize a pilot run. The remaining technical check is to construct the preregistered 420-frame ns-3 CSV input from each recovered 300-frame trace while preserving the 120 dynamic warm-up plus 300 dynamic trace accounting. No simulation has been launched.

### Amendment 10 operationalization — 420-frame input construction

To make the user's 420-frame instruction executable without inventing a new graph trace, each new pilot input will contain the first 120 frames of its recovered 300-frame source as the dynamic warm-up block, followed immediately by all 300 recovered source frames as the measurement block. This is a deterministic replay of the archived source frames, not a change to the source trace. The generated dense CSVs are new derived inputs; the compressed JSONL sources remain read-only. `--warmup=0` is required because the 120-frame warm-up is explicitly present in the input and must not be inserted again by `graph-run`. The measurement window is frames 120 through 419, corresponding to [120,420] s at 1 fps.

## Consolidation and naming rule

This file is the sole BP0 preregistration. Future amendments must be appended here and named exactly as their heading appears here. Reports, gate entries, manifests, and new artifact slugs must use that same amendment title. Separate `prereg_amendment_*.md` files are prohibited; historical outputs are not deleted or rewritten to achieve consolidation.

## Amendment 10 execution outcome — pre-launch resource stop

The dry-run passed for 30 variants and created 30 empty output directories. The subsequent registered launch attempted all 30 variants, but every attempt was stopped by the mandatory resource guard before invoking ns-3: `MemAvailable` was approximately 22.4 GiB, while used swap was 1,147,192 kB, violating the preregistered zero-swap requirement. No ns-3 process started, no simulation result exists, and no retry is authorized in this run. The attempts are recorded in `alpha/BP0/amendment_10/attempts.csv`. Amendment 10 contributes 30 pre-launch failed attempts to the Beta-pilot denominator; with the prior invalid Amendment 8 charge, the ledger is `31/40`. Protocol variants (Alpha ledger): `0`.

## Amendment 11 — explicit resource-guard retry after swap deactivation

**Status:** user-authorized continuation, preregistered before retry. The user states that swap has been deactivated and explicitly authorizes retrying the 30 Amendment 10 variants that never invoked ns-3. This supersedes the no-retry rule only for those 30 pre-launch resource-guard failures. It does not authorize rerunning any started or completed simulation, changing frames, commands, protocols, seeds, thresholds, or analysis rules. The retry remains within-build and the Beta cap remains 40; the 30 prior pre-launch attempts remain recorded and are not erased.

Before each launch, require `MemAvailable >= 8 GiB` and used swap equal to zero. If the guard fails again, stop without retry. If any process starts, retain its result regardless of exit status; do not retry started failures. Amendment 11 adds no new protocol variant beyond the 30 already registered in Amendment 10.

## Amendment 11 completion record

The authorized retry completed 30/30 exit-code-zero ns-3 runs: 15 selected traces under AODV and OLSR. Every run applied 420 frames and produced a replay result. Descriptive aggregation and the preregistered no-fit plots are in `alpha/BP0/amendment_10/analysis/`. The pilot is stopped after this registered batch; no extension to other families, E-source traces, or changed reading rules is authorized.
