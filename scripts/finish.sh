#!/usr/bin/env bash
# finish.sh  runs the closing steps once all six discovery queries are finished:
#   1. one more collection round, so that every candidate has a record
#   2. gate 2 (collection complete, no credential stored, upstream sets complete)
#   3. the final analysis (scripts/run_analysis.sh final)
#   4. gate 3 again on the final code, and the paper checks of gate 4 on the final data
#   5. the hand check sample for an independent reader (out/hand_check/sheet.csv)
# It stops at the first failing step. Until the reader has filled the hand check sheet, the paper shows a
# placeholder for it, and the form check lists that placeholder with the other open placeholders.
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT" || exit 2
step() { echo "== $1"; shift; "$@" || { echo "stopped at: $*"; exit 1; }; }
passed() { echo "$1" > docs/last-passed-gate.txt; }   # verify_all.sh reruns every gate up to this one
step "collection round" scripts/as_census.sh scripts/run_collection.sh 3000 12
step "gate 2" scripts/gate.sh 2
passed 2
step "final analysis" scripts/run_analysis.sh final
step "gate 3" scripts/gate.sh 3
passed 3
step "hand check sample" scripts/as_census.sh python3 -I tools/hand_check_sample.py draw out/analysis out/hand_check
step "gate 4" scripts/gate.sh 4
passed 4
echo "finished: final results in out/analysis/results.json, paper in paper/main.pdf, hand check sheet in out/hand_check/sheet.csv"
