#!/usr/bin/env bash
# Rebuild every piece of reference data that the analysis reads, in order:
#   1. configuration definition files of every scanned release (network, scripts/fetch_history.sh)
#   2. symbol tables of every release (tools/kconfig_scan.py)
#   3. rename tables and the resolved ESP-IDF catalogue (tools/rename_tables.py, tools/check_catalogue.py)
#   4. the candidate decision record and the Zephyr reference list, compared with the committed files
#   5. default configurations of every release line and chip (tools/build_baselines.py)
#   6. upstream file hash sets of the copy rule, for exactly the tags recorded in reference/upstream/<name>.wanted
#      (network, tools/upstream_blobs.sh)
#   7. first release dates of the lines (tools/release_dates.py, reads the upstream ESP-IDF repository of step 6)
# Steps 1 and 6 need the network and are skipped with --offline. Refuses to run as root.
# usage: build_reference_data.sh [--offline]
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
if [ "$(id -u)" -eq 0 ]; then exec scripts/as_census.sh "$0" "$@"; fi
offline=0; [ "${1:-}" = "--offline" ] && offline=1
VENV=/opt/census-venv/bin/python
H=data/kconfig-history
mkdir -p out/catalogue out/baselines out/analysis
[ "$offline" -eq 1 ] || scripts/fetch_history.sh
for d in "$H"/esp-idf/v* "$H"/zephyr/v*; do
  [ -d "$d" ] || continue
  name="$(basename "$(dirname "$d")")"; tag="$(basename "$d")"
  python3 -I tools/kconfig_scan.py "$d" "out/catalogue/$name-$tag.symbols.jsonl" > /dev/null
done
echo "symbol tables written"
python3 -I tools/rename_tables.py "$H/esp-idf" out/catalogue/esp-idf.renames.json
python3 -I tools/check_catalogue.py catalogue/esp-idf.json out/catalogue esp-idf out/catalogue/esp-idf.resolved.json out/catalogue/esp-idf.renames.json
tmp="$(mktemp -d)"
python3 -I tools/kconfig_candidates.py out/catalogue esp-idf "$tmp/cand.tsv"
python3 -I tools/classify_candidates.py "$tmp/cand.tsv" out/catalogue/esp-idf.resolved.json "$tmp/decisions.tsv" "$tmp/summary.json"
cmp "$tmp/decisions.tsv" catalogue/esp-idf.candidates.tsv && cmp "$tmp/summary.json" catalogue/esp-idf.summary.json
echo "decision record reproduces the committed one"
python3 -I tools/zephyr_reference.py "$H/zephyr" "$H/zephyr-hardening-yaml" out/catalogue "$tmp/zephyr.json"
cmp "$tmp/zephyr.json" catalogue/zephyr.json
echo "Zephyr reference list reproduces the committed one"
"$VENV" -I tools/build_baselines.py "$H/esp-idf" out/baselines/esp-idf
if [ "$offline" -eq 0 ]; then
  for spec in "esp-idf https://github.com/espressif/esp-idf" "zephyr https://github.com/zephyrproject-rtos/zephyr" \
              "sdk-nrf https://github.com/nrfconnect/sdk-nrf" "mcuboot https://github.com/mcu-tools/mcuboot"; do
    read -r name url <<< "$spec"
    # an anchored list of exactly the recorded tags (committed in reference/upstream), so that later releases
    # do not change the reference set, and a check that every tag still points to the recorded commit
    regex="^($(sed 's/[.+]/\\&/g' "reference/upstream/$name.wanted" | paste -sd'|'))\$"
    tools/upstream_blobs.sh "$name" "$url" "$regex"
    cmp "data/upstream/$name.tags.tsv" "reference/upstream/$name.tags.tsv" || { echo "tags of $name differ from the recorded ones"; exit 1; }
  done
fi
# the release dates read the upstream ESP-IDF repository of step 7
python3 -I tools/release_dates.py data/upstream/esp-idf.git out/baselines/esp-idf/summary.json out/analysis/release_dates.json
rm -rf "$tmp"
echo "reference data rebuilt"
