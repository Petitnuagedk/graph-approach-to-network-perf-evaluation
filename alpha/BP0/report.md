# BP0 report

1. BP0 stopped at S1 before admitting trace metrics or launching ns-3. This is PRE-BETA; no Beta analysis was pooled.
2. Preregistration was hashed before computation: `4570f1c161597e748be8c3035259c8f735121fd072cfaf1387aa6d4b2b33bc8f`.
3. Protocol variants (Alpha ledger): 0. Beta pilot variants: 0/40.
4. G0 remains OPEN. No existing generator, archive, graph-run.cc, or historical artifact was edited.

## Gate table

| Gate | Result | Reason |
|---|---|---|
| S1 | FAIL | The preregistered connected-path unit test contradicts the formula in adversity.tex. |
| S2 | NOT RUN | S1 stop rule. |
| S3 | NOT RUN | S1 stop rule. |
| S4 | NOT RUN | No final multi-stage output set was admitted. |
| P0 | NOT RUN | S1 failure stops before ns-3. |

## S1 finding

5. For a static connected four-node path, lambda=0, mean global efficiency=0.7222222222222221, mean C_D=0.33333333333333326, H_bar=0.4814814814814814, and the literal adversity.tex formula gives A=2.0740740740740744.
6. The preregistration simultaneously requires static connected path A=0. These requirements are inconsistent. The implementation therefore preserves the literal formula and records S1 FAIL; it does not silently normalize or alter A.
7. Static disconnected A>0 passed, node-relabelling invariance of lambda passed, the fixed-fixture scaling check passed, and the five random F=20 vectorized/reference checks passed to 1e-9.
8. The result is a metric-definition issue, not evidence about network performance or trace feasibility.

## Other frozen housekeeping

9. The read-only pair reconciliation is: 43 registered background flows plus one designated probe pair = 44 transmitting pairs at N=42. BP0 constrains only the probe pair.
10. The four recorded YaDyGaGa module hashes are in `yadygaga_module_hashes.txt`; the actual timeline hash is recorded without reverting or re-pinning.
11. The SPC path used for BP0 calls `SPCTimelineBlockGenerator(..., behavior="patched")` explicitly; it does not rely on the MPC default. In the source copy, this is the constructor/generation path in `timelineBlockGenerator.py` around lines 8–28 and 126–127 of `run_bp0.py`.
12. p_edge was preregistered as an expected edge fraction only; source Y has no cross-frame edge memory. Source E remains labelled `edge_markovian`; its prior A2e L=8 marginal/duration failure is not repaired here.

## Stop decision

13. No A-vs-performance plot is valid from this stage because S1 failed before S2-S4 and P0. Partial exploratory process artifacts, if present under the working BP0 directory, are not admitted as BP0 results and are not pooled.
14. This decision is written after BP0 results: amend the metric definition or amend the connected-static unit gate, hash the new preregistration, and rerun BP0 from a clean BP0 output directory. Do not widen p_edge/pi, alter thresholds, or launch ns-3 under the current registration.

## Decisions needed

15. Decide whether to normalize global efficiency/health so the connected-path fixture has A=0, or replace the S1 fixture with a complete graph consistent with the literal formula.
16. Decide whether to authorize a fresh BP0 run after that amendment, whether to extend the pilot to other families/N=92, how to resolve G0, and the operative Beta cap.
