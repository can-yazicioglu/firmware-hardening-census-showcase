#!/usr/bin/env bash
# check_paper.sh <report_dir> <results_name> [--partial]
# Builds the manuscript from the given analysis output and checks it: prose
# style, acronyms, form (abstract length, index terms, LaTeX log, biographies)
# and every worded claim against the data. With --partial the draft carries the
# watermark and claims whose data do not exist yet are skipped. Prints PASS or
# FAIL per check and exits non-zero on any failure.
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT" || exit 2
report="${1:?usage: check_paper.sh <report_dir> <results_name> [--partial]}"
results="${2:?usage: check_paper.sh <report_dir> <results_name> [--partial]}"
partial=()
if [ "${3:-}" = "--partial" ]; then partial=(--partial); fi
fails=0
run() { # run "name" command...
  local name="$1"; shift
  local out
  if out="$("$@" 2>&1)"; then
    echo "PASS $name: $(printf '%s\n' "$out" | tail -n 1 | cut -c1-200)"
  else
    echo "FAIL $name"; printf '%s\n' "$out" | grep -v '^PASS' | tail -n 12; fails=$((fails + 1))
  fi
}
run "manuscript builds" scripts/as_census.sh scripts/build_paper.sh "$report" "${partial[@]}"
run "prose style" scripts/check_prose.sh
run "acronyms defined at first use" python3 -I tools/check_acronyms.py paper
run "form of the manuscript" python3 -I tools/check_paper_form.py paper
run "worded claims hold on the data" python3 -I tools/check_claims.py paper "$report" out/analysis "$results" "${partial[@]}"
echo "paper checks: $([ "$fails" -eq 0 ] && echo PASS || echo FAIL) ($fails failing)"
[ "$fails" -eq 0 ]
