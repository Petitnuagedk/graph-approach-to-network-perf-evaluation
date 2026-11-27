# BR0 gates

| Gate | Result | Value / reason |
|---|---|---|
| G0 provenance | FAIL | Current Beta-pinned timeline hash differs from registered c10fa53a…a8a4; it is bef6db8f…2b8e7. The three changed archived copies are recorded in the report. No re-pin or revert performed. |
| G1 sampler-starved flag | PASS / flag not raised | 1,380/100,000 = 1.38% of sampled trials have up-count 15–29; threshold for the flag is <1.0%. |
| G2 LP at life 0.5 | PASS | HiGHS eps*=0.0 (within numerical precision); 45-status support. |
| G3 integer rounding | NOT RUN | G3 is conditional on G2 passing, but BR0 stops after the LP diagnostic as required by the user’s stop boundary; no integer selector or rounding was built. |
| G4 union pool | NOT RUN | G4 is conditional on G2 failing; G2 passed. |

Protocol variants: 0.

The G0 failure is a compliance/provenance finding, not a sampler or realizability result. The LP PASS means frame marginals are realizable as a fractional mixture over the sampled statuses; it does not establish a 300-frame integer sequence, temporal order, stability, persistency, or protocol feasibility.
