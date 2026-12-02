#!/usr/bin/env bash
# run_analysis.sh draft|final [--from STEP]
# Runs the whole analysis on the collected data, in order, with no manual step:
# stage 1 (populations), coverage, stage 2 (effective configuration), stage 2
# again one release line older (sensitivity analysis of part B section 10), the
# Zephyr stage, stage 3 (estimates and tests), the second method, the
# exploratory board file check, the exploratory breakdowns of the validation, the
# exploratory check of the defaults files that build files name, the exploratory
# comparison of the repositories that the first frame missed, the resolver selftest
# summary and the report.
# "draft" writes results_partial.json and out/report_partial, for drafting while
# the collection still runs. "final" writes results.json and out/report and may
# only be run after gate 2 has passed. --from STEP resumes at that step and keeps
# the outputs of the earlier steps. Refuses to run as root.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
if [ "$(id -u)" -eq 0 ]; then exec scripts/as_census.sh "$0" "$@"; fi
mode="${1:?usage: run_analysis.sh draft|final [--from STEP]}"
from=""; [ "${2:-}" = "--from" ] && from="${3:?step name}"
case "$mode" in
  draft) results=results_partial.json; report=out/report_partial ;;
  final) results=results.json; report=out/report ;;
  *) echo "usage: run_analysis.sh draft|final"; exit 2 ;;
esac
VENV=/opt/census-venv/bin/python
A=out/analysis
CAT=out/catalogue/esp-idf.resolved.json
mkdir -p "$A" out/logs
t0=$(date +%s)
step() { # step "name" command...
  local name="$1"; shift
  if [ -n "$from" ]; then
    [ "$name" = "$from" ] || { echo "step $name skipped (resuming at $from)"; return 0; }
    from=""
  fi
  local s; s=$(date +%s)
  "$@" > "out/logs/analysis_${name}.log" 2>&1 || { echo "step $name failed, see out/logs/analysis_${name}.log"; tail -n 5 "out/logs/analysis_${name}.log"; exit 1; }
  echo "step $name done in $(( $(date +%s) - s )) s: $(tail -n 1 "out/logs/analysis_${name}.log" | cut -c1-160)"
}
step stage1 python3 -I src/tables.py data/census data/upstream "$A"
# sizes of the matching files of the second frame's sample (network, resumable: repositories already done are skipped)
step sizes python3 -I tools/fetch_sizes.py data/census "$A" 10
step coverage python3 -I src/coverage.py data/census "$A" data/upstream
# stage 2 runs with the framework's own configuration library, which lives in the resolver environment
# (docs/environment.md). A fresh workspace has it only there (found on 2026-12-01).
step stage2 "$VENV" -I src/effective.py data/census "$A" data/kconfig-history/esp-idf out/baselines/esp-idf "$CAT" out/catalogue/esp-idf.renames.json
step stage2_shifted env EFFECTIVE_LINE_SHIFT=1 EFFECTIVE_SUFFIX=_shifted \
  "$VENV" -I src/effective.py data/census "$A" data/kconfig-history/esp-idf out/baselines/esp-idf "$CAT" out/catalogue/esp-idf.renames.json
step zephyr python3 -I src/zephyr_explicit.py data/census "$A" catalogue/zephyr.json
step resolver_selftest env RESOLVER_SELFTEST_SUMMARY="$A/resolver_selftest.json" \
  "$VENV" -I tools/selftest_resolver.py data/kconfig-history/esp-idf out/baselines/esp-idf
old_tools() { # the resolver against older generators: each release's own (3.1 to 5.0), esp-idf-kconfig 1.5.0 and 2.5.4 (from 5.1)
  local H=data/kconfig-history/esp-idf S=out/baselines/esp-idf/summary.json O="${OLD_TOOLS_DIR:-/home/census}"   # see scripts/setup_old_tools.sh
  "$VENV" -I tools/validate_old_tools.py "$H" "$S" "$O/oldtools-venv/bin/python" "$A/old_tools_release.json"
  "$VENV" -I tools/validate_old_tools.py "$H" "$S" "$O/kconfig-1.5.0/bin/python" "$A/old_tools_kconfig1.json" modern
  "$VENV" -I tools/validate_old_tools.py "$H" "$S" "$O/kconfig-2.5.4/bin/python" "$A/old_tools_kconfig2.json" modern
  "$VENV" -I tools/validate_old_tools.py combine "$A/old_tools.json" release="$A/old_tools_release.json" \
    kconfig1="$A/old_tools_kconfig1.json" kconfig2="$A/old_tools_kconfig2.json"
}
step old_tools old_tools
step stage3 python3 -I src/estimate.py "$A" "$CAT" out/baselines/esp-idf "$results"
step second_method python3 -I tools/second_method_counts.py data/census "$A" "$A/second_method.json"
# the board file check imports stage 2, and the frame gap check runs it, so both need the resolver environment (found on
# 2026-12-02 in a fresh workspace, where only that environment holds the framework's configuration library)
step board_files "$VENV" -I tools/explore_board_files.py data/census "$A" "$CAT" "$A/explore_board_files.json"
step rater_items python3 -I tools/explore_rater_items.py data/census "$A/explore_rater_items.json"
# exploratory breakdowns of the validation (added 2026-12-01 after a pre-submission review)
step validation_breakdown python3 -I tools/explore_validation.py "$A/esp_items.jsonl" "$A/$results" catalogue/esp-idf.json \
  "$A/explore_rater_items.json" "$A/explore_validation.json"
# exploratory: defaults files that ESP-IDF build files name but the stored files cannot show (second revision round, 2026-12-01),
# and the corrected rule for the defaults file of a chip target next to the frozen rule (2026-12-02). The second part runs
# stage 2 with the frozen rule on the projects that hold such a file, so it needs the resolver environment.
step selection_check python3 -I tools/explore_selection.py data/census "$A" "$CAT" "$A/$results" "$A/explore_selection.json" \
  "$VENV" data/kconfig-history/esp-idf out/baselines/esp-idf out/catalogue/esp-idf.renames.json
step frame_gap env CENSUS_RESOLVER_PYTHON="$VENV" python3 -I tools/explore_frame_gap.py data/census "$A" data/kconfig-history/esp-idf out/baselines/esp-idf "$CAT" \
  out/catalogue/esp-idf.renames.json "$A/explore_frame_gap.json"
step report python3 -I src/report.py "$A" "$CAT" out/baselines/esp-idf "$report" "$results"
echo "analysis ($mode) finished in $(( $(date +%s) - t0 )) s: $A/$results, $report"
