# BP0 Amendment 5 provenance

Amendment 5 preregistration SHA-256: 7a9e9f4de865d1f85560b9e8fbb2bd27be94bc63c2041318e5308c45609104c6

Existing Amendment 2, 3, and 4 outputs were read-only. `run_amendment_5_selection.py` produced `selection.csv` from `amendment_3/metrics_amendment_3.csv`; no trace or metric output was modified. The S3 result remains unchanged.

S3 waiver record: S3 FAIL (geodesic rho(A,Dbar): Y=0.1046, E=0.1766) WAIVED by user decision as an explicit deviation. The gate was not amended or relaxed. Reason: S3 was weak evidence by prereg disclosure and Dbar is a poor tracking covariate at mean degree ~6. The waiver does not establish that A measures dynamics.

The selected source-Y geodesic pool has 144 successful traces and 15 selected traces, split into three matched-density tercile strata. E is excluded by design because its validation failed. No ns-3 build identity or A4.5 record was confirmable in the workspace; therefore P0 and the pilot were not launched.

The final Amendment 5 output hashes are recorded in `MANIFEST.sha256`.
