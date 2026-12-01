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

## Tango2 T1–T5 — staged follow-on plan — 2026-11-30

**PLANNING RECORD ONLY — NOT AUTHORIZED.** The detailed T1–T5 descriptions are recorded in [Tango2 preregistration](../../tango2/prereg.md) under the stable title **T1–T5 staged follow-on plan**. The pre-change preregistration SHA-256 was `8630428a08be651b632be7aeb3ab939f3ba15836ba77be4b8a3a45962a175b1b`; the appended planning section changes that hash. T1–T5 have no effective work, no ns-3 execution, and no protocol variants authorized. Each stage remains separately gated and must stop pending explicit user authorization. T3 additionally requires a user decision on targeted-search rank semantics; T4 is proposal-only and cannot generate Y-mem data.

## Tango2 T0 — completion report — 2026-11-30

**COMPLETED WITH QUALIFICATION.** T0 executed under preregistration SHA-256 `8630428a08be651b632be7aeb3ab939f3ba15836ba77be4b8a3a45962a175b1b`, before the T1–T5 planning section was appended. Source identity, exact support checks at F=12 and F=20, and scratch gzip/JSONL integrity passed. The snapshot contained 783 valid files, and metrics were absent from frame files. The cost profile total was 2,314.5 seconds; metric computation dominated at approximately 97–99%. The registered named-component 90% decomposition condition is failed/limiting because the current metric call is monolithic. Results and hashes are recorded in [t0_report.md](../../tango2/t0_report.md), [t0_result.json](../../tango2/t0_result.json), and [MANIFEST.sha256](../../tango2/MANIFEST.sha256). No ns-3 run or protocol variant was spent.

## Tango2 T1 — completed-stratum rank-separation audit — 2026-11-30

**STOPPED/FAILED.** T1 used current preregistration SHA-256 `340d4e58240c63e3a9fb63e959ddbf64057f37579d978fcd2fc6b6632faa7554` and read the active B5 ledger without modifying it. The snapshot had 1,140 ledger rows and 816 successes, but no fully completed expected stratum: geodesic N42 E had 12/16 rows, geodesic N42 Y had 680/1,000, and geodesic N92 Y had 124/1,000. The adjacent-level separation condition also failed for each observed partial stratum. T2–T5 remain stopped; no ns-3 run, protocol variant, retry, substitution, or clamping occurred. See [t1_report.md](../../tango2/t1_report.md).

## Tango2 T1 — corrected rerun — 2026-11-30

**STOPPED/FAILED — SUPERSEDES THE PRECEDING T1 DISPOSITION.** The first completion test incorrectly excluded infeasible rows. The geodesic N42 Y stratum was complete at 1,000/1,000 registered rows: 680 successful and 320 infeasible, with zero failed. The corrected read-only rerun used preregistration SHA-256 `340d4e58240c63e3a9fb63e959ddbf64057f37579d978fcd2fc6b6632faa7554`; the ledger remained stable. Its adjacent rank differences were `26.0923`, `3.60774`, `1.73611`, and `1.26056`; pooled SD was `4.88698`, so the `>2 SD` threshold was `9.77396` and the separation gate failed. T2–T5 remain stopped. No ns-3 run, protocol variant, B5 modification, retry, substitution, or clamping occurred. See [t1_report.md](../../tango2/t1_report.md).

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

## B6 E-only protocol replay — authorization and preflight — 2026-11-30

**AUTHORIZED, NOT YET EXECUTED.** The user authorized the prepared B6 scope: E only; five families; N=42 and N=92; five selected adversity ranks per stratum; AODV and OLSR. This is 50 selected cells and 100 protocol variants. The user accepted the 120/180-frame warm-up convention and the ns-3 root `/home/hledirach/Documents/sp1-sp2`.

- **G0:** prepared inputs validate the B5 ledger, graph hashes, and frame hashes; fresh B6 output root is used. **PASS.**
- **G1/G2:** all ten strata contain exactly 12 feasible plus 4 infeasible E outcomes; selection contains 50 unique cells and the plan contains exactly 100 protocol variants. **PASS.**
- **G3:** preflight observed `MemAvailable=23052440 kB`, zero swap, ns-3 executable present, and no conflicting generator or ns-3 process. **PASS.**
- **Execution status:** no ns-3 process has been launched. B6 execution may begin only from the prepared plan using the explicit execution flag; no other source or topology is authorized.

## B6 E-only protocol replay — execution started — 2026-11-30

**IN PROGRESS.** Following the user authorization and the passing B6 preflight, the runner was launched at `nice 19` with two workers against `/home/hledirach/Documents/sp1-sp2`. The prepared 100-variant plan is being used without changing source class, topology scope, selected cells, or protocol settings. No outcome is inferred while the process is running; the append-only protocol ledger will record each completed attempt.

## B6 E-only protocol replay — completion and post-analysis — 2026-12-01

**COMPLETED.** All 100 authorized protocol variants finished with exit code 0: 50 selected E cells, each replayed with AODV and OLSR. No Y, N=162, DSDV, retry, substitution, or pooling was performed. The post-analysis joined all 100 results to their B5 adversity values and produced separate N=42 and N=92 topology-coloured plot folders, protocol subfolders, dashboards, Q1–Q4 descriptive bands, and a joined summary CSV. See [B6 analysis report](B6/analysis/report.md). The result is descriptive and does not convert the plots into a causal or universal ranking claim.
