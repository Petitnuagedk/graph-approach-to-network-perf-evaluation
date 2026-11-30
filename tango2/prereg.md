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
