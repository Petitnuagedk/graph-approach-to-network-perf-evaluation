# BR1 gates

| Gate | Result | Value |
|---|---|---|
| G0 provenance | OPEN | Same registered timeline-generator mismatch as BR0; no revert or re-pin. |
| G1 temporal LP | PASS/FAIL by cell | All cells with L*=0.5, 0.7, 0.8, 0.9 pass at h=2; both L*=0.3 cells fail because eps=0.087376. Flip rates are 0 through self-loop stationary flow. |
| G2 tolerance tier | FAIL for all constructed cells | No constructed cell met mean life error <=0.05, worst pair <=0.10, and run range. |
| G2 exact tier | FAIL for all constructed cells | No constructed cell met life and +/-25% K criteria. |
| G3 stability 1.0 | NOT RUN | CP-SAT nested-interval model was not executed in this offline implementation; no feasibility claim. |
| G4 subset fallback | NOT RUN | Subset fallback was not needed for the registered temporal LP route and was not executed. |

Protocol variants: 0.
