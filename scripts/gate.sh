#!/usr/bin/env bash
# gate.sh N  runs the explicit checks that close phase N. Prints PASS or FAIL
# per check, appends a dated entry to docs/verification-log.md and exits
# non-zero on any failure. Checks are never weakened to make them pass.
# With GATE_PRECHECK=1 the same checks run on work in progress, for a phase
# that runs in parallel with an open earlier one (the analysis code while the
# collection runs). The entry is then marked as a pre-check, which does not
# close the phase.
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT" || exit 2
N="${1:?usage: gate.sh N}"
LOG="docs/verification-log.md"
AS="scripts/as_census.sh"
fails=0
lines=()

check() { # check "name" command...
  local name="$1"; shift
  local out rc
  out="$("$@" 2>&1)"; rc=$?
  local key
  key="$(printf '%s\n' "$out" | tail -n 1 | cut -c1-300)"   # the last output line carries the result
  if [ $rc -eq 0 ]; then
    echo "PASS $name"; lines+=("- PASS $name. Command: \`$*\`. Output: \`$key\`")
  else
    echo "FAIL $name"; printf '%s\n' "$out" | tail -n 8
    lines+=("- FAIL $name. Command: \`$*\`. Output: \`$key\`"); fails=$((fails + 1))
  fi
}

refuses_root() { # the script must exit non-zero when run as root
  if [ "$(id -u)" -ne 0 ]; then echo "not root, check not applicable here"; return 0; fi
  local out rc
  out="$(python3 -I "$1" x x x 2>&1)"; rc=$?
  echo "exit=$rc message=$out"
  [ "$rc" -ne 0 ] && [[ "$out" == *"refusing to run as root"* ]]
}

toolchain_present() {
  python3 --version && git --version && python3 -m ruff --version && shellcheck --version | sed -n 2p \
    && python3 -I -c "import kconfiglib, requests, pandas, scipy, statsmodels"
}

shell_lint() {
  shellcheck scripts/*.sh tools/*.sh
}

final_fingerprint() { # one line: commit, SHA-256 prefixes of the files the paper's numbers come from, headline values
  local f line
  line="commit $(git rev-parse --short=12 HEAD)"
  for f in out/analysis/results.json out/report/numbers.json paper/numbers.tex out/analysis/coverage.json out/analysis/resolver_selftest.json; do
    [ -f "$f" ] || { echo "missing $f"; return 1; }
    line="$line, $(basename "$f") $(sha256sum "$f" | cut -c1-16)"
  done
  line="$line, $(python3 -I -c 'import json; r=json.load(open("out/analysis/results.json")); p=r["population"]; h=r["h1_default_following"]; print("projects", p["projects"], "repositories", p["repositories"], "owners", p["owners"], "H1 median", round(h["median_share_at_default"], 4), "Holm family", r.get("holm_family_size"))')"
  echo "$line"
}

pilot_present() {
  local e z
  e="$(wc -l < data/pilot_esp/repos.jsonl)"; z="$(wc -l < data/pilot_zephyr/repos.jsonl)"
  echo "esp=$e zephyr=$z"
  [ "$e" -eq 350 ] && [ "$z" -eq 350 ]
}

VENV=/opt/census-venv/bin/python

catalogue_checked() {
  "$AS" python3 -I tools/rename_tables.py data/kconfig-history/esp-idf out/catalogue/esp-idf.renames.json \
    && "$AS" python3 -I tools/check_catalogue.py catalogue/esp-idf.json out/catalogue esp-idf out/catalogue/esp-idf.resolved.json out/catalogue/esp-idf.renames.json
}

decision_record_reproduces() { # the committed decision record and summary must come out of the tools again, byte for byte
  local tmp; tmp="$("$AS" mktemp -d)"
  "$AS" python3 -I tools/kconfig_candidates.py out/catalogue esp-idf "$tmp/cand.tsv" \
    && "$AS" python3 -I tools/classify_candidates.py "$tmp/cand.tsv" out/catalogue/esp-idf.resolved.json "$tmp/decisions.tsv" "$tmp/summary.json" \
    && cmp "$tmp/decisions.tsv" catalogue/esp-idf.candidates.tsv && cmp "$tmp/summary.json" catalogue/esp-idf.summary.json
}

zephyr_list_reproduces() {
  local tmp; tmp="$("$AS" mktemp -d)"
  "$AS" python3 -I tools/zephyr_reference.py data/kconfig-history/zephyr data/kconfig-history/zephyr-hardening-yaml out/catalogue "$tmp/zephyr.json" \
    && cmp "$tmp/zephyr.json" catalogue/zephyr.json
}

history_pins() { # every release snapshot records the commit it was read from
  local n=0 d
  for d in data/kconfig-history/esp-idf/v* data/kconfig-history/zephyr/v*; do
    [ -d "$d" ] || continue
    [ "$(wc -c < "$d/.done")" -eq 41 ] || { echo "no commit recorded for $d"; return 1; }
    n=$((n + 1))
  done
  echo "release snapshots with a recorded commit: $n"; [ "$n" -eq 42 ]
}

methods_frozen() { # both method parts carry the frozen mark and were committed
  grep -q "^# Method part A: population and collection (FROZEN" docs/method-collection.md \
    && grep -q "^# Method part B: catalogue, measures and analysis (FROZEN" docs/method-analysis.md \
    && git log --format='%h %cI %s' -1 -- docs/method-analysis.md && [ -z "$(git status --porcelain docs/method-analysis.md docs/method-collection.md catalogue)" ]
}

upstream_sets_complete() { # second method: an independent full clone must not hold a file the reference set lacks
  local n m
  n="$(git -C third_party/esp-idf-v5.5.4 ls-tree -r HEAD | awk '$2=="blob"{print $3}' | sort -u | comm -23 - data/upstream/esp-idf.blobs.txt | wc -l)"
  m="$(git -C third_party/zephyr-v4.3.0 ls-tree -r HEAD | awk '$2=="blob"{print $3}' | sort -u | comm -23 - data/upstream/zephyr.blobs.txt | wc -l)"
  echo "reference set sizes: esp-idf $(wc -l < data/upstream/esp-idf.blobs.txt), zephyr $(wc -l < data/upstream/zephyr.blobs.txt), sdk-nrf $(wc -l < data/upstream/sdk-nrf.blobs.txt), mcuboot $(wc -l < data/upstream/mcuboot.blobs.txt). Files of the pinned clones missing from them: esp-idf $n, zephyr $m"
  [ "$n" -eq 0 ] && [ "$m" -eq 0 ]
}

enumeration_complete() { # all six discovery queries finished with no pending slice
  python3 -I - <<'PY'
import glob, json, os, sys
states = {os.path.basename(os.path.dirname(p)): json.load(open(p)) for p in glob.glob("data/census/enum/*/state.json")}
bad = [q for q in ("E1", "E2", "Z1", "Z2", "E3", "Z3") if q not in states or not states[q].get("finished") or states[q].get("pending")]
print(f"queries {sorted(states)}, not finished {bad}")
sys.exit(1 if bad else 0)
PY
}

collection_complete() { # every candidate repository has a record, and every failure was retried on a later day
  "$AS" python3 -I - <<'PY'
import collections, glob, json, os, sys
sys.path.insert(0, "src")
from fetch import candidates
recs = collections.defaultdict(list)
for p in glob.glob("data/census/repos/part-*.jsonl"):
    for line in open(p):
        try:
            r = json.loads(line)
        except ValueError:
            continue
        recs[r["repo"]].append(r)
cands = candidates("data/census")
missing = [c for c in cands if c not in recs]
failed = [n for n, rs in recs.items() if not any(r["ok"] for r in rs)]
one_day = [n for n in failed if len({r["t"][:10] for r in recs[n]}) < 2]
print(f"candidates {len(cands)}, without record {len(missing)}, failed {len(failed)}, failed without a retry on a later day {len(one_day)}")
sys.exit(1 if missing or one_day else 0)
PY
}

case "$N" in
  0)
    check "toolchain present" toolchain_present
    check "third party pins match local clones and upstream tags" scripts/check_pins.sh --remote
    check "python lint clean" python3 -m ruff check src tools
    check "shell lint clean" shell_lint
    check "prose style" scripts/check_prose.sh
    check "collector refuses root" refuses_root src/collect.py
    check "analysis refuses root" refuses_root src/pilot_analyze.py
    check "parser selftest with planted ground truth" "$AS" python3 -I tools/selftest_parser.py
    check "pilot samples present, 350 repositories each" pilot_present
    check "pilot counts agree between parser and grep" "$AS" tools/crosscheck_pilot.sh data/pilot_esp
    ;;
  1)
    check "python lint clean" python3 -m ruff check src tools
    check "shell lint clean" shell_lint
    check "prose style" scripts/check_prose.sh
    check "release snapshots pinned" history_pins
    check "catalogue: symbols, evidence quotes and renames proven from official files" catalogue_checked
    check "catalogue: decision record reproduces byte for byte" decision_record_reproduces
    check "Zephyr reference list reproduces byte for byte" zephyr_list_reproduces
    check "resolver refuses root" refuses_root src/idfconf.py
    check "resolver selftest: ground truth, negative test, official tool agreement" "$AS" "$VENV" -I tools/selftest_resolver.py data/kconfig-history/esp-idf out/baselines/esp-idf
    check "redaction selftest with planted secrets" "$AS" python3 -I tools/selftest_redact.py
    check "enumerator and collector refuse root" refuses_root src/fetch.py
    check "method parts A and B frozen and committed" methods_frozen
    ;;
  2)
    check "python lint clean" python3 -m ruff check src tools
    check "shell lint clean" shell_lint
    check "prose style" scripts/check_prose.sh
    check "all six discovery queries finished" enumeration_complete
    check "clone retry rule selftest with hand worked cases" "$AS" python3 -I tools/selftest_retry_rule.py
    check "every candidate collected, failures retried on a later day" collection_complete
    check "stored files hold no credential (filter applied again, secret patterns)" "$AS" python3 -I tools/scan_stored_secrets.py data/census
    check "upstream reference sets hold every file of the pinned clones" upstream_sets_complete
    ;;
  3)
    check "python lint clean" python3 -m ruff check src tools
    check "shell lint clean" shell_lint
    check "prose style" scripts/check_prose.sh
    check "upstream reference sets hold every file of the pinned clones" upstream_sets_complete
    check "analysis stages refuse root" refuses_root src/tables.py
    check "resolver selftest: ground truth, negative test, official tool agreement" "$AS" "$VENV" -I tools/selftest_resolver.py data/kconfig-history/esp-idf out/baselines/esp-idf
    check "pipeline selftest with planted ground truth, both frameworks" "$AS" python3 -I tools/selftest_pipeline.py data/kconfig-history/esp-idf \
      out/baselines/esp-idf out/catalogue/esp-idf.resolved.json out/catalogue/esp-idf.renames.json out/analysis/release_dates.json "$VENV" catalogue/zephyr.json
    check "statistics code agrees with reference libraries" "$AS" python3 -I tools/selftest_stats.py
    check "Zephyr file selection selftest: replacement, merge order, negative test" "$AS" python3 -I tools/selftest_zephyr_files.py
    check "validation breakdown selftest: direction of a round trip difference, negative test" "$AS" python3 -I tools/explore_validation.py --selftest catalogue/esp-idf.json
    ;;
  4)
    check "python lint clean" python3 -m ruff check src tools
    check "shell lint clean" shell_lint
    check "paper on the final data: build, prose, acronyms, form, worded claims" scripts/check_paper.sh out/report results.json
    check "README results table matches the paper's numbers (rule 5.4)" python3 -I tools/readme_results.py check README.md paper/numbers.tex
    check "fingerprint of the final data, so every number of the paper traces to this entry (rule 5.4)" final_fingerprint
    ;;
  *)
    echo "no gate defined for phase $N"; exit 2 ;;
esac

verdict="PASS"; [ "$fails" -eq 0 ] || verdict="FAIL"
{
  echo
  if [ "${GATE_PRECHECK:-0}" = 1 ]; then
    echo "## $(TZ=Europe/London date '+%Y-%m-%d %H:%M %Z') gate $N pre-check (work in progress, does not close the phase): $verdict"
  else
    echo "## $(TZ=Europe/London date '+%Y-%m-%d %H:%M %Z') gate $N: $verdict"
  fi
  echo
  echo "Run as \`scripts/gate.sh $N\` at commit \`$(git rev-parse --short HEAD 2>/dev/null || echo 'no commit yet')\`."
  echo
  printf '%s\n' "${lines[@]}"
} >> "$LOG"
echo "gate $N: $verdict ($fails failing)"
[ "$fails" -eq 0 ]
