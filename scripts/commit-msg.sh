#!/usr/bin/env bash
# Commit message check. The owner's rule: no AI co-author or session lines,
# and the prose style rule (no em dash, en dash or semicolon).
# This formatting check does not establish authorship. See the README AI use statement.
set -uo pipefail
msg="$(grep -v '^#' "$1")"
rc=0
if printf '%s\n' "$msg" | grep -i -E '^(co-authored-by|claude-session|generated with)' >/dev/null; then
  echo "FAIL commit message carries a co-author or session line"; rc=1
fi
if printf '%s\n' "$msg" | python3 -I -c 'import sys; t = sys.stdin.read(); sys.exit(1 if (chr(0x2014) in t or chr(0x2013) in t or ";" in t) else 0)'; then :; else
  echo "FAIL commit message breaks the prose style rule"; rc=1
fi
exit "$rc"
