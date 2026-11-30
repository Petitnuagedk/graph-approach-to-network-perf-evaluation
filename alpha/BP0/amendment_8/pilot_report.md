# BP0 Amendment 8 report

Status: STOP at P0; no retry and no pilot.

A4.5 config records ns3_version unknown and null source hash. Build identity is inferred from count equivalence only. This is an explicit deviation from identity confirmation. P0 uses A4.5's own frame accounting (420 repeated static frames, zero warm-up, warmup_mode first, 1 s frames), not the BP0 pilot accounting.

## A4.5 extraction

| protocol | probe tx/rx | background tx/rx | IP tx/rx | control packets/bytes | flows | phi | frames |
|---|---:|---:|---:|---:|---:|---:|---:|
| AODV | 2557/2538 | 109831/109063 | 394749/475279 | 24649/1185582 | 44 | 0.05 | 420 |
| OLSR | 2557/2493 | 109831/107806 | 353492/427210 | 15875/4004620 | 44 | 0.05 | 420 |

A4.5 command line (AODV; replace routing and output directory for OLSR): `./ns3 run scratch/graph-run --framesCsv=/home/hledirach/Documents/J2/simple-graph-experiments-v2/alpha/A4/A4.5/inputs/geodesic_N42_r1__F420.csv --outDir=<A4.5 run directory> --routing={aodv|olsr} --flows=Node_0:Node_16 --dataRate=50kbps --packetSize=1024 --lossThresholdDb=150 --interpolate=false --defaultLossDb=1000000 --txPowerDbm=20 --linkUpLossDb=10 --linkDownLossDb=125 --fps=1 --seed=42 --warmup=0 --warmupMode=first --instrumentation=true --flowFraction=0.05 --flowSeed=2854691897 --a3bForwardLog=false --dumpRoutes=true`

Config fields extracted: source_git_hash=null; ns3_commit=null; ns3_version=unknown; seed=42; data_rate=50kbps; packet_size_bytes=1024; channel_profile=legacy; loss_threshold_db=150; interpolate=false; default_loss_db=1000000; tx_power_dbm=20; link_up_loss_db=10; link_down_loss_db=125; fps=1; frame_duration_s=1; warmup_requested_s=0; warmup_effective_s=0; warmup_mode=first; static_oracle_mode=frame; a3_instrumentation=true; flow_fraction=0.05; flow_seed=2854691897; a3b_forward_log=false. The 44 configured source/destination pairs are preserved in the read-only A4.5 config and flows files.

## P0 comparison

| protocol | exit code | result |
|---|---:|---|
| AODV | 1 | FAIL before graph-run; no P0 output fields observed |
| OLSR | not attempted | STOP after AODV failure |

The BP0 wrapper constructed the A4.5 argument values but invoked ns3 with separated arguments rather than the A4.5 wrapper's single run-string form; ns3 rejected them before execution. Therefore every required P0 field difference is `not observed` (probe tx/rx, background tx/rx, IP tx/rx, control packets), not a count match or mismatch. No retry is authorized. Amendment 7's R0 statement is superseded; R0 is not run because P0 failed.

## Build identity

| item | recorded | inferred | not recoverable |
|---|---|---|---|
| ns3 binary | current SHA-256 `7a2ecf7ceaa98da97e23f6b9730dada01e3548458617d8ba454d57d15d0dfa7e` | count equivalence not established | A4.5 binary identity |
| graph-run.cc | current SHA-256 `9745439728fd4c5ca5f8667c90abb596e5c6746a81b21b9260d0904f0b63a433` | count equivalence not established | A4.5 source hash |
| BP0 wrapper | SHA-256 `340e5831a745d257bfc0339335aa001d4dfaa90dff1a9b19687500e0fc49ef8b` | — | A4.5 wrapper hash |
| ns3 version | — | — | `--version` unsupported; A4.5 says unknown |

Pilot: NOT RUN because P0 failed. The preregistered pilot assumption was warm-up on the all-up frame, then 300 trace frames at 1 frame/s; assumption, user may amend. Beta pilot variants: 0/40. Protocol variants (Alpha ledger): 0.

Manifest: see `MANIFEST.sha256`. No Beta launch, B1, sampler change, interpolation change, or retry occurred.
