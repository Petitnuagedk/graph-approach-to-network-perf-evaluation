# Beta gate log

## B5 adversity-stratified full sweep — G1 stop — 2026-11-27

**STOPPED.** The user selected the registered two-source (`Y` + `E`) design. Read-only inspection verified that historical E artifacts contain summaries but no replayable frame matrices or frame-path mapping, and that existing Y replay inputs cover only the completed N=42 pilot. The required all-family/all-size candidate inputs therefore do not exist. G1 failed before candidate selection or protocol execution. No ns-3 process, output directory, or Beta protocol variant was started.

## B5 adversity-stratified full sweep — generator continuation authorization — 2026-11-27

**AUTHORIZED — GENERATOR ONLY.** The user authorized reconstructing fresh Y and E candidate traces for all five families and N=42/92/162. This does not authorize ns-3. Candidate generation must use new B5 output paths, preserve all historical inputs, compute the literal `A` components, and stop before protocol launch until G0–G3 are recorded as passed.

## B5 reduced-size continuation without N162 — clean stop and amendment — 2026-11-30

**AMENDED — GENERATOR-ONLY CONTINUATION.** By user authorization, the exhaustive all-size materialization is stopped after partial output preservation. The historical N=42/92/162 registration and its incomplete run remain unchanged. The active continuation excludes N=162 and covers only five families × two sizes × two source classes. The amended selected protocol target is 200 variants; N162 artifacts are retained read-only and excluded from selection. The stopped run is not a gate pass. New continuation artifacts must use a fresh output path, incremental ledger writes, verified hashes, and the amended G0–G3 row counts before any ns-3 execution.

Amended generator gate arithmetic: G1 expects 10,000 Y-grid rows plus 160 E-grid rows before selection, with 10 family-size-source strata represented; G2 expects 200 selected protocol rows, exactly 100 per source class, and 20 per family-size stratum; G3 remains `MemAvailable >= 8 GiB`, zero used swap, and at most two workers. The continuation runner is [continue_reduced.py](B5/continue_reduced.py), and its incremental generator ledger is separate from the stopped run.

## Tango2 T0 — registration — 2026-11-30

**REGISTERED — READ-ONLY, GENERATOR-ONLY.** Tango2 T0 preregistration SHA-256: `8630428a08be651b632be7aeb3ab939f3ba15836ba77be4b8a3a45962a175b1b`. T0 is authorized only to audit source identity, Y/E denominators, exact schedule support, completed-file integrity, metric persistence, and scratch cost. At preflight no `materialize_candidates.py` or `continue_reduced.py` process was present. No B5 output is modified, and no protocol variant is spent. T0 must stop before T1–T5 and await authorization.

## B5 adversity-stratified full sweep — registration — 2026-11-27

**REGISTERED — PROTOCOL EXECUTION GATED.** The user selected an adversity-stratified full sweep across all five topology families, N=42/92/162, AODV/OLSR, and five registered adversity cells per family-size stratum. The stable amendment title is **B5 adversity-stratified full sweep**. The current 1,200 protocol-variant cap is retained. The registered matrix is 300 protocol variants: two explicitly labelled source classes (`Y` and `E`), 15 family-size strata, five cells, and two protocols. The literal metric remains `A=N[lambda+(1-H_bar)]`; BP0's S3 failure/waiver remains historical and disclosed.

Only generator-only candidate materialization and preflight are authorized at this point. Protocol execution is stopped pending G0–G3: complete all-stratum source reconstruction, immutable candidate selection, exact 300-row ledger validation, fresh output-root validation, and the zero-swap/8-GiB resource guard. No Alpha, A4.5, or BP0 historical artifact is changed.

## Revised-scope correction — 2026-10-13

**DOCUMENTATION ONLY.** [Beta charter](Beta.md) now supersedes A4.4 as the baseline reference: Beta will vary stability, persistency, and path life with YaDyGaGa on the pending A4.5 static all-links-up baseline. Scope remains AODV and OLSR at N=42/92/162; DSDV and adversity remain excluded/deferred. A4.4 is retained only as historical dynamic frame replay. No B0/B1 or other Beta run was performed.

## Beta charter registration — 2026-11-12

**REGISTERED — NO RUNS.** [Beta charter](Beta.md) was updated to register the B0–B5 subfolder layout and hashed before any Beta execution. SHA-256: `2896cbd19a7991701a52099939fe173630c1d669bb59bbb45e4fcbde852ba1ff`.

The charter fixes the research question, static A4.4 baseline, network-size and dynamic-axis definitions, path-life/stability/persistency support limits, $K\le D+1$ feasibility rule, level and seed policies, 500-variant user cap, stage order B0–B5, gates, descriptive attribution, plotting, limitations, and open decisions. It explicitly excludes DSDV, random-link fraction/lifetime, constrained-path count, and adversity until validated. The running Alpha ledger 335/340 is not charged to Beta.

No B1 harness check, axis characterization, generator run, ns-3 run, sweep, or adversity work was performed. No Alpha artifact, preregistration, `budget.md`, or A4.4 record was edited. [Registration report](report.md) lists the written sections and unresolved unknowns.

## Canonical-root merge record — 2026-11-12

The root `beta/` directory is canonical. The Alpha staging contents were merged without overwriting existing root files or deleting the staging directory. The merged B0 feasibility and provenance records are now under [B0](B0/), and B1 remains blocked. No Beta execution occurred.

## Execution amendment — 2026-11-13

The preceding preparation status is historical. A4.5 is complete with 30/30 successful static runs, the user raised the cap to 1,200, and B1 was explicitly authorized. Only B1 is covered by this authorization; later Beta stages remain gated.
