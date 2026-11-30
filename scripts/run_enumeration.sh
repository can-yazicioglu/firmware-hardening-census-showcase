#!/usr/bin/env bash
# Run the discovery queries of one group in order until the time budget ends.
# Resumable: a finished query is skipped. usage: run_enumeration.sh "E1 E2 E3" SECONDS
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT" || exit 2
if [ "$(id -u)" -eq 0 ]; then exec scripts/as_census.sh "$0" "$@"; fi
queries="${1:?query ids}"
budget="${2:-6600}"
end=$(( $(date +%s) + budget ))
mkdir -p data/census/enum out
for q in $queries; do
  left=$(( end - $(date +%s) ))
  [ "$left" -gt 30 ] || break
  python3 -I -u src/enumerate.py "$q" data/census/enum "$left" >> "out/enum_$q.log" 2>&1
done
echo "run_enumeration: budget used for [$queries]"
