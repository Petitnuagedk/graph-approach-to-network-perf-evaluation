# BP0 current status — 2026-11-27

## What BP0 is doing

BP0 is the adversity-first-look pipeline for the N=42 dynamic-network study. It evaluates the preregistered adversity metric `A = N * (lambda + (1 - H_bar))` on YaDyGaGa (`Y`) and Edge-Markovian (`E`) trace families, then conditionally tests whether dynamic adversity is associated with ns-3 communication outcomes. The metric, thresholds, source labels, S1–S4 gates, S3 failure, explicit S3 waiver, and the Beta/Alpha ledger separation are unchanged.

The 15 geodesic `Y` traces selected in Amendment 5 are the current ns-3 pilot inputs. Their historical compressed JSONL sources are under `alpha/BP0/amendment_2/traces/`; all 15 source hashes were verified. Amendment 10 derived 420-frame dense CSV inputs by placing 120 frames from each source prefix before the 300-frame source replay. The sources remain read-only.

## Current execution

Amendment 10's first launch was blocked before ns-3 because the mandatory resource guard found approximately 1.15 GiB used swap. The user then stated that swap was deactivated and explicitly authorized Amendment 11, which permits retrying only those 30 pre-launch attempts. No started run is being retried and no protocol, seed, frame input, or command setting changed.

The Amendment 11 retry is currently running through:

`alpha/BP0/amendment_10/run_pilot.py run`

It runs up to four concurrent ns-3 variants from `/home/hledirach/Documents/sp1-sp2`, using the built `scratch/graph-run` binary. The live commands use:

- 15 selected trace inputs × AODV and OLSR = 30 registered variants
- `Node_0:Node_16` probe flow
- 50 kbps, 1024-byte packets, 802.11g/7B settings
- interpolation off
- 20 dBm transmit power
- 1 fps
- seed 42 and flow seed 2854691897
- `--warmup=0` because the 120-frame dynamic warm-up is already in each 420-frame input
- output root: `alpha/BP0/amendment_10/runs/`

At the time this summary was written, the process and several `ns3.46.1-graph-run-default` children were active; the build system was also compiling `scratch_graph-run` for one queued launch. Results are not yet available and no outcome is inferred from running processes.

## Accounting

- Amendment 8: one invalid pre-simulation attempt, retained.
- Amendment 10: 30 pre-launch resource-guard failures, retained.
- Amendment 11: retry of those same 30 variants; it adds no new protocol variant.
- Beta-pilot ledger: 31/40 before the Amendment 11 outcomes are classified.
- Alpha protocol ledger: 0.
- Determinism check: not entered.
- A4.5 equivalence: not claimed; this is a within-build pilot.

## Governing records

- Canonical preregistration: `alpha/BP0/prereg.md`
- Gate ledger: `alpha/BP0/gates.md`
- Retry ledger: `alpha/BP0/amendment_10/attempts_amendment_11.csv` after completion
- Earlier stop ledger: `alpha/BP0/amendment_10/attempts.csv`
- Pilot report: `alpha/BP0/amendment_10/pilot_report.md`
- Artifact manifest: `alpha/BP0/amendment_10/MANIFEST.sha256`

The retry must finish before PDR, delay, control-traffic, MAC-retry, collision, readiness, or reading-rule conclusions are written.

## Amendment 11 completion update

The authorized retry completed with 30/30 exit-code-zero ns-3 runs: 15 selected traces under AODV and OLSR. Each run produced a `trace_replay_results.csv` with 420 applied frames. The retry ledger is `alpha/BP0/amendment_10/attempts_amendment_11.csv`; the original Amendment 10 pre-launch failures remain in `attempts.csv`.

The next step is aggregation and validation of the per-run metrics. No scientific reading has yet been made from the successful exit codes alone.

## Analysis completion update

Aggregation is complete. Four descriptive plots and per-run/reading-summary CSVs are in `alpha/BP0/amendment_10/analysis/`. The report records protocol-specific Spearman readings and density-stratum means. No fitted trends were used. The result schema does not expose a separate MAC-retry counter or readiness endpoint, so those fields remain unavailable; PHY drops are retained. The registered pilot batch is complete and stopped; extensions require a new amendment.
