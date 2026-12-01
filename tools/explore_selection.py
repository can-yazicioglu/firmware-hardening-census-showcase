#!/usr/bin/env python3
"""Exploratory check of the defaults files that ESP-IDF build files name (second revision round, 2026-12-01).
Not part of the frozen method.

usage: explore_selection.py <census_dir> <analysis_dir> <catalogue.resolved.json> <results.json> <out.json>

Stage 2 reads the defaults files that a project's build file names in SDKCONFIG_DEFAULTS, by a static reading of the
stored assignment (fragment_names in src/effective.py), as the Zephyr step does for its build variables. This check
marks the projects whose stored files cannot show that selection: the value holds a variable, a path outside the
project, a word that is not a file name (for example a CMake cache option) or a name that the repository does not
hold, or the build file sets SDKCONFIG_DEFAULTS more than once with different values. For a project with a full
configuration file the defaults files do not change the state of an item, so only projects without one can be affected.
The check then computes the headline shares and the H1 median without the marked projects that lack a full file, with
the code of stage 3 (src/estimate.py, weights recomputed within the subset), and compares them with results.json.
Refuses to run as root.
"""
import collections
import json
import os
import re
import sys

if os.geteuid() == 0:
    sys.exit("refusing to run as root. Use scripts/as_census.sh")

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import estimate  # our own stage 3, for the same weights, shares and H1

HEAD = ("B1", "S1", "M1", "N2", "B6", "N4", "N8", "N7b")
# the same directory variables that fragment_names in src/effective.py removes (copied, as stage 2 needs the resolver
# environment to import, and stage 2 itself is not changed by this check)
DIR_VARIABLE = re.compile(r"^\$\{(?:CMAKE_CURRENT_LIST_DIR|CMAKE_CURRENT_SOURCE_DIR|CMAKE_SOURCE_DIR|PROJECT_DIR|PROJECT_SOURCE_DIR)\}/")


def parts_of(value):
    """Every word of a SDKCONFIG_DEFAULTS value, with the project directory variables removed, as fragment_names splits it."""
    out = []
    for part in re.split(r"[;\s]+", value.replace('"', " ")):
        name = DIR_VARIABLE.sub("", part.strip()).removeprefix("./")
        if name:
            out.append(name)
    return out


def unresolved_kind(cfg, assignments):
    """None when the stored files show the selection, otherwise the first reason found."""
    values = [v for k, v in assignments if k == "SDKCONFIG_DEFAULTS"]
    if not values:
        return None
    if len(set(values)) > 1:
        return "set_twice_with_different_values"
    for name in parts_of(values[0]):
        if "$" in name:
            return "variable"
        if name.startswith(("/", "..")):
            return "outside_the_project"
        if name not in cfg:
            return "name_not_held"
    return None


def main():
    census, adir, cat_path, results_path, out_path = sys.argv[1:6]
    with open(cat_path) as f:
        cat = json.load(f)
    with open(results_path) as f:
        res = json.load(f)
    facts = {}
    with open(os.path.join(census, "facts.jsonl")) as f:
        for line in f:
            try:
                d = json.loads(line)
            except ValueError:
                continue
            if d.get("k") == "cmake" and d.get("sets"):
                facts[d["sha"]] = d["sets"]
    kind_of = {}
    setting = 0
    with open(os.path.join(adir, "projects.jsonl")) as f:
        for raw in f:
            p = json.loads(raw)
            prefix = p["dir"] + "/" if p["dir"] else ""
            cfg = {path[len(prefix):] for path, _sha, _kind in p["config_files"]}
            other = {path[len(prefix):]: sha for path, sha, _kind in p["other_files"] if "/" not in path[len(prefix):]}
            assignments = facts.get(other.get("CMakeLists.txt", ""), [])
            if any(k == "SDKCONFIG_DEFAULTS" for k, _v in assignments):
                kind_of[(p["repo"], p["dir"])] = unresolved_kind(cfg, assignments)
    rows, _repos = estimate.load(adir)
    marked = collections.Counter()
    excluded = set()
    for r in rows:
        key = (r["repo"], r["dir"])
        if key not in kind_of:
            continue
        setting += 1
        kind = kind_of[key]
        if kind is None:
            continue
        marked[(r["stratum"], kind)] += 1
        if r["stratum"] != "full":
            excluded.add(key)
    sub = estimate.reweighted([r for r in rows if (r["repo"], r["dir"]) not in excluded])
    frame = estimate.Frame(sub)
    head_cat = {"items": [it for it in cat["items"] if it["id"] in HEAD]}
    tables = estimate.item_tables(sub, head_cat, frame)
    h1 = estimate.h1(sub, cat, frame)
    shares = {iid: {"all": res["items"][iid]["safe"]["share"], "without_marked": tables[iid]["safe"]["share"]} for iid in HEAD if iid in tables}
    change = {iid: abs(v["all"] - v["without_marked"]) for iid, v in shares.items()}
    out = {"note": "Exploratory, added 2026-12-01 in the second revision round. Not part of the frozen method.",
           "projects_analysed": len(rows), "projects_setting_sdkconfig_defaults": setting,
           "marked_by_stratum_and_kind": {f"{s}:{k}": c for (s, k), c in sorted(marked.items())},
           "marked": sum(marked.values()), "marked_without_full_file": len(excluded),
           "headline_shares": shares, "largest_change_points": 100 * max(change.values()),
           "largest_change_points_without_N2": 100 * max(c for i, c in change.items() if i != "N2"),
           "h1_median_all": res["h1_default_following"]["median_share_at_default"], "h1_median_without_marked": h1["median_share_at_default"],
           "h1_items_without_marked": h1["items"], "h1_supported_without_marked": h1["supported"]}
    with open(out_path, "w") as f:
        json.dump(out, f, indent=1)
    print(json.dumps({k: out[k] for k in ("projects_setting_sdkconfig_defaults", "marked", "marked_without_full_file",
                                          "largest_change_points", "h1_median_without_marked")}))


if __name__ == "__main__":
    main()
