#!/usr/bin/env bash
# Check that each third party clone's HEAD equals the commit recorded in
# third_party/PINS.tsv. With --remote it also checks the upstream tag.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
remote="${1:-}"
rc=0
while IFS=$'\t' read -r name dir url tag commit; do
  case "$name" in \#*|"") continue ;; esac
  head="$(git -C "$ROOT/third_party/$dir" rev-parse HEAD 2>/dev/null || echo missing)"
  if [ "$head" = "$commit" ]; then echo "PASS pin $name $tag local HEAD $head"; else echo "FAIL pin $name $tag local HEAD $head expected $commit"; rc=1; fi
  if [ "$remote" = "--remote" ]; then
    up="$(git ls-remote --tags "$url" "refs/tags/$tag^{}" | cut -f1)"
    [ -n "$up" ] || up="$(git ls-remote --tags "$url" "refs/tags/$tag" | cut -f1)"
    if [ "$up" = "$commit" ]; then echo "PASS pin $name $tag upstream tag $up"; else echo "FAIL pin $name $tag upstream tag $up expected $commit"; rc=1; fi
  fi
done < "$ROOT/third_party/PINS.tsv"
exit $rc
