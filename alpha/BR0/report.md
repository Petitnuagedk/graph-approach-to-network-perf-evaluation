# Stage B-R0 — realizability diagnosis

**Status:** complete, offline only. **Protocol variants: 0.** No ns-3, selector build, stability ordering, Beta launch, or B1 was performed.

## Gate summary

See [gates.md](gates.md). G0 **FAIL** (provenance changed); G1 **PASS / sampler-starved flag not raised**; G2 **PASS**; G3 **NOT RUN**; G4 **NOT RUN**. The G0 failure is not an infeasibility result. The LP result is a marginal-realizability result only.

## Step 0 — provenance and definitions

The preregistration was hashed before computation: `ec13fc39ae65db8ef94d36e74988c523e78a41548d7b7a3e7171e38096e01ceb`.

The current Beta-pinned hashes were: timelineBlockGenerator `bef6db8fef54b6f2f59c301acfab4bde32e6ffdfd1645ab0b5f5149eed72b8e7`; frameGenerator `e84971f89cb966a574bf447ce8135c0c241b407be14e5066db2f82f3c2ec6b4b`; dynaGraph `8e75cb59139516bfcc6ccfe672281575c4e8490fdf03d5d5bbcbef8a8b203c42`; toolbox `a5b977aaff8aa132d3b7c53b6609863fb6393e94a03bee239a12399ce144e485`.

The registered Beta hashes for frameGenerator and dynaGraph match. The timeline hash does not match the registered `c10fa53a…a8a4` value; the current file contains the unregistered default change `sync` → `indep`. The exact working-tree diff is preserved by Git and the changed copies are: the Beta-pinned copy, the archived `alpha/beta/B0` copy, `alpha/A0R/YaDyGaGa`, and `alpha/A2/A2d/item1/source`. The latter three were edited before BR0 and were not reverted. The current repository commit is `37bb2bf33aa6807a64fd53f75d4980480efba3d0`; the requested `5a497f51` commit was not resolvable in the local repository. The archive hash inventory and diff command are in the execution record; G0 therefore fails.

In the pinned source, `MPCTimelineBlockGenerator` documents independent per-pair timelines for `mode="indep"` and one shared replicated timeline for `mode="sync"` at [timelineBlockGenerator.py](../../simple-graph-experiments-v2/beta/B0/pinned_A0R2_5a497f5/yadygaga/timelineBlockGenerator.py#L378-L405). Its implementation builds per-pair Boolean timelines and then converts them to pair-specific IDs at [timelineBlockGenerator.py](../../simple-graph-experiments-v2/beta/B0/pinned_A0R2_5a497f5/yadygaga/timelineBlockGenerator.py#L432-L499). The class does not check whether an arbitrary joint row is realizable as one graph’s connectivity relation; it generates pair states independently or replicates one state. The MPC pool sampler instead evaluates each sampled graph against all pairs and groups the resulting joint status tuple at [frameGenerator.py](../../simple-graph-experiments-v2/beta/B0/pinned_A0R2_5a497f5/yadygaga/frameGenerator.py#L71-L150), so those sampled rows are graph-realized.

The B0 acceptance runner bypasses the timeline-generator class: it expands the pool cases into a bag, shuffles it, selects 300 statuses, assigns IDs, and calls `MPCDynamicGraph` at [run_mpc_b0.py](../../simple-graph-experiments-v2/beta/B0/run_mpc_b0.py#L52-L85). Thus changing the class default does not explain the historical B0 output.

The `0.89` figure remains **undefined in the surviving record**. The reports describe an approximate per-pair realized-life range, while the current 1M JSON gives per-pair lifetimes from 0.9167 to 0.9733 and a pooled arithmetic mean of 0.94977. No surviving OR-Tools model or log identifies `0.89` as a mean, an objective, a pair-frame match score, or an exact solver bound. The available record therefore does not support assigning a precise meaning to `0.89`. No OR-Tools timeline-vs-graph formulation can be verified from the current files.

Exact audit commands were: `sha256sum alpha/BR0/prereg.md`; the four-file `sha256sum` command over the Beta-pinned tree and the three archived copies; `git rev-parse HEAD`; `git show -s --format='%H %s' 5a497f51`; `git diff -- <four timelineBlockGenerator.py paths>`; `rg -n '0\.89|OR-Tools|objective|horizon|1000000' ...`; and `alpha/BR0/run.sh`. The only default edit is `mode: str = "sync"` to `mode: str = "indep"`; no frame sampler, graph builder, or toolbox edit was made in BR0.

The 44 pairs are not 44 background flows. The registered construction is 43 background pairs from `llround(0.05 * C(42,2))`, plus one explicit probe pair, producing 44 ordered pairs; the probe is included once. This is recorded in [MPC_prereg.md](../../simple-graph-experiments-v2/beta/B0/MPC_prereg.md#L20-L49). The historical B0/1/2 flaw was that the dynamic constraint was attached to the observer/probe pair while the protocol traffic also contained background pairs; the surviving transition record establishes the design flaw, but does not contain a complete causal per-background-pair delivery audit. It is therefore not claimed here that every unconstrained background pair was disconnected or undeliverable.

## Step 1 — fixed-pool histogram

The existing stored 100,000-trial pool was loaded from `pool_p05_statuses.csv`; its status hash is `91f36466beaf8bbec77a9d889d4053132f97ea5783c778466628e1ae95b1ecae`. It contains 9,495 distinct status masks and 100,000 trial rows. The up-count [15,29] inclusive occurred 1,380 times, or 1.38%; therefore the preregistered G1 sampler-starved flag (<1.0%) was not raised.

The pair marginal summary was: mean 0.9412257, median 0.94204, range [0.91681, 0.95675]. The histogram is in [pool_histogram.csv](pool_histogram.csv). These are raw pool marginals, not selected-frame lifetimes.

## Step 2 — LP frontier

SciPy HiGHS version 1.18.1 solved the exact fractional LP over the 9,495 distinct status masks. The objective was the maximum pair marginal error, not mean error.

| Target $L^*$ | $\epsilon^*$ | Support | First binding-pair count |
|---:|---:|---:|---:|
| 0.1 | 0.286372 | 24 | 24 |
| 0.2 | 0.186372 | 24 | 24 |
| 0.3 | 0.087376 | 29 | 28 |
| 0.4 | 0.015110 | 41 | 41 |
| 0.5 | 0.000000 | 45 | 44 |
| 0.6 | 0.000000 | 45 | 44 |
| 0.7 | 0.000000 | 45 | 44 |
| 0.8 | 0.000000 | 45 | 44 |
| 0.9 | 0.000000 | 44 | 44 |

The first target where $\epsilon^*>0.05$ is $L^*=0.1$; the first target at or above the 0.05 tolerance is $L^*=0.4$. At $L^*=0.5$, G2 **PASS** with $\epsilon^*=0$. This means the sampled pool is not marginally insufficient. It does not prove that a 300-frame integer selection exists, and it says nothing about time ordering, stability, persistency, or ns-3 behavior.

The complete frontier and binding-pair lists are in [lp_frontier.csv](lp_frontier.csv), and machine-readable metrics are in [br0_metrics.json](br0_metrics.json).

## Step 3 and Step 4

G3 was not run. No integer rounding, selector, CP-SAT model, stability ordering, or time-ordered construction was built. G4 was not run because G2 passed; no second pool was generated.

## Proposals only

The requested column-generation, partition-walk, and tolerance/`k`-background-pair alternatives are recorded in [proposals.md](proposals.md). All require explicit user approval and a new preregistration under the no-generator-edit rule. No proposal was implemented.

## Decisions needed from the user

1. Decide whether to approve an integer-rounding study (G3) and specify its solver/node budget; BR0 did not run it.
2. Decide whether to restore the registered pinned provenance or approve a provenance amendment for the independent-default edits; no revert or re-pin was performed.
3. Decide whether the aggregate acceptance rule should be adopted, and if so fix the exact mean/worst-pair thresholds before any new run.
4. Decide whether OR-Tools evidence should be recovered or reproduced in a separate preregistration before assigning any meaning to `0.89`.
5. Keep Beta and B1 stopped pending those decisions.
