#!/usr/bin/env bash
# Fetch the configuration definition files of every scanned framework release
# with tools/fetch_kconfig_history.sh: Kconfig files, rename tables, security
# documents and the Zephyr hardening database. Nothing is checked out or run.
# The path patterns and tags below reproduce the stored lists of the original
# run exactly (checked with --verify, which reads the trees already fetched).
# usage: fetch_history.sh [--verify]
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT" || exit 2
if [ "$(id -u)" -eq 0 ]; then exec scripts/as_census.sh "$0" "$@"; fi
ESP_TAGS=(v2.0 v2.1.1 v3.0.9 v3.1.7 v3.2.5 v3.3.6 v4.0.4 v4.1.4 v4.2.5 v4.3.7 v4.4.8 v5.0.9 v5.1.7 v5.2.8 v5.3.6 v5.4.5 v5.5.6 v6.0.3 v6.1.1)
ZEPHYR_TAGS=(v1.14.3 v2.0.0 v2.1.0 v2.2.1 v2.3.0 v2.4.0 v2.5.0 v2.6.0 v2.7.6 v3.0.0 v3.1.0 v3.2.0 v3.3.0 v3.4.0 v3.5.0 v3.6.0 v3.7.2
  v4.0.0 v4.1.0 v4.2.2 v4.3.2 v4.4.2 v4.5.0)
ESP_RE='(^|/)(Kconfig[^/]*|sdkconfig\.rename[^/]*)$|^docs/en/security/[^/]*\.rst$'
ESP_DOCS_RE='^docs/en/security/'
ZEPHYR_RE='(^|/)Kconfig[^/]*$|^VERSION$|^doc/security/.*\.rst$|^scripts/kconfig/(hardened\.csv|hardenconfig\.py)$'
ZEPHYR_YAML_RE='(^|/)hardening\.yaml$|^scripts/kconfig/hardenconfig\.py$|^doc/security/hardening-tool\.rst$'
NAMES=(esp-idf esp-idf-security-docs zephyr zephyr-hardening-yaml)
URLS=(https://github.com/espressif/esp-idf.git https://github.com/espressif/esp-idf
  https://github.com/zephyrproject-rtos/zephyr https://github.com/zephyrproject-rtos/zephyr)
PATTERNS=("$ESP_RE" "$ESP_DOCS_RE" "$ZEPHYR_RE" "$ZEPHYR_YAML_RE")
TAGS=("${ESP_TAGS[*]}" "v5.5.6 v6.0.3 v6.1.1" "${ZEPHYR_TAGS[*]}" "v4.5.0")
if [ "${1:-}" = "--verify" ]; then
  bad=0; n=0
  for i in "${!NAMES[@]}"; do
    name="${NAMES[$i]}"; re="${PATTERNS[$i]}"
    repo="data/kconfig-history/$name/.repo"
    for tag in ${TAGS[$i]}; do
      git -C "$repo" ls-tree -r "$tag" | awk -F'\t' -v re="$re" '$2 ~ re {split($1, a, " "); if (a[1] != "120000" && a[2] == "blob") print a[3] "\t" $2}' \
        | cmp -s - "data/kconfig-history/$name/$tag.list" || { echo "list differs: $name $tag"; bad=$((bad + 1)); }
      n=$((n + 1))
    done
  done
  echo "$([ "$bad" -eq 0 ] && echo PASS || echo FAIL) history patterns reproduce $((n - bad)) of $n stored lists"
  [ "$bad" -eq 0 ]; exit
fi
for i in "${!NAMES[@]}"; do
  # shellcheck disable=SC2086  # the tags are separate words on purpose
  tools/fetch_kconfig_history.sh "${NAMES[$i]}" "${URLS[$i]}" "${PATTERNS[$i]}" ${TAGS[$i]}
done
