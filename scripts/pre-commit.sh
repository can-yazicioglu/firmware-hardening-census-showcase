#!/usr/bin/env bash
# Fast checks before every commit: prose style, linters on staged files, a
# size limit per file and a secrets scan. Install with scripts/install_hooks.sh.
set -uo pipefail
ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT" || exit 2
rc=0
mapfile -t staged < <(git diff --cached --name-only --diff-filter=ACMR)
[ "${#staged[@]}" -gt 0 ] || exit 0

scripts/check_prose.sh >/dev/null || { scripts/check_prose.sh | tail -n 5; rc=1; }

py=(); sh=()
for f in "${staged[@]}"; do
  case "$f" in
    *.py) py+=("$f") ;;
    *.sh) sh+=("$f") ;;
  esac
  if [ -f "$f" ] && [ "$(stat -c %s "$f")" -gt 5000000 ]; then echo "FAIL size limit (5 MB): $f"; rc=1; fi
done
if [ "${#py[@]}" -gt 0 ]; then python3 -m ruff check "${py[@]}" || rc=1; fi
if [ "${#sh[@]}" -gt 0 ]; then shellcheck "${sh[@]}" || rc=1; fi

# secrets scan on the staged content. Files named in scripts/secrets-allowlist.txt are skipped, each for a stated reason.
pattern='BEGIN [A-Z ]*PRIVATE KEY|ghp_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{20,}|AKIA[0-9A-Z]{16}|xox[baprs]-[A-Za-z0-9-]{10,}|(password|passwd|secret|token)[[:space:]]*[:=][[:space:]]*["'"'"'][^"'"'"']{8,}["'"'"']'
for f in "${staged[@]}"; do
  grep -qxF "$f" scripts/secrets-allowlist.txt && continue
  if git show ":$f" 2>/dev/null | grep -a -n -i -E "$pattern" >/dev/null; then echo "FAIL possible secret in $f"; rc=1; fi
done

# commit authorship must follow the owner's rule
want_name="$(cat "$ROOT/.git/owner-name" 2>/dev/null || true)"
if [ -n "$want_name" ] && [ "$(git config user.name)" != "$want_name" ]; then echo "FAIL git identity is not the owner's"; rc=1; fi

[ "$rc" -eq 0 ] || echo "pre-commit: checks failed, commit stopped"
exit "$rc"
