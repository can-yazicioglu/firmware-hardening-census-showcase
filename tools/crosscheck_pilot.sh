#!/usr/bin/env bash
# Second, independent method for three pilot quantities (rule: double check
# every number). Counts with grep and awk only, then compares with the counts
# produced by the Python parser. Prints one line per quantity and exits
# non-zero on any mismatch.
set -euo pipefail
if [ "$(id -u)" -eq 0 ]; then echo "refusing to run as root. Use scripts/as_census.sh" >&2; exit 2; fi
D="${1:?pilot dir}"
SRC="$(cd "$(dirname "$0")/../src" && pwd)"

py_counts="$(python3 -I - "$D" "$SRC" <<'EOF'
import json
import os
import sys

d, src = sys.argv[1], sys.argv[2]
sys.path.insert(0, src)
from kcfg import parse

tls, sp, sb = set(), set(), 0
with open(os.path.join(d, "repos.jsonl")) as fh:
    repos = [json.loads(line) for line in fh if line.strip()]
for r in repos:
    if not r["ok"] or r["is_framework_root"]:
        continue
    for f in r["files"]:
        v, _ = parse(os.path.join(d, "files", f["local"]))
        if v.get("ESP_TLS_SKIP_SERVER_CERT_VERIFY") == "y":
            tls.add(r["repo"])
        if any(v.get(k) == "y" for k in ("COMPILER_STACK_CHECK_MODE_NORM", "COMPILER_STACK_CHECK_MODE_STRONG",
                                         "COMPILER_STACK_CHECK_MODE_ALL", "STACK_CHECK_NORM", "STACK_CHECK_STRONG", "STACK_CHECK_ALL")):
            sp.add(r["repo"])
        if v.get("SECURE_BOOT") == "y" or v.get("SECURE_BOOT_ENABLED") == "y":
            sb += 1
print(len(tls), len(sp), sb)
EOF
)"
read -r py_tls py_sp py_sb <<<"$py_counts"

# grep counts the last assignment per file to mirror "last line wins"
last_is_y() { # $1 = extended regex for the symbol name
  local n=0 f
  while IFS= read -r -d '' f; do
    if [ "$(grep -a -E "^[[:space:]]*CONFIG_($1)[[:space:]]*=" "$f" | tail -n 1 | tr -d '[:space:]\r' | sed 's/^.*=//')" = "y" ]; then
      n=$((n + 1)); printf '%s\n' "$f"
    fi
  done < <(find "$D/files" -type f -print0)
}
g_tls="$(last_is_y 'ESP_TLS_SKIP_SERVER_CERT_VERIFY' | awk -F/ '{print $(NF-1)}' | sort -u | wc -l)"
g_sp="$( { last_is_y 'COMPILER_STACK_CHECK_MODE_NORM'; last_is_y 'COMPILER_STACK_CHECK_MODE_STRONG'; last_is_y 'COMPILER_STACK_CHECK_MODE_ALL'; last_is_y 'STACK_CHECK_NORM'; last_is_y 'STACK_CHECK_STRONG'; last_is_y 'STACK_CHECK_ALL'; } | awk -F/ '{print $(NF-1)}' | sort -u | wc -l)"
g_sb="$( { last_is_y 'SECURE_BOOT'; last_is_y 'SECURE_BOOT_ENABLED'; } | sort -u | wc -l)"

rc=0
cmp() { if [ "$2" = "$3" ]; then echo "PASS $1 parser=$2 grep=$3"; else echo "FAIL $1 parser=$2 grep=$3"; rc=1; fi; }
cmp "repos with TLS server verification skipped" "$py_tls" "$g_tls"
cmp "repos with stack protector on" "$py_sp" "$g_sp"
cmp "files with secure boot on" "$py_sb" "$g_sb"
exit $rc
