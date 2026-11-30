#!/usr/bin/env bash
# Create the three Python environments of the old generator check (tools/validate_old_tools.py):
# the Kconfig library that the release lines 4.3 to 5.0 pin, and the last versions of esp-idf-kconfig 1 and 2.
# Every package is pinned in requirements-old/. usage: setup_old_tools.sh [DIR], default $OLD_TOOLS_DIR or /home/census
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
if [ "$(id -u)" -eq 0 ]; then exec "$ROOT/scripts/as_census.sh" "$0" "$@"; fi
DIR="${1:-${OLD_TOOLS_DIR:-/home/census}}"
for spec in "oldtools-venv release-generators" "kconfig-1.5.0 esp-idf-kconfig-1" "kconfig-2.5.4 esp-idf-kconfig-2"; do
  read -r name req <<< "$spec"
  [ -x "$DIR/$name/bin/python" ] || python3 -m venv "$DIR/$name"
  "$DIR/$name/bin/pip" install -q --disable-pip-version-check -r "$ROOT/requirements-old/$req.txt"
  echo "$name: $("$DIR/$name/bin/pip" freeze --disable-pip-version-check | tr '\n' ' ')"
done
