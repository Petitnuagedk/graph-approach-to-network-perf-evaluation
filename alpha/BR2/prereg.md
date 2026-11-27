# Stage B-R2 — status-graph and corrected temporal feasibility

**Status:** preregistration; offline only. **Protocol variants: 0.** No ns-3, Beta, B1, generator/sampler edits, or historical-artifact edits.

## Frozen inputs

Reuse `alpha/BR0/pool_p05_statuses.csv`: geodesic N=42 r1, p_edge=0.5, pool seed 11, 100,000 trials, 44 pairs, 9,495 distinct masks. Representative stored graphs remain the lowest trial index per status. G0 provenance remains OPEN.

## Numeric gates

1. Status graph: restrict to distinct statuses with up-count in [15,29]. For h in {2,4,6,8,10,14}, include directed edges for Hamming distance <=h and self-loops only in the diagnostic. Report degree distribution, component sizes, edge count, and largest-component fraction. Descriptive evidence only; flag `temporally_sparse` if largest component <10% of restricted nodes or mean non-self degree <1.
2. Corrected temporal LP: use all 9,495 statuses, directed edges with Hamming distance <=h, h in {2,4,6,8,10,14}. Drop self-loops from the flow support. Require per pair `|flips_p-r| <= delta`, with `delta=0.25*r`, and minimize life epsilon. Use L* {0.5,0.7,0.8,0.9} and stability {0.8,0.9}; `U=round(300L*)`, `D=300-U`, `K=round(1+(1-stability)(U-1))`, `r=(2K-1)/299`. A cell passes iff epsilon <=0.05 and all flip bands are met. If graph memory is exceeded, report failure and do not subsample.
3. Constructive rounding: only cells passing Step 2. Use deterministic integer circulation totaling 300 and Eulerian circuit extraction; fixed solver seed 7200+cell index and node budget 100,000. G2 passes iff extracted sequence has mean life error <=.05, worst pair <=.10, and all pair flips inside the declared band. No K=1 CP-SAT.
4. Subset fallback: k in {1,5,10,20,30,43}; five subsets each, seeds {5101..5105}, probe included. At L* {0.5,0.8}, stability .9, run life LP and corrected temporal LP with best full-pair h. Report every subset, epsilon, and largest k where all five pass. No retries.

No result-dependent thresholds or seeds may be changed. Sample SD uses ddof=1. All post-result decisions are labelled as written after BR2 results.
