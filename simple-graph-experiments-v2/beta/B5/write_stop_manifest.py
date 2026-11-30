#!/usr/bin/env python3
from __future__ import annotations
import hashlib
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE / "candidate_inputs"
out = HERE / "stop_manifest_20261130.sha256"
rows = []
for path in sorted(p for p in ROOT.rglob("*") if p.is_file()):
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    rows.append(f"{digest}  {path.relative_to(HERE)}")
out.write_text("\n".join(rows) + "\n", encoding="utf-8")
print(f"manifest={out} files={len(rows)}")
