#!/usr/bin/env bash
# The default backup path is an environment setting, not an authorship declaration.
# One screen status: phase, last passed gate, git state, running jobs, disk
# and memory. Run at the start and end of every session.
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT" || exit 2
echo "project      : firmware hardening census (IEEE Access paper)"
echo "time         : $(TZ=Europe/London date '+%Y-%m-%d %H:%M %Z')"
echo "phase        : $(grep -m1 '^Current phase:' docs/plan.md | sed 's/^Current phase: *//')"
echo "last gate    : $(cat docs/last-passed-gate.txt 2>/dev/null || echo none)"
if git rev-parse --git-dir >/dev/null 2>&1; then
  echo "git branch   : $(git rev-parse --abbrev-ref HEAD 2>/dev/null)"
  echo "last commit  : $(git log -1 --format='%h %s' 2>/dev/null || echo 'no commit yet')"
  echo "uncommitted  : $(git status --porcelain 2>/dev/null | wc -l) file(s)"
  echo "remote       : $(git remote get-url origin 2>/dev/null || echo 'none yet')"
else
  echo "git          : not initialised"
fi
echo "running jobs : $(pgrep -u census -f 'src/(enumerate|fetch|relist|tables|effective|estimate|coverage|report)\.py' 2>/dev/null \
  | xargs -r -I{} ps -o args= -p {} | sed -E 's#.*src/([a-z]+)\.py.*#\1#' | sort | uniq -c | awk '{printf "%s%s x%s", sep, $2, $1; sep=", "}')"
for st in data/census/enum/*/state.json; do
  [ -f "$st" ] || continue
  python3 -I - "$st" <<'PY'
import json, os, sys
d = json.load(open(sys.argv[1]))
q = os.path.basename(os.path.dirname(sys.argv[1]))
print("enumeration  : %s requests %s, pending slices %d, finished %s" % (q, d.get("requests"), len(d.get("pending", [])), d.get("finished") or "no"))
PY
done
echo "collection   : $(tail -n 1 out/collect.log 2>/dev/null | cut -c1-110)"
echo "backup       : $(git -C "${CENSUS_BACKUP_DIR:-/home/claude/census-data-backup}" log -1 --format='%h %cI' 2>/dev/null || echo none)"
echo "disk         : $(df -h "$ROOT" | awk 'NR==2{print $4" free of "$2}')"
echo "memory       : $(free -h | awk 'NR==2{print $7" available of "$2}')"
