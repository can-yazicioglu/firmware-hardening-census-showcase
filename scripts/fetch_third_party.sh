#!/usr/bin/env bash
# Fetch every pinned third party tree listed in third_party/PINS.tsv.
# Trees are cloned shallow at the pinned tag without submodules. Nothing in
# them is executed. Run scripts/check_pins.sh afterwards.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
while IFS=$'\t' read -r name dir url tag commit; do
  case "$name" in \#*|"") continue ;; esac
  dest="$ROOT/third_party/$dir"
  if [ -d "$dest/.git" ]; then
    echo "present: $dir"
    continue
  fi
  echo "cloning $name $tag (expected commit $commit)"
  git -c core.hooksPath=/dev/null clone -q --depth 1 --branch "$tag" --no-recurse-submodules "$url" "$dest"
done < "$ROOT/third_party/PINS.tsv"
