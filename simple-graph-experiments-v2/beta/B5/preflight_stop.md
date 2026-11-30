# B5 preflight stop — 2026-11-27

## Decision

**STOPPED before protocol execution.** The user selected the two-source design (`Y` + `E`, 300 protocol variants). The registered design requires complete replayable 300-frame inputs for every source class, topology family, and size before candidate selection and ns-3 launch.

## Verified blocker

The historical E artifacts under `alpha/BP0/amendment_3/` contain summary metrics, generation audits, and realized-duration summaries, but no replayable frame matrices or frame-path mapping. The historical E records cover only the earlier N=42 characterization cells and do not provide the registered five-cell candidate inputs for all 15 family-size strata. They cannot be treated as replayable inputs or silently substituted.

The existing Y replay inputs likewise cover the completed N=42 BP0 pilot only. They are not a complete all-family/all-size B5 candidate pool.

Therefore G1 fails for the current two-source full sweep. No candidate selection, frame generation, ns-3 invocation, output directory creation, or protocol variant was started. Historical Alpha, BP0, and A4.5 artifacts remain unchanged.

## Required continuation

To proceed, a new append-only continuation must register and hash:

1. a reproducible Y generator run for all five families and N=42/92/162;
2. a reproducible E generator or replay-source run for the same 15 strata;
3. complete 300-frame matrices and oracle metrics for every candidate;
4. the deterministic five-cell selection table;
5. a fresh B5 output root and exact 300-row protocol ledger.

The current preregistration is retained. No source is downgraded, replaced, or inferred from the historical summaries.