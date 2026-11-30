#!/usr/bin/env bash
# Rerun every gate passed so far, so a regression is caught at once, and the gates in
# PRECHECK_GATES (default 3) as pre-checks while their phase is still open.
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT" || exit 2
LAST="$(cat docs/last-passed-gate.txt 2>/dev/null || echo -1)"
rc=0
for n in $(seq 0 "$LAST"); do
  scripts/gate.sh "$n" || rc=1
done
[ "$LAST" -ge 0 ] || echo "no gate passed yet"
# gates of phases that run in parallel with an open earlier phase are checked as pre-checks (see gate.sh)
for n in ${PRECHECK_GATES-3}; do
  if [ "$n" -gt "$LAST" ]; then GATE_PRECHECK=1 scripts/gate.sh "$n" || rc=1; fi
done
exit $rc
