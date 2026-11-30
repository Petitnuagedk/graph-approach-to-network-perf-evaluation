# BP0 Amendment 9 prerequisite stop

Amendment 9 stopped during Step 1a before patch-timeline extraction, flow reconciliation, launcher dry-run, launcher fix, or any simulation.

The A4.5 preregistration specifies a static all-links-up baseline: one repeated all-up frame per timestep, 1 fps, 420 total frames for N=42, 120/180/320 s warm-up by size, 300 s post-warm-up, and windows [120,420], [180,480], and [320,620] s. It specifies phi and the positive-pair flow-count rule, 7B channel settings, interpolation OFF, seed 42, and static baseline scope.

It does **not** specify how a DYNAMIC trace is replayed: no dynamic warm-up rule, dynamic trace length, or dynamic total-frame accounting is registered. Amendment 9 therefore requires user direction and forbids assuming Amendment 5/7 accounting or transferring the static A4.5 accounting to dynamic traces.

No launcher fix was applied or dry-run executed. No pilot variant, determinism variant, or other run occurred. Amendment 8's invalid P0 charge remains 1; current Amendment 9 execution charge is 0. Beta pilot variants remain 0/40 and Protocol variants (Alpha ledger) remain 0.
