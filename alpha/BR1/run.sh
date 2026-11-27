#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
exec /home/hledirach/Documents/J2/.venv/bin/python alpha/BR1/run_br1.py "$@"
