#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
exec /home/hledirach/Documents/J2/.venv/bin/python alpha/BR2/run_br2.py "$@"
