# BP0 Amendment 5 pilot report

| Item | Result |
|---|---|
| S2 | PASS, unchanged |
| S3 | FAIL, unchanged; explicit user waiver recorded, not amended or relaxed |
| Selection | 15 successful geodesic N=42 source-Y traces; 5 per realized-density tercile |
| P0 | NOT RUN: ns-3 3.46.1/build hash and A4.5 seed-42 record not confirmable |
| Pilot | NOT RUN: P0 prerequisite and build confirmation unavailable |

## Waiver and selection

S3 FAIL (geodesic rho(A,Dbar): Y=0.1046, E=0.1766) WAIVED by user decision as an explicit deviation. The gate was not amended or relaxed. Reason: S3 was weak evidence by prereg disclosure and Dbar is a poor tracking covariate at mean degree ~6. The waiver does not establish that A measures dynamics. Geodesic Y within-stratum ratios copied from within_strata.csv: p_edge 0.3/0.5/0.7; A 0.7625/0.7990/0.6261, lambda 0.6418/0.6796/0.5403, 1-H_bar 0.1913/0.1189/0.0483; density-dominated flags: A false/false/false, lambda false/false/false, 1-H_bar true/true/true. Edge-up-fraction-only A variance R2 is 0.03985 for geodesic Y.

Selection table: selection.csv. Pool was source Y only by design; E was excluded because its validation failed. Y and E were not pooled. Tercile cuts were 0.9441596424 and 0.9909899900; 15 traces were selected, 5 per stratum, using nearest-rank lambda positions and trace-ID tie breaks.

Frame accounting assumption: warm-up on the all-links-up frame, then 300 trace frames at 1 frame/s; user may amend. This was not exercised because build/P0 prerequisites failed. No PDR, retry, collision, or pilot result exists.

Beta pilot variants: 0/40
Protocol variants (Alpha ledger): 0

The Amendment 5 manifest covers new outputs. Limitations: one graph realization; geodesic N=42 only; probe-only constraint; i.i.d. edge draws; random-link lifetime uncontrolled; A untested as a predictor; n=5 per stratum. No Beta launch, B1, sampler change, P0, or ns-3.

Decisions needed: waive S3 for the pilot as an explicit deviation or amend the gate; two-axis plot versus scalar A; A versus A_rel; pilot extension to other families/N=92; E-source pilot; G0; Beta cap.
