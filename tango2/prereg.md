# Tango2 T0 preregistration — B5 adversity-targeting preflight

**Registered:** 2026-11-30, before Tango2 measurements. **Protocol variants:** 0. **Scope:** read-only source audit, denominator audit, exact support verification, persistence audit, and scratch cost profile only. No B5 output, running process, ns-3 executable, or historical artifact may be modified.

## Frozen inputs and identity

Use the isolated A0-R2 patched copy only, with `behavior="patched"`. Required identity: commit `5a497f51815c85552fb0998b723460f16d0f50a0`, tree `32b243bc84b587f1782ead0d0ac56382a57425e5`; module hashes: timeline `c10fa53afaf4ce323835ed0ffd87de0322b6df7ccc63918c22736b409c13a8a4`, frame `e84971f89cb966a574bf447ce8135c0c241b407be14e5066db2f82f3c2ec6b4b`, dynaGraph `8e75cb59139516bfcc6ccfe672281575c4e8490fdf03d5d5bbcbef8a8b203c42`, toolbox `a5b977aaff8aa132d3b7c53b6609863fb6393e94a03bee239a12399ce144e485`.

## Registered grids and rules

Y grid: `path_life`, `stability`, and `persistency`, each in `{0.1,0.2,...,1.0}`, with `F=300`, `p_edge=0.5`, and seed `42`; this is 1,000 parameter tuples per family-size stratum before feasibility. E grid: `pi={0.3,0.5,0.7,0.9}`, mean up-duration `L={2,4,8,16}`, seed `42`; this is 16 tuples per stratum. Y feasibility uses `U=round(F*life)`, `D=F-U`, `K=round(1+(1-stability)*(U-1))` for nonzero `U`, and exact support is feasible iff `K <= D+1`; infeasible rows are recorded with status and no frame file by the materializer.

The literal implemented metric is `A=N*(lambda+(1-H_bar))`. `lambda` is the fraction of unordered node-pair/frame transitions for which shortest-path edge sets differ; `H_bar` is the mean over frames of global efficiency times one minus Freeman degree centralization of the largest connected component. This is equivalent to [adversity.tex](../adversity.tex)'s definition; no implementation deviation is assumed until measured.

Rank ordering is `(A, path_life, stability, persistency, source_class, graph_id)` over feasible candidates. The registered selection uses nearest-rank targets `0.00,0.25,0.50,0.75,1.00` after duplicate parameter removal; B5 selection itself is not performed by Tango2.

## T0 tests and gates

1. Source identity must match all frozen hashes; otherwise stop.
2. Count exact feasible Y cells at `F=300` and compare against 1,000 per stratum and the stated total. Report materializer treatment and true completion fraction per observed stratum.
3. Brute-force all binary schedules at `F=12` and `F=20` for the full life/stability grid and compare support counts to the A0-R2 closed form. Any mismatch fails and stops Tango2.
4. Copy only completed source trace files to `tango2/scratch_snapshot/`, verify gzip/JSONL integrity, and determine whether metrics are in files or only in the in-memory ledger.
5. Profile five fixed feasible Y candidates at each N in `{42,92,162}` on scratch. Record elapsed timings for graph load, generator, metric, and serialization; the named-component 90% accounting gate fails if the current monolithic metric function prevents lambda/efficiency/centralization decomposition.

No T1–T5 work is authorized by this preregistration. Stop after T0 and wait for user authorization, including after a failed gate.

## T1–T5 staged follow-on plan — planning record

**Recorded:** 2026-11-30. **Status:** planned only; no effective work, protocol variants, ns-3 execution, or source-class decision is authorized by this section. This section records the intended follow-on questions and gates so that later authorization cannot silently change their scope. Each stage must stop at its own gate and await explicit user authorization before the next stage begins.

### T1 — completed-stratum rank-separation audit

Use only fully completed, independently verified strata available at the snapshot time. Record exactly which family-size-source strata are complete; do not infer completion from similar files or substitute incomplete inputs. Test whether the effective adversity levels are at least five per stratum and whether selected adjacent rank differences exceed two pooled standard deviations. Any failed condition stops T1 and prevents T2–T5 execution.

### T2 — metric and caching comparison

Compare three labelled approaches without changing the registered literal rank semantics: **L**, the literal implementation; **X**, exact optimization/caching with maximum absolute `delta(A) <= 1e-9`; and **S**, a pair-subsample screen. For S, require within-stratum Spearman correlation `rho >= 0.98` and maximum `|delta(A/N)| <= 0.01`. Measure speed even if an accuracy gate fails. No approximation may be presented as the literal metric.

### T3 — targeted-search design study

Evaluate cheaper targeted-search strategies only after separate preregistration. T3 may not decide rank semantics autonomously. Before execution, the user must choose whether targeted-search ranks mean quantiles of the exhaustive grid or positions on the observed `[min,max]` interval. The chosen interpretation, search budget, stopping rule, and failure handling must be recorded before T3 starts.

### T4 — `Y-mem` proposal only

Prepare a preregistration-ready design for a separate source class named **Y-mem**, using the A2d item-1 per-edge memory sampler. Y-mem must remain separately labelled and must never be pooled with Y. The proposal must state its generator identity, provenance, numeric feasibility and fidelity gates, metric definition, rank interpretation, and resource limits. T4 is proposal-only; no Y-mem generation or comparison is authorized by this record.

### T5 — decision table

Produce one decision table comparing: **A**, continue exhaustive generation; **B**, adopt the T3 search; and **C**, change the Y source using the T4 proposal. The table must report measured cost and evidence, identify which gates passed or failed, state what each option changes about the meaning of adversity rank 0.25, and preserve stopped, invalid, waived, skipped, and executed states distinctly. T5 is analysis and documentation only unless separately authorized.

### Common follow-on restrictions

T1–T5 remain generator/metric-design work only: zero ns-3 runs and zero protocol variants. The B5 continuation and all live or historical B5 outputs remain protected. Each stage requires a fresh preregistration-hash check, resource and process guard, and append-only gate entry. No stage may silently retry, clamp, substitute, overwrite, or convert a failed gate into a pass.
