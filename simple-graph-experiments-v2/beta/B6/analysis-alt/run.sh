#!/bin/sh
set -eu
cd "$(dirname "$0")"
exec /home/hledirach/Documents/J2/.venv/bin/python analyze_alt.py
