#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
exec /home/hledirach/Documents/J2/.venv/bin/python alpha/BP0/run_bp0.py "$@"
