#!/usr/bin/env bash
# List again the repositories collected before listings kept blob hashes. Resumable.
# usage: run_relist.sh SECONDS WORKERS
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT" || exit 2
if [ "$(id -u)" -eq 0 ]; then exec scripts/as_census.sh "$0" "$@"; fi
mkdir -p data/census out
python3 -I -u src/relist.py data/census "${1:-6600}" "${2:-8}" >> out/relist.log 2>&1
echo "run_relist: stopped"
