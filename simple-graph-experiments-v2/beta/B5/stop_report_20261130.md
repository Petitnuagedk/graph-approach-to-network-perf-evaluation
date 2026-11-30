# B5 clean stop report — 2026-11-30

## Decision

The user authorized removal of N=162 from the active B5 continuation. The all-size run was stopped with SIGTERM after the amendment was appended to the canonical preregistration. This is a stopped, incomplete historical run, not a passed gate.

## Process

- Program: `beta/B5/materialize_candidates.py`
- PID: `108643`
- Stop signal: SIGTERM
- Terminal exit code: 143
- ns-3 launched by this process: no
- Candidate ledger at stop: not present; the original program writes its ledger only after all strata finish.

## Preserved outputs

The original output directory was not deleted or rewritten:

- Directory: `beta/B5/candidate_inputs/`
- Total files: 1,906
- Approximate size at inventory: 64,629,714 bytes
- Y, N=42: 680 files
- Y, N=92: 680 files
- Y, N=162: 522 files
- E, N=42: 12 files
- E, N=92: 12 files
- E, N=162: 0 files

The partial N=162 files are retained read-only and excluded from the amended active ledger. The completed-looking N=42/N=92 files are also historical partial outputs from the stopped all-size run; they are not silently promoted to complete amended rows without hash and metadata validation.

## Amendment

The active scope is now five families, N=42/92, Y and E, with a final selected protocol target of 200 variants. The canonical preregistration records the pre-amendment SHA-256 and the scope change. The gate log records the stop and amended target append-only.

## Next step

A new continuation directory and runner must be created. It must write rows incrementally, verify any reused artifact by exact hash, refuse collisions, and remain generator-only until amended G0–G3 pass.
