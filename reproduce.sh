#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
python -u run_all.py | tee results/run_log.txt
python -m pytest tests | tee results/pytest_log.txt
python -c "from run_all import write_manifest; write_manifest()"
