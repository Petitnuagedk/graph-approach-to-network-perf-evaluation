#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
exec /home/hledirach/Documents/J2/.venv/bin/python tango2/run_t0.py
