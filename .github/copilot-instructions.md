# Project-wide experiment preregistration rules

- Maintain exactly one canonical preregistration per experiment. For BP0, the canonical file is `alpha/BP0/prereg.md`.
- Append amendments as dated sections in that canonical preregistration; do not create separate `prereg_amendment_*.md` files.
- Each amendment must have one stable human-readable title in its preregistration section. Use that exact title in the amendment heading, report, gate entry, and artifact names or documented slugs. Do not silently rename an amendment between records.
- Preserve auditability in the canonical preregistration: record the amendment title, date, status, scope, decision, and the pre-change SHA-256 of any superseded preregistration text or artifact.
- Historical outputs and prior results are read-only unless a preregistration explicitly authorizes a new file. Never delete or rewrite historical result artifacts merely to reduce file count; consolidate documentation, not evidence.
- When a prerequisite is missing, ambiguous, or not reproducible, explain the blocker in plain language and stop before execution. Do not substitute similarly named inputs, infer provenance, or continue past a registered gate.
- Keep gate decisions append-only and distinguish stopped, invalid, waived, skipped, and executed states. Never convert a stopped or invalid historical record into a pass.
- For any process expected to run longer than one minute, provide a visible progress indicator or progress bar that reports meaningful progress and remains usable in non-interactive logs.
