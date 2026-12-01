# B6 alternative adversity analysis: results report

## Executive summary

This analysis compares the registered literal adversity score $A$ with the skeleton-relative proposal $A_{rel}$. The results show that the two scores are strongly but not perfectly aligned: the alternative changes the scale and produces some rank changes, while preserving much of the within-stratum ordering. The strongest conclusion is therefore that $A_{rel}$ is a useful sensitivity analysis of the adversity definition, not evidence that it is a better predictor of network performance.

## Data and scope

The analysis is a read-only post-analysis of the completed B6 E-only replay. It uses 50 selected traces: five topology families, two network sizes, and five selected trace ranks per family-size stratum. The 100 existing protocol replays comprise one AODV and one OLSR run for each selected trace. Y and E were not pooled, and no new trace or ns-3 run was generated.

Each dynamic trace contains **20 epochs** ($F=20$). The epoch count is the number of frame states used to compute the dynamic metrics; it is not the number of independent graph realizations. Replay epochs are also not independent statistical replicates.

The main data products are [per_trace.csv](per_trace.csv), [per_stratum_ordering_components.csv](per_stratum_ordering_components.csv), [component_correlations.csv](component_correlations.csv), and [performance_association.csv](performance_association.csv). Figures are grouped under [N42](N42) and [N92](N92). The preregistered report is [report.tex](report.tex), with compiled output in [report.pdf](report.pdf).

## Definitions

The literal score is

$$
A=N\left[\lambda+(1-\bar H)\right].
$$

The alternative uses the all-links-up skeleton health $H_{sk}$:

$$
H_{sk}=E_{glob}(G_{sk})(1-C_D(G_{sk})),
$$

$$
A_{rel}=N\left[\lambda+\left(1-\frac{\bar H}{H_{sk}}\right)\right].
$$

The corresponding health-disruption terms are $D_{lit}=1-\bar H$ and $D_{rel}=1-\bar H/H_{sk}$. No clamping was applied.

## Recomputation and consistency

All 50 selected traces were independently read from the registered B5 frame inputs, graph and frame hashes were checked, and the literal $A$ value was recomputed. The maximum absolute difference from the selected-cell ledger was zero at the recorded precision. The preregistration hash used before computation was:

`ec9a35146ecb722fbb64fb100923a3530083e9d701e04b6e4d0fc258f41b4e55`

The artifact manifest was verified after the figures and this report were created.

## What the alternative score changes

The alternative score is always lower than the literal score in these results because it measures dynamic health loss relative to each topology's own skeleton health rather than relative to an absolute health value of one. This matters because the skeletons have different baseline health values. For example, at $N=42$, recorded $H_{sk}$ values range from about 0.374 to 0.431 across the five families; at $N=92$, they range from about 0.252 to 0.379. The larger graphs generally have lower skeleton health in this calculation.

No selected trace had $D_{rel}<0$. The observed ranges were:

| Network size | Traces | Literal $A$ range | Relative $A_{rel}$ range | Fraction with $D_{rel}<0$ |
|---:|---:|---:|---:|---:|
| 42 | 25 | 41.85 to 70.07 | 17.22 to 54.39 | 0 |
| 92 | 25 | 96.17 to 164.99 | 45.08 to 124.60 | 0 |

The scatter figures in [N42](N42) and [N92](N92) show the expected positive relationship with the identity line $A=A_{rel}$ above most points. The difference between the scores is not a simple constant offset: it depends on the skeleton health and the realized dynamic health.

## Ordering and rank stability

Within family-size strata, Spearman correlation between $A$ and $A_{rel}$ was between 0.7 and 1.0. Four strata were perfectly ordered by the two scores; the remaining strata had limited rank changes. Rank-flip fractions ranged from 0 to 0.2. This means the alternative definition usually agrees on which traces are more adverse, but it can change the ordering enough to matter when selecting only a small number of traces.

The ordering result is strongest for ER and BA at $N=42$, where the correlation was 1.0 and the rank-flip fraction was zero. The least aligned strata were BA at $N=92$ and WS at $N=42$, with Spearman correlation 0.7 and rank-flip fraction 0.2. These are descriptive results with only five traces per family-size stratum, so they should not be treated as stable population estimates.

## Topology structure

The $H_{sk}$ bars show that topology families do not start from the same structural baseline. Consequently, the literal score mixes dynamic disruption with the absolute health of the skeleton, whereas $A_{rel}$ removes that particular baseline factor. This is the main conceptual reason to examine both scores.

The component tables compare $\lambda$, $D_{lit}$, and $D_{rel}$ with edge-up fraction, edge-flip rate, and probe uptime. The results should be read as decomposition diagnostics, not causal evidence. Probe uptime is informative for this E-only analysis, but it is not an independent dynamics axis: it is derived from the same trace process.

## Protocol performance association

The performance figures compare background median PDR against $A$ and $A_{rel}$ separately for AODV and OLSR. The performance table also contains probe PDR associations and the available PHY receive-drop maximum. MAC retry counts were not present in the existing B6 summary schema; they are therefore recorded as unavailable rather than reconstructed or imputed.

Several negative Spearman associations occur, especially for $N=42$ and for OLSR, which is consistent with higher adversity being associated with lower PDR in some strata. However, the pattern is not uniform. At $N=92$, multiple family-protocol combinations are weak, flat, or positive. The direction also depends on whether background or probe PDR is used and whether AODV or OLSR is considered.

The alternative score does not uniformly improve the performance association. Some strata have a stronger absolute correlation with $A_{rel}$, while others favor $A$ or show little difference. Therefore the registered condition that $A_{rel}$ adds nothing beyond $A$ should not be interpreted as established from these data; neither score is validated as a general predictor here. The small within-stratum sample size ($n=5$) makes individual rank correlations coarse and sensitive to one observation.

## Interpretation

The results support three limited conclusions:

1. **The alternative definition is not redundant.** It changes adversity values substantially because it normalizes dynamic health by the topology-specific skeleton health.
2. **The alternative usually preserves ordering.** Strong positive within-stratum correlations and low-to-moderate rank-flip fractions indicate broad agreement with the literal score, with meaningful exceptions.
3. **Predictive superiority is not demonstrated.** The protocol associations are heterogeneous across topology, size, protocol, and PDR definition. The analysis is descriptive and cannot establish causality or generalization.

The practical recommendation is to report $A$ and $A_{rel}$ together when comparing topology families. $A$ retains the absolute-health interpretation; $A_{rel}$ is useful for asking how much dynamic degradation occurs relative to the structural capacity of each skeleton.

## Limitations

- $A_{rel}$ is a proposal and is untested as a general predictor.
- $H_{sk}$ is a skeleton property and can hide structural fragility that is itself scientifically relevant.
- $A_{rel}$ can be negative in general, even though no negative values occurred in these 50 selected traces.
- There is one graph realization per family-size cell.
- The source is E only; source Y was not pooled into this analysis.
- The sample size is five selected traces per family-size stratum.
- Epochs are repeated frame states, not independent realizations.
- Performance associations are descriptive rank summaries, not fitted trends, significance tests, or causal estimates.
- The existing B6 summary did not expose MAC retry counts, so those values were not inferred.

**Variants spent: 0.**
