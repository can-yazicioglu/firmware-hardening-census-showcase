#!/usr/bin/env bash
# Build the reference set of the copy rule (method part A, section 5): the blob hash of every file
# in every release tag of an upstream reference repository. Only commits and trees are fetched.
# No file content is downloaded and nothing is checked out or run.
# usage: upstream_blobs.sh <name> <url> <tag_regex>
# output: data/upstream/<name>.tags.tsv (tag, commit) and data/upstream/<name>.blobs.txt (sorted hashes)
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
if [ "$(id -u)" -eq 0 ]; then exec "$ROOT/scripts/as_census.sh" "$0" "$@"; fi
name="$1"; url="$2"; regex="$3"
dest="$ROOT/data/upstream"; repo="$dest/$name.git"
mkdir -p "$dest"
G=(git -c core.hooksPath=/dev/null -c protocol.file.allow=never -c gc.auto=0)
[ -d "$repo" ] || "${G[@]}" init -q --bare "$repo"
"${G[@]}" -C "$repo" remote get-url origin >/dev/null 2>&1 || "${G[@]}" -C "$repo" remote add origin "$url"
"${G[@]}" -C "$repo" config remote.origin.promisor true
"${G[@]}" -C "$repo" config remote.origin.partialclonefilter blob:none
"${G[@]}" -C "$repo" ls-remote --tags origin | awk '{print $2}' | grep -v '\^{}$' | sed 's#^refs/tags/##' | grep -E "$regex" | sort -V > "$dest/$name.wanted"
total="$(wc -l < "$dest/$name.wanted")"
echo "$name: $total tags match"
while :; do
  batch=()
  while read -r t; do
    "${G[@]}" -C "$repo" rev-parse -q --verify "refs/tags/$t^{commit}" >/dev/null 2>&1 || batch+=("+refs/tags/$t:refs/tags/$t")
    [ "${#batch[@]}" -ge 15 ] && break
  done < "$dest/$name.wanted"
  [ "${#batch[@]}" -gt 0 ] || break
  "${G[@]}" -C "$repo" fetch -q --depth 1 --filter=blob:none --no-tags origin "${batch[@]}" || { echo "$name: a fetch failed, stopping"; exit 1; }
  echo "$name: $("${G[@]}" -C "$repo" tag | wc -l) of $total tags fetched"
done
: > "$dest/$name.tags.tsv"
while read -r t; do
  printf '%s\t%s\n' "$t" "$("${G[@]}" -C "$repo" rev-parse "refs/tags/$t^{commit}")" >> "$dest/$name.tags.tsv"
  GIT_NO_LAZY_FETCH=1 "${G[@]}" -C "$repo" ls-tree -r "refs/tags/$t" | awk '$2 == "blob" {print $3}'
done < "$dest/$name.wanted" | sort -u > "$dest/$name.blobs.txt"
echo "$name: tags $(wc -l < "$dest/$name.tags.tsv"), distinct blob hashes $(wc -l < "$dest/$name.blobs.txt")"
