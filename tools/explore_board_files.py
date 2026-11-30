#!/usr/bin/env python3
"""Exploratory check, not part of the frozen method: configuration files named after a board.

usage: explore_board_files.py <census_dir> <analysis_dir> <resolved_catalogue.json> <out.json>

The frozen method (part B, section 4) uses the file sdkconfig as the full file and
counts every other file whose name starts with sdkconfig without using it. Build
tools such as PlatformIO keep the full configuration of a project in a file named
after the board environment, for example sdkconfig.esp32dev. This script measures
how much that rule could matter. For every included project it looks for such
files (names other than sdkconfig, sdkconfig.old, sdkconfig.ci*, sdkconfig.defaults*
and sdkconfig.h) that carry the header of a full file or at least 400 assignments,
evaluates the tier 1 items on them as the pipeline evaluates a full file, and
compares the result with the state the pipeline gave the project. It writes counts
only. The result is reported as an exploratory check in the threats to validity.
"""
import collections
import json
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "src"))

import catalogue  # noqa: E402  (our own module in src)
import kcfg  # noqa: E402
from effective import FULL_MIN_LINES, HEADER_FULL, HEADER_VERSION, read_blob  # noqa: E402

if os.geteuid() == 0:
    sys.exit("refusing to run as root. Use scripts/as_census.sh")


def board_file(name):
    if "/" in name or not name.startswith("sdkconfig.") or name.endswith((".old", ".h")):
        return False
    return not name.startswith(("sdkconfig.ci", "sdkconfig.defaults"))


def main():
    census, adir, cat_path, out_path = sys.argv[1:5]
    cat = catalogue.load(cat_path)
    tier1 = [it["id"] for it in cat["items"] if it["tier"] == 1]
    names = {}
    with open(os.path.join(adir, "projects.jsonl")) as f:
        for line in f:
            p = json.loads(line)
            if p["framework"] != "esp" or p["status"] != "included":
                continue
            prefix = (p["dir"] + "/") if p["dir"] else ""
            files = [(path[len(prefix):], sha) for path, sha, _k in p["config_files"]]
            files = [(n, sha) for n, sha in files if board_file(n)]
            if files:
                names[(p["repo"], p["dir"])] = files
    counts = collections.Counter()
    by_stratum = collections.Counter()
    changes = collections.defaultdict(collections.Counter)    # item -> safe_in_board_file_unsafe_in_pipeline, the reverse
    release_check = collections.defaultdict(collections.Counter)
    with open(os.path.join(adir, "esp_items.jsonl")) as f:
        for line in f:
            r = json.loads(line)
            if "items" not in r:
                continue
            counts["projects_evaluated"] += 1
            files = names.get((r["repo"], r["dir"]))
            if not files:
                continue
            counts["projects_with_other_sdkconfig_files"] += 1
            full, header = None, ""
            for _name, sha in files:
                text = read_blob(census, sha)
                if text is None:
                    continue
                values = kcfg.parse_text(text)[0]
                if HEADER_FULL.search(text[:400]) or len(values) >= FULL_MIN_LINES:
                    full, header = values, text[:400]
                    break
            if full is None:
                continue
            counts["projects_with_a_board_full_file"] += 1
            by_stratum[r["stratum"]] += 1
            state = catalogue.evaluate_all(cat, catalogue.from_full_file(full))
            differs = False
            for iid in tier1:
                pipe = r["items"][iid][1]
                board = state[iid][1]
                if pipe is None or board is None or pipe == board:
                    continue
                differs = True
                changes[iid]["safe_in_board_file_only" if board else "safe_in_pipeline_only"] += 1
                if iid in ("N7b", "N8"):
                    # is the release that wrote the board file older than the line the pipeline inferred?
                    m = HEADER_VERSION.search(header)
                    if not m or r["line"] is None:
                        release_check[iid]["no_version_in_header"] += 1
                    else:
                        a = (int(m.group(1)), int(m.group(2)))
                        b = tuple(int(x) for x in r["line"].split("."))
                        release_check[iid]["file_release_older" if a < b else "same_line" if a == b else "file_release_newer"] += 1
            counts["projects_where_a_tier1_item_differs"] += differs
    out = {"note": "exploratory, not part of the frozen method", "counts": dict(counts),
           "board_full_file_by_pipeline_stratum": dict(by_stratum), "differences_by_item": {k: dict(v) for k, v in sorted(changes.items())},
           "release_of_board_file_where_N7b_or_N8_differs": {k: dict(v) for k, v in sorted(release_check.items())}}
    with open(out_path, "w") as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out)[:1500])


if __name__ == "__main__":
    main()
