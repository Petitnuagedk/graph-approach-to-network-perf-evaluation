# Tango2 T1 report

**Date:** 2026-11-30  
**Status:** stopped at gate; T2–T5 not executed.

## Boundary and identity

T1 used the current canonical preregistration SHA-256 `340d4e58240c63e3a9fb63e959ddbf64057f37579d978fcd2fc6b6632faa7554`. The B5 continuation remained active, so T1 read the ledger only and did not modify B5 files. The ledger size and modification time were unchanged during the audit. Available memory was 23,252,176 kB; swap total and free were zero.

## Completed-stratum audit

The active ledger snapshot contained 1,140 rows and 816 successful rows. No expected stratum was complete:

| stratum | successful rows | expected rows | complete |
|---|---:|---:|---|
| geodesic, N=42, E | 12 | 16 | no |
| geodesic, N=42, Y | 680 | 1,000 | no |
| geodesic, N=92, Y | 124 | 1,000 | no |

No other strata had successful rows in the snapshot. Therefore the requirement to use only fully completed strata was not met.

The five nearest-rank levels were present numerically in each partial stratum, but this does not repair incomplete-stratum status. The adjacent-level separation condition also failed for every partial stratum under the registered threshold of more than two pooled standard deviations.

## Gate disposition

**T1 STOPPED/FAILED.** No fully completed stratum was available, and the separation condition failed for all observed partial strata. T2, T3, T4, and T5 are not executed. No ns-3 run, protocol variant, B5 modification, retry, substitution, or clamping occurred.

## Correction and rerun — 2026-11-30

The original completion test incorrectly counted only successful rows. Infeasible rows are registered outcomes and count toward ledger completion. The first processing stratum, geodesic `N=42`, source `Y`, was therefore complete at `1,000/1,000` rows: 680 successful, 320 infeasible, and zero failed.

The corrected read-only T1 rerun used preregistration SHA-256 `340d4e58240c63e3a9fb63e959ddbf64057f37579d978fcd2fc6b6632faa7554`. The ledger was stable during the audit. It produced five effective nearest-rank levels: `37.5531`, `63.6454`, `67.2531`, `68.9892`, and `70.2498`. Adjacent differences were `26.0923`, `3.60774`, `1.73611`, and `1.26056`; the pooled standard deviation was `4.88698`, giving a two-standard-deviation threshold of `9.77396`. The registered separation condition therefore failed.

**Corrected final disposition: T1 STOPPED/FAILED.** T2, T3, T4, and T5 remain stopped. No ns-3 run, protocol variant, B5 modification, retry, substitution, or clamping occurred.
