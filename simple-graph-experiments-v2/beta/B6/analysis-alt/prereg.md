# ANALYSIS-ALT: alternative adversity analysis (skeleton-relative definition)

**Status:** preregistered before computation. **Campaign root:** `simple-graph-experiments-v2/beta/B6/`. **Variants spent: 0.** This is an offline, descriptive, read-only analysis of the completed B6 E-only results. No trace generation, ns-3 run, protocol variant, sampler change, selection change, or source pooling is permitted. All outputs are confined to this new `analysis-alt/` folder. A rerun must use a new timestamped subfolder; existing non-empty output is never overwritten.

## Inputs and provenance

Read B6 `selected_cells.csv`, B6 `plan.csv`, B6 `protocol_ledger.jsonl`, B6 `analysis/b6_analysis_summary.csv`, B6 frame CSV inputs, and the source B5 compressed frame files referenced by the selected-cell ledger. Verify B5 frame hashes and A1 graph hashes against recorded values before use. Existing protocol results are read-only. Source classes Y and E are never pooled; this B6 input contains E only. Replay epochs are not independent realizations.

## Definitions

For each frame graph $G_t$, compute in float64
\[
H_t=E_{glob}(G_t)(1-C_D(LCC_t)),\quad \bar H=F^{-1}\sum_tH_t,
\]
where $C_D$ is Freeman degree centralization of the largest connected component. Compute $\lambda$ as the shortest-path edge-set change rate over all unordered node pairs and adjacent frames, exactly as the campaign implementation. Literal adversity is $A=N[\lambda+(1-\bar H)]$. For the all-links-up skeleton $G_{sk}$ compute $H_{sk}=E_{glob}(G_{sk})(1-C_D(G_{sk}))$, then $A_{rel}=N[\lambda+(1-\bar H/H_{sk})]$. Also record $D_{lit}=1-\bar H$ and $D_{rel}=1-\bar H/H_{sk}$. No clamping is allowed, including negative $D_{rel}$ or $A_{rel}$.

If the campaign metric implementation is unavailable or fails verification, independently verify this implementation against a networkx reference on five random $F=20$ traces to tolerance $1e-9`; otherwise stop the affected analysis. Recompute $A$ for each of the 50 selected B6 traces, compare to the selected ledger value, report the maximum absolute difference, and stop if any difference exceeds $1e-9`.

## Part 1: recomputation and consistency

For every selected trace compute $H_{sk}$, $D_{rel}$ and $A_{rel}$. Report the fraction with $D_{rel}<0$, minimum $D_{rel}$ per family-size, $H_{sk}$, $A_{static}=N(1-H_{sk})$, minimum and maximum $A$, and minimum and maximum $A_{rel}$. Flag static-offset dominated when $A_{static}>0.5\min(A)$.

## Part 2: ordering

Per family-size-source stratum report Spearman and Kendall tau between $A$ and $A_{rel}`, tie counts, pairwise rank-flip fraction, and overlap of literal versus $A_{rel}$ selections at ranks 0, .25, .50, .75, 1.00. Report Spearman between each $A_w=N[\lambda+wD]$, $w\in\{0.5,1,2\}$, for both $D_{lit}$ and $D_{rel}$, and literal $A$. At fixed size, separately for source E, rank families by median $A$ and median $A_{rel}$ and report whether order differs.

## Part 3: component structure

Per family-size-source stratum compute Spearman of $\lambda$, $D_{lit}`, and $D_{rel}` against mean edge-up fraction, mean edge-flip rate, and probe uptime. Probe uptime is informative only for source E and is stated as such. Compute descriptive variance share $R^2$ of $A$ and $A_{rel}$ explained by mean edge-up fraction alone. Flag density-dominated when within-stratum range is below 25% of total range across strata.

## Part 4: performance association

Because B6 protocol results exist, use background median per-flow PDR first and probe PDR second. Per AODV and OLSR, family-size-source stratum, compute Spearman rho against $A$, $A_{rel}$, $\lambda$, $D_{lit}`, and $D_{rel}`; report $n`, MAC retries max, and PHY collision drops max. Label rho as `tracks` for rho <= -0.5, `flat` for |rho| < .3, and `inconclusive` otherwise. Compare absolute rho for $A_{rel}`, $A`, and mean edge-up fraction. Report `A_rel adds nothing beyond A` only if every stratum has absolute-rho difference below .1; otherwise report that the condition is not met. No fitted trends, significance claims, static-reference PDR normalization, protocol ranking, or causal claims. Performance rows are restricted to the 50 selected B6 traces.

## Figures and deliverables

Create A versus $A_{rel}$ scatter per stratum, a $D_{rel}$ histogram with zero line, per-family $H_{sk}$ bars, and PDR versus $A$ and $A_{rel}$ side-by-side per protocol. Use matplotlib, legends on every plot, family colours, protocol line styles, and source markers. Write all code, CSV tables, figures, `report.tex`, `report.pdf` if TeX is available, `run.sh`, and `MANIFEST.sha256` only inside `analysis-alt/`. Every report table value must come from a CSV in this folder. The report must contain Definitions, Data and provenance, Recomputation check, Ordering comparison, Component structure, Performance association, and Limitations. Limitations must state that $A_{rel}$ is a proposal and untested as a predictor; $H_{sk}$ is a skeleton property and hides structural fragility; $A_{rel}$ can be negative; there is one graph realization per family-size cell; source Y has i.i.d. edge draws and source E failed its own validation gates, so neither is a controlled dynamics axis; and $n$ per stratum is small. The final line is exactly `Variants spent: 0.`
