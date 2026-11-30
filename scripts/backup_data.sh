#!/usr/bin/env bash
# The default backup path is an environment setting, not an authorship declaration.
# Back up the private working data to the branch "data" of the private repository.
# The branch only ever grows: finished chunks are never rewritten, so no history is rewritten.
#   enum      enumeration hits (in closed chunks of 200 result pages), leaves and state
#   records   repository records, facts and the relist log
#   blobs     redacted configuration blobs and tree listings, in archives of new files only
#   sizes     sizes of the matching files of the second frame's sample (design weights of the coverage estimate)
# usage: backup_data.sh [enum] [records] [blobs] [sizes]   (default: enum records)
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SRC="$ROOT/data/census"
BK="${CENSUS_BACKUP_DIR:-/home/claude/census-data-backup}"
url="$(git -C "$ROOT" remote get-url origin)"
name="$(git -C "$ROOT" config user.name)"; mail="$(git -C "$ROOT" config user.email)"
G=(git -C "$BK" -c "user.name=$name" -c "user.email=$mail")
if [ ! -d "$BK/.git" ]; then
  if git ls-remote --exit-code --heads "$url" data >/dev/null 2>&1; then
    git clone -q --branch data --single-branch "$url" "$BK" || exit 1
  else
    git init -q -b data "$BK" && git -C "$BK" remote add origin "$url" || exit 1
    printf '%s\n' "# Private working data" "" "Backup of the enumeration and collection data of the firmware hardening census. Private. Not for publication." > "$BK/README.md"
  fi
fi
what="${*:-enum records}"
for w in $what; do
  case "$w" in
    enum)
      for d in "$SRC"/enum/*/; do
        q="$(basename "$d")"; mkdir -p "$BK/enum/$q"
        cp "$d/state.json" "$d/leaves.jsonl" "$BK/enum/$q/" 2>/dev/null
        total="$(wc -l < "$d/hits.jsonl")"; i=0
        while [ $(( (i + 1) * 200 )) -le "$total" ]; do
          f="$BK/enum/$q/hits-$(printf '%05d' "$i").jsonl.gz"
          [ -f "$f" ] || sed -n "$(( i * 200 + 1 )),$(( (i + 1) * 200 ))p" "$d/hits.jsonl" | gzip -9n > "$f"
          i=$((i + 1))
        done
        sed -n "$(( i * 200 + 1 )),\$p" "$d/hits.jsonl" | gzip -9n > "$BK/enum/$q/hits-tail.jsonl.gz"
      done ;;
    records)
      mkdir -p "$BK/records"
      for f in "$SRC"/repos/part-*.jsonl "$SRC/facts.jsonl" "$SRC/relist-failed.jsonl"; do
        [ -f "$f" ] && gzip -9nc "$f" > "$BK/records/$(basename "$f").gz"
      done ;;
    blobs)
      mkdir -p "$BK/blobs"
      touch "$BK/blobs/packed.list"
      ( cd "$SRC" && find blobs trees -type f ! -name '*.tmp' | sort ) > "$BK/blobs/.all"
      comm -23 "$BK/blobs/.all" <(sort "$BK/blobs/packed.list") > "$BK/blobs/.new"
      n="$(wc -l < "$BK/blobs/.new")"
      if [ "$n" -gt 0 ]; then
        # parts of at most 80 MB of input each, so that no archive reaches the 100 MB file limit of the host
        ( cd "$SRC" && tr '\n' '\0' < "$BK/blobs/.new" | xargs -0 stat -c '%s %n' ) \
          | awk -v dir="$BK/blobs" '{ if (size + $1 > 80000000 && size > 0) { part++; size = 0 }
                                      size += $1; sub(/^[0-9]+ /, ""); print > sprintf("%s/.part-%03d", dir, part) }'
        stamp="$(date -u +%Y%m%dT%H%M%S)"
        for p in "$BK"/blobs/.part-*; do
          tar -C "$SRC" -cf - -T "$p" | gzip -9n > "$BK/blobs/files-$stamp-$(basename "$p" | cut -d- -f2).tar.gz" || exit 1
          cat "$p" >> "$BK/blobs/packed.list"; rm -f "$p"
        done
      fi
      rm -f "$BK/blobs/.all" "$BK/blobs/.new"
      echo "blobs: $n new files packed" ;;
    sizes)
      # sizes of the matching files of the second frame's sample (tools/fetch_sizes.py), for the design weights
      mkdir -p "$BK/sizes"
      for f in "$SRC"/sizes/*.jsonl; do
        [ -f "$f" ] && gzip -9nc "$f" > "$BK/sizes/$(basename "$f").gz"
      done ;;
    *) echo "unknown part $w"; exit 2 ;;
  esac
done
big="$(find "$BK" -path "$BK/.git" -prune -o -type f -size +95M -print | head -3)"
[ -z "$big" ] || { echo "file above 95 MB, not pushed: $big"; exit 1; }
"${G[@]}" add -A && { "${G[@]}" diff --cached --quiet || "${G[@]}" commit -q -m "Data backup $(date -u +%Y-%m-%dT%H:%MZ)"; }
"${G[@]}" push -q origin data && echo "backup pushed: $("${G[@]}" rev-parse --short HEAD), $(du -sh "$BK" --exclude=.git | cut -f1)"
