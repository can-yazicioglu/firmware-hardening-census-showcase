#!/usr/bin/env bash
# Fetch only the configuration definition files of framework releases:
# Kconfig files, sdkconfig rename tables, the security documentation and the
# Zephyr hardening database. Nothing is checked out or executed.
# usage: fetch_kconfig_history.sh <name> <url> <path_regex> <tag>...
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
if [ "$(id -u)" -eq 0 ]; then exec "$ROOT/scripts/as_census.sh" "$0" "$@"; fi
name="$1"; url="$2"; regex="$3"; shift 3
dest="$ROOT/data/kconfig-history/$name"
mkdir -p "$dest"
G=(git -c core.hooksPath=/dev/null -c protocol.file.allow=never -c gc.auto=0)
repo="$dest/.repo"
[ -d "$repo" ] || "${G[@]}" init -q --bare "$repo"
"${G[@]}" -C "$repo" remote get-url origin >/dev/null 2>&1 || "${G[@]}" -C "$repo" remote add origin "$url"
"${G[@]}" -C "$repo" config remote.origin.promisor true
"${G[@]}" -C "$repo" config remote.origin.partialclonefilter blob:none
for tag in "$@"; do
  out="$dest/$tag"
  if [ -f "$out/.done" ]; then echo "present $name $tag"; continue; fi
  "${G[@]}" -C "$repo" fetch -q --depth 1 --filter=blob:none --no-tags origin "refs/tags/$tag:refs/tags/$tag" || { echo "FAIL fetch $name $tag"; continue; }
  commit="$("${G[@]}" -C "$repo" rev-parse "$tag^{commit}")"
  "${G[@]}" -C "$repo" ls-tree -r "$tag" | awk -F'\t' -v re="$regex" '$2 ~ re {split($1, a, " "); if (a[1] != "120000" && a[2] == "blob") print a[3] "\t" $2}' > "$dest/$tag.list"
  cut -f1 "$dest/$tag.list" | sort -u | "${G[@]}" -c fetch.negotiationAlgorithm=noop -C "$repo" fetch -q origin --no-tags --no-write-fetch-head --recurse-submodules=no --filter=blob:none --stdin
  mkdir -p "$out"
  n=0
  while IFS=$'\t' read -r sha path; do
    mkdir -p "$out/$(dirname "$path")"
    GIT_NO_LAZY_FETCH=1 "${G[@]}" -C "$repo" cat-file blob "$sha" > "$out/$path" 2>/dev/null && n=$((n + 1))
  done < "$dest/$tag.list"
  echo "$commit" > "$out/.done"
  echo "fetched $name $tag commit $commit files $n"
done
