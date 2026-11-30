# BP0 Amendment 10 prerequisite stop

Amendment 10 was preregistered and hashed before any run. The user's dynamic accounting clarification is recorded: for selected geodesic N=42 traces, 120 dynamic warm-up frames plus 300 dynamic trace frames at 1 fps, total 420 frames, measurement window [120,420] s.

Read-only verification then found no stored dynamic frame file or frame-path mapping for the 15 selected trace IDs in `alpha/BP0/amendment_5/selection.csv`. The immutable trace records contain `frame_sha256` and summary parameters, but no replayable frame path; the selected IDs are not represented by files under the workspace's dynamic-frame roots. Existing `Graph/dynamic_frames` files are differently named artifacts and cannot be silently substituted.

Consequently the A4.5 single-run-string launcher dry-run could not be constructed for an actual selected trace, and no pilot variant was launched. No launcher fix was applied, no output directory was created for a pilot, and no determinism check was entered.

Status: STOP pending recovery or explicit user authorization of a reproducible trace-input mapping. Amendment 8 invalid P0 charge remains 1; Amendment 10 charge is 0. Beta pilot variants: 0/40. Protocol variants (Alpha ledger): 0. No Beta launch, B1, sampler change, retry, or A4.5-equivalence claim.
