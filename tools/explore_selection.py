#!/usr/bin/env python3
"""Exploratory check of the defaults files that ESP-IDF build files name (second revision round, 2026-12-01).
Not part of the frozen method.

usage: explore_selection.py <census_dir> <analysis_dir> <catalogue.resolved.json> <results.json> <out.json>
       <resolver_python> <history_dir> <baselines_dir> <renames.json>

Stage 2 reads the defaults files that a project's build file names in SDKCONFIG_DEFAULTS, by a static reading of the
stored assignment (fragment_names in src/effective.py), as the Zephyr step does for its build variables. This check
marks the projects whose stored files cannot show that selection: the value holds a variable, a path outside the
project, a word that is not a file name (for example a CMake cache option) or a name that the repository does not
hold, or the build file sets SDKCONFIG_DEFAULTS more than once with different values. For a project with a full
configuration file the defaults files do not change the state of an item, so only projects without one can be affected.
The check then computes the headline shares and the H1 median without the marked projects that lack a full file, with
the code of stage 3 (src/estimate.py, weights recomputed within the subset), and compares them with results.json.

Added on 2026-12-02 after a fourth pre-submission review (target_files_check): the comparison of the corrected rule
for the defaults file of a chip target with the rule frozen before the analysis. The framework's build reads
<name>.<target> only next to a named file that exists, and the frozen rule read it also without that file. Stage 2
marks the projects that hold such a file (target_files_without_base). This check runs stage 2 with the frozen rule
on exactly those projects (EFFECTIVE_FROZEN_TARGET_FILES=1, in a temporary directory, with the resolver environment),
so that the results of the frozen rule stay in the output next to the corrected ones: the projects that change
stratum, the pairs of a project and an item that change, and the weighted safe share of every catalogue item and the
H1 median under both rules. The two rules give the same record for every other project, because they differ only
where a named file is missing and its target file is stored, which is what the mark means. The shares are computed
here from the items of stage 2 and must equal those of results.json for the corrected rule, or the check stops.
It also counts the projects for which the order of several named files and their target files could matter: the
releases 4.1 to 4.4 read every named file first and the target files after them, while stage 2 reads each target file
right after its named file, as the releases from 5.0 do.
Refuses to run as root.
"""
import collections
import json
import os
import re
import shutil
import statistics
import subprocess
import sys
import tempfile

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


def fragment_names(value):
    """The file names that stage 2 reads from a SDKCONFIG_DEFAULTS value (fragment_names in src/effective.py)."""
    return [n for n in parts_of(value) if "$" not in n and not n.startswith(("/", ".."))]


def weighted_shares(rows, test):
    """The weighted share of rows with test(row) true among the rows where it is not None, per catalogue item id."""
    num, den = collections.Counter(), collections.Counter()
    for r in rows:
        for iid, item in r["items"].items():
            v = test(item)
            if v is not None:
                den[iid] += r["w"]
                num[iid] += r["w"] * bool(v)
    return {iid: num[iid] / den[iid] for iid in den}


def target_files_check(census, adir, cat_path, res, rows, venv, history, baselines, renames):
    """Compare the corrected rule for target files with the frozen rule on the projects that stage 2 marked."""
    marked = {(r["repo"], r["dir"]) for r in rows if r.get("target_files_without_base")}
    here = os.path.dirname(os.path.abspath(__file__))
    tmp = tempfile.mkdtemp(prefix="explore_selection_")
    try:
        with open(os.path.join(adir, "projects.jsonl")) as f, open(os.path.join(tmp, "projects.jsonl"), "w") as o:
            for raw in f:
                p = json.loads(raw)
                if p["framework"] == "esp" and p["status"] == "included" and (p["repo"], p["dir"]) in marked:
                    o.write(raw)
        for name in ("repos.jsonl", "release_dates.json"):
            shutil.copy(os.path.join(adir, name), os.path.join(tmp, name))
        # only the frozen rule differs from the main run: no other setting of stage 2 is passed on
        env = {k: v for k, v in os.environ.items() if not k.startswith("EFFECTIVE_")}
        env["EFFECTIVE_FROZEN_TARGET_FILES"] = "1"
        run = subprocess.run([venv, "-I", os.path.join(here, "..", "src", "effective.py"), census, tmp, history, baselines, cat_path, renames],
                             capture_output=True, text=True, check=False, env=env)
        if run.returncode != 0:
            sys.exit(f"stage 2 with the frozen rule failed: {run.stderr[-800:]}")
        frozen_rows, _repos = estimate.load(tmp)
    finally:
        shutil.rmtree(tmp)
    frozen = {(r["repo"], r["dir"]): r for r in frozen_rows}
    if set(frozen) != marked:
        sys.exit("the frozen rule does not give a record for exactly the marked projects")
    corrected = {(r["repo"], r["dir"]): r for r in rows if (r["repo"], r["dir"]) in marked}
    moved = collections.Counter((frozen[k]["stratum"], corrected[k]["stratum"]) for k in marked if frozen[k]["stratum"] != corrected[k]["stratum"])
    pairs = collections.Counter(iid for k in marked for iid, item in corrected[k]["items"].items() if tuple(item) != tuple(frozen[k]["items"][iid]))
    # every project keeps its weight: the two rules hold the same projects in every repository
    rows_frozen = [dict(frozen[(r["repo"], r["dir"])], w=r["w"]) if (r["repo"], r["dir"]) in marked else r for r in rows]

    def safe(item):
        return item[1]

    def keeps_default(item):
        return None if item[4] is None else item[4] == "none"

    shares, shares_frozen = weighted_shares(rows, safe), weighted_shares(rows_frozen, safe)
    keep, keep_frozen = weighted_shares(rows, keeps_default), weighted_shares(rows_frozen, keeps_default)
    for iid, entry in res["items"].items():
        if abs(shares[iid] - entry["safe"]["share"]) > 1e-9:
            sys.exit(f"the safe share of {iid} computed here differs from results.json")
    h1_ids = res["h1_default_following"]["item_ids"]
    h1, h1_frozen = statistics.median(keep[i] for i in h1_ids), statistics.median(keep_frozen[i] for i in h1_ids)
    if abs(h1 - res["h1_default_following"]["median_share_at_default"]) > 1e-9:
        sys.exit("the H1 median computed here differs from results.json")
    with open(cat_path) as f:
        tier = {it["id"]: it["tier"] for it in json.load(f)["items"]}
    change = {iid: 100 * abs(shares[iid] - shares_frozen[iid]) for iid in shares if iid in shares_frozen}
    top = max(change, key=change.get)
    top1 = max((i for i in change if tier[i] == 1), key=change.get)
    # the order of several named files and their target files (releases 4.1 to 4.4, see the module text)
    facts = {}
    with open(os.path.join(census, "facts.jsonl")) as f:
        for line in f:
            try:
                d = json.loads(line)
            except ValueError:
                continue
            if d.get("k") == "cmake" and d.get("sets"):
                facts[d["sha"]] = d["sets"]
    by_key = {(r["repo"], r["dir"]): r for r in rows}
    order = 0
    with open(os.path.join(adir, "projects.jsonl")) as f:
        for raw in f:
            p = json.loads(raw)
            r = by_key.get((p["repo"], p["dir"]))
            if r is None or r["line"] not in ("4.1", "4.2", "4.3", "4.4"):
                continue
            prefix = p["dir"] + "/" if p["dir"] else ""
            cfg = {path[len(prefix):] for path, _sha, _kind in p["config_files"]}
            other = {path[len(prefix):]: sha for path, sha, _kind in p["other_files"] if "/" not in path[len(prefix):]}
            sets = {}
            for name, value in facts.get(other.get("CMakeLists.txt", ""), []):
                sets.setdefault(name, value)
            named = [n for n in fragment_names(sets.get("SDKCONFIG_DEFAULTS", "")) if n in cfg]
            with_target = [i for i, n in enumerate(named) if f"{n}.{r['target']}" in cfg]
            order += bool(with_target) and min(with_target) < len(named) - 1
    strata = collections.Counter(r["stratum"] for r in rows)
    strata_frozen = collections.Counter(r["stratum"] for r in rows_frozen)
    return {"note": "Exploratory, added 2026-12-02 after a fourth pre-submission review. The corrected rule reads the defaults file of a chip "
                    "target only next to a named file that exists, as the framework's build does. The rule frozen before the analysis read it "
                    "also without that file.",
            "projects_holding_a_target_file_without_its_base_file": len(marked),
            "projects_moved_between_strata": {f"{a}_to_{b}": c for (a, b), c in sorted(moved.items())},
            "projects_moved_from_fragments_to_none": moved[("fragments", "none")],
            "projects_with_a_full_file": sum(1 for k in marked if corrected[k]["stratum"] == "full"),
            "pairs_of_project_and_item_that_change": sum(pairs.values()),
            "pairs_that_change_by_item": dict(sorted(pairs.items(), key=lambda kv: (-kv[1], kv[0]))),   # a fixed order for ties
            "strata_frozen_rule": dict(sorted(strata_frozen.items())), "strata_corrected_rule": dict(sorted(strata.items())),
            "safe_share_frozen_rule": {i: shares_frozen[i] for i in sorted(change) if change[i] > 0},
            "safe_share_corrected_rule": {i: shares[i] for i in sorted(change) if change[i] > 0},
            "largest_safe_share_change_points": change[top], "largest_safe_share_change_item": top,
            "largest_safe_share_change_points_tier1": change[top1], "largest_safe_share_change_item_tier1": top1,
            "h1_median_frozen_rule": h1_frozen, "h1_median_corrected_rule": h1,
            "projects_on_lines_4_1_to_4_4_where_the_order_of_target_files_differs": order}


def main():
    census, adir, cat_path, results_path, out_path = sys.argv[1:6]
    venv, history, baselines, renames = sys.argv[6:10]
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
           "h1_items_without_marked": h1["items"], "h1_supported_without_marked": h1["supported"],
           "target_files_without_base": target_files_check(census, adir, cat_path, res, rows, venv, history, baselines, renames)}
    with open(out_path, "w") as f:
        json.dump(out, f, indent=1)
    tf = out["target_files_without_base"]
    print(json.dumps({**{k: out[k] for k in ("projects_setting_sdkconfig_defaults", "marked", "marked_without_full_file",
                                             "largest_change_points", "h1_median_without_marked")},
                      "target_files_without_base": tf["projects_holding_a_target_file_without_its_base_file"],
                      "moved_to_none": tf["projects_moved_from_fragments_to_none"],
                      "largest_safe_share_change_points": tf["largest_safe_share_change_points"]}))


if __name__ == "__main__":
    main()
