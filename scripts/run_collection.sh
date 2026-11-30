#!/usr/bin/env bash
# Collect candidate repositories until the time budget ends. Resumable.
# usage: run_collection.sh SECONDS WORKERS
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT" || exit 2
if [ "$(id -u)" -eq 0 ]; then exec scripts/as_census.sh "$0" "$@"; fi
mkdir -p data/census out
python3 -I -u src/fetch.py data/census "${1:-6600}" "${2:-8}" >> out/collect.log 2>&1
echo "run_collection: stopped"
