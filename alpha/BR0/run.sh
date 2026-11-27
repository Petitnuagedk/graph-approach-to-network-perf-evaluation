#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
exec /home/hledirach/Documents/J2/.venv/bin/python alpha/BR0/run_br0.py "$@"
