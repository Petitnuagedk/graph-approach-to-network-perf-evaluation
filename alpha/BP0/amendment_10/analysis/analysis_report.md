# BP0 Amendment 10/11 pilot analysis

Thirty exit-code-zero ns-3 runs were aggregated: 15 selected geodesic traces under AODV and OLSR. No fitted trends are shown; plots use registered trace labels, protocol markers, and density-stratum colours.

## Spearman readings

| protocol | axis | rho(PDR) | n |
|---|---|---:|---:|
| aodv | lambda | 0.4321 | 15 |
| aodv | one_minus_H_bar | -0.9250 | 15 |
| aodv | A | 0.1393 | 15 |
| aodv | A_rel | -0.3607 | 15 |
| olsr | lambda | -0.2571 | 15 |
| olsr | one_minus_H_bar | -0.4643 | 15 |
| olsr | A | -0.5429 | 15 |
| olsr | A_rel | -0.8357 | 15 |

## Stratum PDR means

| protocol | stratum | mean PDR | n |
|---|---:|---:|---:|
| aodv | 1 | 0.5007 | 5 |
| aodv | 2 | 0.4724 | 5 |
| aodv | 3 | 0.3939 | 5 |
| olsr | 1 | 0.1211 | 5 |
| olsr | 2 | 0.1256 | 5 |
| olsr | 3 | 0.0723 | 5 |

## Limitations

The current graph-run result schema does not expose a separate MAC-retry counter or readiness endpoint; `mac_retries_max` and `readiness` are therefore recorded as unavailable, while PHY drops are retained. Results are within-build and are not A4.5-equivalent.

Beta pilot variants: 31/40

Protocol variants (Alpha ledger): 0
