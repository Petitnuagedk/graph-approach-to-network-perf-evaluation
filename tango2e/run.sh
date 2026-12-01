#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
exec nice -n 19 /home/hledirach/Documents/J2/.venv/bin/python run_e.py
