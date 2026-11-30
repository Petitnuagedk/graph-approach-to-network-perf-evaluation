# Amendment 8 provenance

Preregistration was hashed before extraction or execution:
`e79f2d9db665cfaae19ab7b7599107ac42b3de37ab162afe392ce81ea2521437  prereg_amendment_8.md`

A4.5 source files and outputs were read-only. Exact extraction used the A4.5 geodesic N=42 realization-1 seed-42 AODV and OLSR config.json, flows.csv, and trace_replay_results.csv files. The full command is recorded in pilot_report.md and command.txt under each Amendment 8 P0 output directory.

P0 attempted AODV once. The wrapper passed arguments as separate ns3 launcher arguments, while this ns3 launcher requires the runtime arguments after `--` (the historical A4.5 runner passed one complete run string). ns3 rejected the arguments before graph-run execution and exited 1. OLSR was not attempted after the preregistered failure stop. No P0 metrics were produced, no retry occurred, and the pilot was not run.

Current identity hashes and the unsupported `ns3 --version` result are recorded in pilot_report.md. The final Amendment 8 manifest covers only new files under this directory; existing A4.5 and Amendment 7 artifacts were not modified.
