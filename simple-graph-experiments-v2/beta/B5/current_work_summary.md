# B5 Current Work and Pipeline Summary

**Status date:** 2026-11-30 10:39 CET  
**Workspace:** `/home/hledirach/Documents/J2`

## Objective

B5 is a new adversity-stratified dynamic-network campaign using two separately labelled source classes:

- **Y:** pinned patched YaDyGaGa source.
- **E:** explicit Edge-Markovian source.

The final campaign is intended to select five deterministic adversity-rank cells within each family-size-source stratum and then run the selected dynamic traces through ns-3 using AODV and OLSR.

## Registered design

- Topology families: `geodesic`, `rgg`, `ws`, `er`, `ba`.
- Sizes: `N=42`, `N=92`, `N=162`.
- Source classes: Y and E, kept separate and never pooled.
- Family-size-source strata: `5 x 3 x 2 = 30`.
- Adversity cells per stratum: five ranks at `0.00`, `0.25`, `0.50`, `0.75`, and `1.00`.
- Protocols: AODV and OLSR.
- Planned selected protocol variants: `30 x 5 x 2 = 300`.
- Existing amended protocol-variant cap: 1,200.
- Dynamic trace length: 300 frames.
- Y generation setting: `p_edge=0.5`, seed 42, with the registered Y parameter grid.
- E generation setting: `pi={0.3,0.5,0.7,0.9}`, mean up-duration `L={2,4,8,16}`, seed 42.

## What ran before the amendment

The original [materialize_candidates.py](materialize_candidates.py) was **generator-only** and did not launch ns-3. It was stopped cleanly on 2026-11-30 with SIGTERM after the N162-removal amendment was recorded.

It currently:

1. Loads and hashes the registered A1 skeleton graphs.
2. Generates Y candidates over the full `10 x 10 x 10 = 1,000` parameter grid per family-size stratum.
3. Generates the registered E parameter grid per family-size stratum.
4. Builds 300-frame dynamic graph traces.
5. Computes graph-level metrics, including the literal adversity metric components.
6. Writes compressed JSONL frame files under `candidate_inputs/Y` and `candidate_inputs/E`.
7. Would have written `candidate_ledger.csv` only after all candidate rows; it was stopped before that point.

The current implementation is serial: one family-size stratum is processed at a time, with Y candidates before E candidates. It is not running ns-3 concurrently with candidate generation.

## Current measured progress

At the clean-stop inventory:

- Materializer process: stopped, exit code 143.
- Y frame files: 1,882.
- E frame files: 24.
- Total materialized frame files: 1,906.
- Candidate-input storage: 64,629,714 bytes at inventory.
- Final candidate ledger: not present.
- ns-3 processes started by this run: none.

The stopped run produced Y files for geodesic `N=42`, geodesic `N=92`, and a partial geodesic `N=162` block. Its complete file manifest is [stop_manifest_20261130.sha256](stop_manifest_20261130.sha256), and its status is recorded in [stop_report_20261130.md](stop_report_20261130.md).

## Active amended continuation

The active amendment excludes `N=162` and covers only `N=42` and `N=92`. The resumable runner is [continue_reduced.py](continue_reduced.py). It writes to the fresh [candidate_inputs_reduced](candidate_inputs_reduced) directory and appends each completed row immediately to `candidate_ledger_reduced.jsonl`. It remains generator-only; ns-3 has not started.

The amended workload is 10,000 Y rows plus 160 E rows before selection, with a final target of 200 protocol variants. The original N162 artifacts remain read-only historical output and are not reused implicitly.

## Forecast runtime

The historical exhaustive candidate workload was:

- 15,000 Y candidates: `15 strata x 1,000`.
- 240 E candidates: `15 strata x 16`.
- 15,240 candidate traces total.

The run has processed approximately 1,903 files, or 12.5% of the nominal candidate-file count, after about 2 days 19 hours of wall-clock time. The observed throughput is roughly 670 files/day, but this is uncertain because `N=162` traces are slower than `N=42` and `N=92` traces.

That forecast no longer applies. The amended N42/N92 continuation removes the slow N162 block and is expected to take approximately **8–12 days**, subject to measurement from the new incremental runner. This excludes adversity selection, gate validation, ns-3 execution, post-processing, and plotting.

The earlier shorter estimate was optimistic because the materializer is evaluating the complete Y grid rather than only the five eventual adversity-selected cells per stratum.

## Pipeline after materialization

1. Complete candidate generation.
2. Verify candidate ledger row counts, source labels, graph hashes, frame hashes, and metric completeness.
3. Sort candidates within each family-size-source stratum by the registered adversity ordering.
4. Select the five registered adversity-rank cells.
5. Record and pass the B5 gates G0–G3 before any protocol run.
6. Prepare new, non-overwriting ns-3 input/output directories.
7. Run the selected Y and E traces with AODV and OLSR.
8. Produce protocol metrics such as PDR, delay, throughput, route behavior, and final B5 plots/reports.

The amended 200 protocol variants are separate from the 10,160 candidate traces. The current continuation creates a dynamic-graph candidate database; it is not yet the final ns-3 results database.

## Audit and safety constraints

- Historical BP0, A4.5, and prior Beta artifacts remain read-only.
- The current B5 continuation authorizes generator-only reconstruction; it does not authorize ns-3 execution before the gates pass.
- The materializer refuses to overwrite a non-empty candidate-input directory.
- Missing inputs, hash mismatches, infeasible source parameters, or resource failures must stop the process rather than trigger silent substitution or clamping.
- The governing records are [B5/prereg.md](prereg.md), [beta/gates.md](../gates.md), and this status summary.
