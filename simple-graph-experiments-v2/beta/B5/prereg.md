# B5 adversity-stratified full sweep

**Registered:** 2026-11-27. **Status:** preregistered design; generator-only preflight authorized, protocol execution gated.

## Amendment title and decision

The stable amendment title is **B5 adversity-stratified full sweep**. The user selected an adversity-stratified design, a five-cell full matrix, and retention of the existing 1,200 Beta protocol-variant cap. This document does not modify BP0's literal metric or its historical S3 failure/waiver.

## Question and scope

Measure descriptive AODV and OLSR behavior across adversity levels for all five A1 realization-1 topology families (`geodesic`, `rgg`, `ws`, `er`, `ba`) and all three sizes (`N=42,92,162`). The matrix contains five adversity cells per family-size stratum and both protocols: `5 × 3 × 5 × 2 = 150` protocol variants per source class. The registered primary seed is `42`; therefore the full sweep is **300 protocol variants** across the two source classes below. No DSDV, retries, replacement traces, or post-hoc cell substitution is allowed.

The two source classes are:

1. `Y`, the pinned A0-R2 patched YaDyGaGa source, used for the primary five-cell sweep;
2. `E`, the already validated Edge-Markovian source family, used as a separately labelled replication source.

The `E` source is not claimed to be YaDyGaGa and is not pooled with `Y` in the primary analysis. If the E source cannot be reconstructed for every registered family-size cell before protocol launch, the E block is recorded as stopped and the Y block remains separately accounted; it is not replaced by another source.

## Literal adversity metric

For every 300-frame dynamic trace, compute the unchanged BP0 metric:

$$A=N\left[\lambda+(1-\bar H)\right].$$

Here $\lambda$ is the shortest-path edge-set event fraction, $\bar H$ is the mean graph health $E_{\mathrm{glob}}(1-C_D)$ over the 300 dynamic frames, and $N$ is the graph size. Record `lambda`, `health_deficit=1-H_bar`, `A`, `A_rel` when a registered static skeleton reference exists, and all source/generator hashes. `A_rel` is diagnostic only; it does not replace literal `A`.

## Five adversity cells

Before any protocol run, materialize a candidate pool from the registered generator parameter grid: path life and stability in `{0.1,...,1.0}`, persistency in `{0.1,...,1.0}`, `F=300`, `p_edge=0.5`, `trials=10000`, pool seed `11`, timeline seed `42`, and the pinned patched tree. Life `1.0` is permitted only as a static-reference candidate when the resulting trace is all-up; it is not silently treated as dynamic.

For each source class and each family-size stratum, sort feasible candidates by `(A, path_life, stability, persistency, source_class, graph_id)` and select the candidates nearest the five fixed within-stratum rank targets `0.00, 0.25, 0.50, 0.75, 1.00` using nearest-rank selection. Duplicate parameter tuples are removed before ranking; ties use the stated lexical order. The selected candidate table, including rejected/infeasible candidates, is immutable input to the protocol sweep. Selection is never based on PDR, delay, or any ns-3 result.

The selection rule is a stratified coverage rule, not evidence that $A$ is monotone with routing performance. BP0's S3 result remains a disclosed limitation: the prior geodesic correlation gate was waived for the pilot and is not silently converted to a pass here.

## Runtime configuration

Use the A4.5 static reference configuration except for the registered dynamic frame input: interpolation OFF; 7B channel; 802.11g; 20 dBm; 50 kbps; 1024-byte packets; 1 fps; AODV and OLSR only; fixed A1 probe pair; warm-up equal to the A4.5 size-specific warm-up (120/180/320 s); and a 300-second measurement window. Dynamic inputs contain the registered warm-up frames followed by the 300-frame trace, so ns-3 uses `--warmup=0`. All rows use seed 42 for ns-3 and a deterministic flow seed derived from `(B5, source_class, graph_id, candidate_rank)`.

## Gates and accounting

- **G0:** source trees, graph inputs, pair manifests, channel settings, and binary identity are hashed; output root is fresh and historical artifacts are read-only.
- **G1:** candidate generation completes for every registered family-size/source stratum; all five selected cells are feasible and have complete oracle metrics. Missing or ambiguous cells stop that source block.
- **G2:** the materialized protocol ledger contains exactly 300 rows, exactly 150 per source class, 30 per family-size stratum, and no duplicate output path.
- **G3:** resource guard requires `MemAvailable >= 8 GiB` and zero used swap; at most two workers; no automatic retries.
- **G4:** all started rows have exit-code and artifact ledgers; failures remain failures and are not rerun without a new amendment.

The 300 protocol variants are charged to `Beta-B5-adversity-stratified-full-sweep`. Generator-only candidate rows are not protocol variants. The total is within the current 1,200 cap; no cap amendment is made.

## Outputs and interpretation

Store the candidate ledger, selected-cell ledger, derived frame hashes, per-run protocol ledger, raw outputs, oracle metrics, plots, report, and manifest under `beta/B5/`. Report per-run PDR, background median and p10, delay, control bytes by type, AODV RERR, MAC/collision counters when exposed, and the full adversity components. Summaries are descriptive, source-labelled, and protocol-stratified. No ranking, ceiling, causal, or universal-trend claim is permitted.

## Stop conditions

Stop before protocol execution on any missing source, ambiguous provenance, infeasible selected cell, hash mismatch, pre-existing output directory, resource-guard failure, or row-count mismatch. Preserve all preflight artifacts and record the stopped gate append-only.

## Execution continuation — user authorization — 2026-11-27

The user authorized proceeding with the required source reconstruction and candidate materialization. This continuation authorizes generator-only work: reconstructing fresh `Y` and `E` 300-frame candidates for all 15 family-size strata, computing the literal adversity metrics, and writing hashes and selection inputs under B5. It does **not** authorize ns-3 protocol execution until G0–G3 are independently recorded as passed.

The historical E summaries and BP0 Y traces remain read-only and are not used as replay inputs. The new Y source uses the pinned A0-R2 patched tree; the new E source uses the explicit Edge-Markovian transition process already recorded in the BP0 implementation, with source identity labelled `edge_markovian`. Candidate generation must stop on any missing graph, pair, source, or hash mismatch.

For avoidance of ambiguity, the E candidate grid is inherited exactly from the registered BP0 E grid: stationary up-fractions `pi={0.3,0.5,0.7,0.9}`, mean up-durations `L={2,4,8,16}`, and seed `42`; infeasible transition cells are recorded and not clamped. No additional E parameter values are introduced.

## Amendment — B5 reduced-size continuation without N162 — 2026-11-30

**Pre-amendment preregistration SHA-256:** `d07565df194b6561a8bdb951f6a9d11feb8d8998441868c049b78a26795a71a1`.

The exhaustive generator-only attempt is stopped append-only after partial materialization because its serial full-grid runtime is operationally excessive. The historical all-size B5 registration remains unchanged as a historical record; this amendment defines the active continuation only.

The active B5 scope is reduced to `N=42` and `N=92` for all five families and both separately labelled source classes (`Y` and `E`). `N=162` is removed prospectively from candidate selection and protocol execution. Existing N162 files created before this amendment are retained read-only, inventoried, and excluded from the amended ledger; they are not deleted, rewritten, or silently reused.

The amended target is 10 family-size strata, 160 E-grid rows, and 10,000 Y-grid rows before selection. The final selected protocol target is `5 families × 2 sizes × 2 sources × 5 adversity cells × 2 protocols = 200` variants. The literal adversity metric, source separation, rank selection, seeds, graph inputs, protocol settings, and stop conditions are unchanged except for the removed size.

The stopped partial run is not a pass and does not produce a complete candidate ledger. Its output files remain historical partial artifacts under the original candidate-input directory. The continuation must use a fresh output directory, write an incremental ledger, verify all existing hashes before reuse, and stop before ns-3 until the amended G0–G3 row-count and resource gates pass.

## Amendment — E-only clean continuation

**Date:** 2026-11-30. **Status:** authorized. **Stable amendment title:** B5 E-only clean continuation. **Pre-amendment preregistration SHA-256:** `9ece45011e82929baf1bc023362b2a75535762831f63a3aa50cb5bb80ba8f4f4`.

The active B5 Y/E continuation is stopped cleanly and remains historical. The prospective continuation runs **E only** over the amended `N=42,92` scope and all five registered families. Existing Y ledger rows and frame files are retained read-only and are not recomputed. Existing E rows are reused only by exact `row_id`; missing E rows are appended to the same reduced ledger after hash/provenance checks. No Y rows, ns-3 runs, protocol variants, substitutions, clamping, or deletion of historical outputs are authorized.

The E-only continuation must run at `nice 19`, with at most two workers, `MemAvailable >= 8 GiB`, zero active swap, and visible progress suitable for non-interactive logs. It stops after the E block and records the final E/Y ledger counts append-only.

## Amendment — B6 E-only protocol replay

**Date:** 2026-11-30. **Status:** authorized by user; protocol execution remains conditional on the recorded B6 preflight. **Stable amendment title:** B6 E-only protocol replay. **Pre-amendment preregistration SHA-256:** `c12b2a20d558330f89d57796f2739e5c31782c708f370a5c4dfce804f429bb8b`.

The user authorizes the next stage using only the completed E block from the amended N=42/N=92 scope. B6 covers five registered adversity-rank cells in each of the ten family-size strata (`geodesic`, `rgg`, `ws`, `er`, and `ba`; N=42 and N=92), with AODV and OLSR for each selected cell: 50 selected E cells and 100 protocol variants total. Y, N=162, DSDV, retries, substitutions, clamping, and pooling with geodesic E are excluded.

The fixed A1 probe pair and the A4.5 replay configuration are retained: interpolation OFF, 7B channel, 802.11g, 20 dBm, 50 kbps, 1024-byte packets, 1 fps, ns-3 seed 42, deterministic B6 flow seeds, and the static all-up warm-up convention of 120 frames for N=42 and 180 frames for N=92 followed by the 300-frame E trace. The prepared inputs and command plan are under `beta/B6/runs_e_only/`; the runner is `beta/B6/run_b6.py`.

Execution requires a fresh B6 output root, exact B5 frame and graph hash verification, `MemAvailable >= 8 GiB`, zero used swap, at most two workers, and visible progress. Every attempted variant receives an append-only result record; failed runs remain failed and are not retried. The run must stop if any B6 preflight condition or artifact check fails.