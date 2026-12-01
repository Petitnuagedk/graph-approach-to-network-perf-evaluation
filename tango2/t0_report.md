# Tango2 T0 report

**Date:** 2026-11-30  
**Status:** completed with qualified gates; no ns-3 and zero protocol variants.

## Execution identity

T0 executed under preregistration SHA-256 `8630428a08be651b632be7aeb3ab939f3ba15836ba77be4b8a3a45962a175b1b`. The canonical preregistration was subsequently amended with the T1–T5 planning record; its current SHA-256 is `340d4e58240c63e3a9fb63e959ddbf64057f37579d978fcd2fc6b6632faa7554`. This does not retroactively change the T0 execution record.

The frozen A0-R2 source identity check passed: required commit, tree, and four module hashes matched.

## Results

- Y grid cells audited: 100.
- Feasible Y cells at `F=300`: 77.
- Brute-force support verification at `F=12`: passed for all registered life/stability cells.
- Brute-force support verification at `F=20`: passed for all registered life/stability cells.
- Scratch files copied: 783.
- Invalid gzip/JSONL files: 0.
- Metrics in frame files: no; frame files contain frame, node, and edge data only.
- B5 remained active during the snapshot; the snapshot is therefore a time-specific completed-file snapshot, not a complete B5 dataset.

## Cost profile

The five-candidate scratch profile took 2,314.5 seconds in total:

| N | total seconds | dominant component |
|---:|---:|---|
| 42 | 34.3 | metric computation |
| 92 | 384.5 | metric computation |
| 162 | 1,895.7 | metric computation |

Metric computation accounted for approximately 97–99% of each size-specific total. The registered named-component 90% accounting condition cannot be satisfied by the current monolithic metric call; this is recorded as a failed/limiting T0 condition, not converted to a pass.

## Gate disposition

T0 source, support, and file-integrity checks passed. The metric decomposition condition is failed/limiting. No silent retry, clamping, substitution, or B5 modification occurred. T0 is closed. T1 may begin only under its separate stage gate and must stop before T2.
