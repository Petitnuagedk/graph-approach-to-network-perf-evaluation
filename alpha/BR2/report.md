# BR2 report

1. Stage: B-R2; offline; protocol variants: 0.
2. Frozen input: BR0 pool, 100,000 rows, 44 ordered pairs, 9,495 distinct statuses.
3. Preregistration was hashed before computation: `2c3da1784c777c1c9410fa24f012644039271f689d8fc59df0810927378e841d`.
4. G0 remains OPEN; no generator, sampler, archive, Beta, B1, or ns-3 file was changed.

## Status graph

5. Restricted graph contains 1,355 statuses with up-count in [15,29].
6. h=2: 346 directed edges, mean degree 0.2554, 1,216 components, largest fraction 0.0111.
7. h=4: 1,820 directed edges, mean degree 1.3432, 884 components, largest fraction 0.1373.
8. h=6: 6,766 directed edges, mean degree 4.9934, 431 components, largest fraction 0.6199.
9. h=8: 19,110 directed edges, mean degree 14.1033, 113 components, largest fraction 0.9144.
10. h=10: 46,936 directed edges, mean degree 34.6391, 20 components, largest fraction 0.9860.
11. h=14: 192,454 directed edges, mean degree 142.0325, one component, fraction 1.0000.
12. The preregistered sparse diagnostic flags the pool as temporally sparse at h=2; h=4 also has many isolated statuses.

## Corrected temporal LP

13. The model was prepared with self-loops dropped and two-sided flip bands delta=0.25r.
14. The first full-pool sparse LP attempt exceeded the offline resource envelope.
15. All 48 cells (4 life targets x 2 stability values x 6 h values) are retained in `temporal_lp.csv` with status `resource_limit` and epsilon blank.
16. No status is reported as infeasible, and no subsampling was performed.
17. This is a computational indeterminacy, not a mathematical infeasibility result.

## Constructive and fallback steps

18. Integer-circulation rounding and Eulerian extraction were not run because no temporal LP cell returned a passing epsilon.
19. The life-only subset LP ran for k={1,5,10,20,30,43}, five seeds each, with the probe included; see `subsets.csv`.
20. The corrected temporal subset fallback was not run because “best full-pair h” was not established by Step 2.
21. K=1 CP-SAT was skipped exactly as instructed.

## Audit and decision

22. `status_graph.csv`, `temporal_lp.csv`, `subsets.csv`, `constructive.csv`, metrics, gates, preregistration, hash log, and manifest are included.
23. The result supports a sparse-pool warning and a resource-limited corrected-LP stage; it does not support a general impossibility claim.
24. Decision needed: either authorize a larger offline resource envelope/solver implementation, or redefine the admissible status support before rerunning. No threshold or seed was changed here.
