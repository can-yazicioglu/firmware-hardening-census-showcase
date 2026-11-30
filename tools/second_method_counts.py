"""Second method for the headline counts of the full stratum (method part B, section 9).

usage: second_method_counts.py <census_dir> <analysis_dir> [out.json]

For every project that the pipeline put in the full stratum, this script opens
the stored full file itself and counts by plain line matching, with its own
patterns and its own lists of symbol names, how many projects have secure boot,
flash encryption and the compiler stack protector on and skip server
certificate verification. It shares no code with src/. The pipeline counts come
from esp_items.jsonl. The two must agree on every project, not only in total. The
list of projects and their stratum come from the pipeline. Exit code 1 on any difference.
"""
import json
import os
import re
import sys

if os.geteuid() == 0:
    sys.exit("refusing to run as root. Use scripts/as_census.sh")

# symbol names written out by hand from the official Kconfig files, old names included
CHECKS = {
    "B1": ("secure boot on", ["SECURE_BOOT", "SECURE_BOOT_ENABLED"]),
    "S1": ("flash encryption on", ["SECURE_FLASH_ENC_ENABLED", "FLASH_ENCRYPTION_ENABLED"]),
    "M1": ("stack protector on", ["COMPILER_STACK_CHECK_MODE_NORM", "COMPILER_STACK_CHECK_MODE_STRONG", "COMPILER_STACK_CHECK_MODE_ALL",
                                  "STACK_CHECK_NORM", "STACK_CHECK_STRONG", "STACK_CHECK_ALL"]),
    "N2": ("server verification skipped", ["ESP_TLS_SKIP_SERVER_CERT_VERIFY"]),
}
PIPELINE_ON = {"B1": {"on"}, "S1": {"on"}, "M1": {"normal", "strong", "all"}, "N2": {"on"}}


def main():
    census, adir = sys.argv[1:3]
    blob_of = {}
    with open(os.path.join(adir, "projects.jsonl")) as f:
        for line in f:
            p = json.loads(line)
            if p["framework"] != "esp":
                continue
            want = (p["dir"] + "/" if p["dir"] else "") + "sdkconfig"
            for path, sha, _kind in p["config_files"]:
                if path == want:
                    blob_of[(p["repo"], p["dir"])] = sha
    grep = dict.fromkeys(CHECKS, 0)
    pipe = dict.fromkeys(CHECKS, 0)
    disagree = dict.fromkeys(CHECKS, 0)      # projects where the two methods differ, so that equal totals cannot hide errors
    n = 0
    pattern = {k: re.compile(r"^CONFIG_(?:" + "|".join(names) + r")=y[ \t\r]*$", re.MULTILINE) for k, (_l, names) in CHECKS.items()}
    with open(os.path.join(adir, "esp_items.jsonl")) as f:
        for line in f:
            r = json.loads(line)
            if r.get("stratum") != "full" or "items" not in r:
                continue
            n += 1
            sha = blob_of[(r["repo"], r["dir"])]
            with open(os.path.join(census, "blobs", sha[:2], sha), encoding="utf-8", errors="replace") as b:
                text = b.read()
            for k in CHECKS:
                g = bool(pattern[k].search(text))
                q = r["items"][k][0] in PIPELINE_ON[k]
                grep[k] += g
                pipe[k] += q
                disagree[k] += g != q
    bad = 0
    for k, (label, _names) in CHECKS.items():
        ok = grep[k] == pipe[k] and disagree[k] == 0
        bad += not ok
        print(f"{'PASS' if ok else 'FAIL'} {label}: line matching {grep[k]}, pipeline {pipe[k]}, projects that differ {disagree[k]}")
    print(f"full stratum projects read: {n}, differences {bad}")
    if len(sys.argv) > 3:
        with open(sys.argv[3], "w") as f:
            json.dump({"projects_read": n, "differences": bad, "line_matching": grep, "pipeline": pipe, "projects_that_differ": disagree,
                       "note": "the project list and the full stratum come from the pipeline, the reading of the files does not"}, f)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
