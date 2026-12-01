# B7-0 preregistration: offline preflight

Status: preregistered before B7-0 computation. Historical B5, B6, BP0, Beta, and Alpha artifacts are read-only. Source E only; Y is excluded and never pooled. B7-0 spends 0 protocol variants and launches no ns-3 process.

## Registered decisions

The primary B7 question is whether adversity predicts protocol performance. B7-2 is proposal-only and uses F=500, as selected by the user after the audit. This does not alter B6's registered F=300 or the B7-0 sensitivity values below. The repository's operative amended Beta cap is 1,200; the requested 135/300 versus 335/340 discrepancy was not found. The repository records Alpha 335/340 separately and not charged to Beta, and Beta's historical 500 cap amended to 1,200. If later documentation supplies a different ledger, execution stops pending an explicit amendment.

## B7-0.1 integrity audit

Record hashes for the B6 runner, B6 plan, selected-cell ledger, B6 protocol ledger, B5 source ledger, selected B5 frame files, A1 graph files, ns-3 launcher, and graph-run binary. Compare available recorded hashes exactly. If a required comparison hash is absent, mark it unknown and fail closed for any protocol execution; no ns-3 run is authorized by B7-0.

## B7-0.2 seed audit

Inspect existing B6 logs and source code for run seed, flow seed, and routing seed. B6's recorded run seed is 42. The B6 flow seed is deterministic from B6, E, graph ID, and candidate rank. Routing seed is not separately parameterized unless the launcher proves otherwise. If changing run seed is proved to have no effect, record the zero-noise stop condition and do not authorize B7-1.

## B7-0.3 F sensitivity

For the 12 feasible E cells in geodesic N=42, regenerate using the registered Edge-Markovian generator, with seeds 43, 44, 45, 46, and 47 and F in {20,120,300}. For each cell, seed, and F record requested F, realized frame count, realized up fraction, mean completed up-run length, number of complete up-runs, A/N, lambda, Hbar, and requested L. Report pooled sample SD of A/N with ddof=1 by cell and F. State which L values have fewer than three complete up-runs on average at F=20. This stage is descriptive and has no numerical gate.

## B7-0.4 accounting

Record the B7-1 maximum of 60 protocol variants and the B7-2 proposal cost for the selected design options. B7-1 is not authorized by this preregistration; it requires a separate hashed preregistration after B7-0 is reported and explicit authorization. Every attempt, including failure, counts as a variant. No retries, substitutions, or clamping are permitted.

## Fixed configuration for any future B7-1 proposal

Interpolation remains off, the 7B channel and B6 graph-run binary/build are required, and B6 warm-up, phi, window, flows, and source E are retained. The B7-1 seed set is B6 seed 42 plus two new seeds fixed in its own preregistration. Replay epochs are not independent realizations. No protocol execution occurs in B7-0.

Outputs are only under b7/. Every stage has a preregistration hash, CSV data, report, gates entry, commands in run.sh, and a stage manifest. Variants spent in B7-0: 0.
