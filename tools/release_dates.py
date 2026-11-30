"""Write the first release date of every scanned ESP-IDF release line.

usage: release_dates.py <upstream_bare_repo> <baselines_summary.json> <out.json>

The date is the commit date of the first tag of the line (vX.Y, or vX.Y.0).
It is read from the local copy of the upstream repository built by
tools/upstream_blobs.sh. Used by the rule that assigns a release line to a
project with no stated version (method part B, section 4).
"""
import json
import subprocess
import sys


def main():
    repo, summary_path, out_path = sys.argv[1:4]
    with open(summary_path) as f:
        tags = sorted(json.load(f), key=lambda t: [int(x) for x in t.lstrip("v").split(".")])
    out = {}
    for tag in tags:
        line = ".".join(tag.lstrip("v").split(".")[:2])
        for first in (f"v{line}", f"v{line}.0"):
            r = subprocess.run(["git", "-C", repo, "log", "-1", "--format=%cI", f"refs/tags/{first}"], capture_output=True, text=True, check=False)
            if r.returncode == 0 and r.stdout.strip():
                out[line] = {"scanned_tag": tag, "first_tag": first, "first_release": r.stdout.strip()}
                break
        else:
            sys.exit(f"no first tag found for line {line}")
    with open(out_path, "w") as f:
        json.dump(out, f, indent=1)
    print(f"release lines {len(out)}: " + ", ".join(f"{k} {v['first_release'][:10]}" for k, v in out.items()))


if __name__ == "__main__":
    main()
