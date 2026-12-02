#!/usr/bin/env python3
"""Exploratory check, not part of the frozen method: do the repositories that the first frame missed differ from
the ones it found?

Within the sampled bins of the ESP-IDF second frame (E3), the qualifying repositories (they hold an ESP-IDF project
that is not an unchanged upstream copy, the rule of the coverage estimate) are split into two groups: found by the
first frame (E1 or E2) and missed by it. The projects of both groups are evaluated by stage 2 (src/effective.py)
exactly like the population, in a temporary analysis directory, and the main shares are compared. Each repository
counts once, intervals are owner bootstrap intervals within each group, and the interval of a difference combines
the replicates of the two groups as independent samples (an owner with repositories in both groups is rare).

Design weights (added 2026-11-30, after the first version of this check was seen): a repository whose configuration
files span m bins of the size axis is sampled with probability about 1 - 0.9^m, so the plain sample holds too many
repositories with many files. Every repository is weighted by k/m from src/coverage.py (frame2_weights.json), where
k is the number of sampled bins that hold its files. The unweighted comparison is kept in the output as well.
The intervals treat the weights as fixed.

usage: explore_frame_gap.py <census_dir> <analysis_dir> <history_dir> <baselines_dir> <catalogue> <renames> <out.json>
Refuses to run as root.
"""
import glob
import json
import os
import shutil
import subprocess
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))
import estimate  # noqa: E402  the weights, flags and owner bootstrap of stage 3
import tables  # noqa: E402  which query found each repository

if os.geteuid() == 0:
    sys.exit("refusing to run as root. Use scripts/as_census.sh")

FIRST, SECOND = ("E1", "E2"), "E3"
NOTE = ("Exploratory check added on 2026-11-30 after the ESP-IDF data had been seen. Not part of the frozen method and "
        "not in the Holm family. Groups: qualifying repositories of the sampled bins of E3, found or missed by the first frame.")
# protections reported as the share in the safe state, weakenings as the share in the unsafe state (catalogue ids)
PROTECTIONS = ("B1", "S1", "M1", "N4")
WEAKENINGS = ("N1", "B6", "N8")


def group_projects(adir, frames):
    """ESP-IDF projects of the qualifying repositories of the sample, with their group."""
    out = []
    with open(os.path.join(adir, "projects.jsonl")) as f:
        for line in f:
            p = json.loads(line)
            qs = frames.get(p["repo"], set())
            if p["framework"] != "esp" or p["upstream_copy"] or SECOND not in qs:
                continue
            p["frame_gap_group"] = "found" if set(FIRST) & qs else "missed"
            p["status"] = "included"      # evaluated like the population, whatever the population rules say
            out.append(p)
    return out


def evaluate(census, adir, history, baselines, cat_path, renames, projects):
    """Stage 2 on these projects only, in a temporary analysis directory. Returns the loaded rows and their groups."""
    work = tempfile.mkdtemp(prefix="frame_gap_")
    try:
        with open(os.path.join(work, "projects.jsonl"), "w") as f:
            f.writelines(json.dumps(p) + "\n" for p in projects)
        for name in ("repos.jsonl", "release_dates.json"):
            shutil.copy(os.path.join(adir, name), work)
        env = dict(os.environ, EFFECTIVE_SUFFIX="")
        env.pop("EFFECTIVE_LINE_SHIFT", None)
        env.pop("EFFECTIVE_FROZEN_TARGET_FILES", None)   # always the corrected rule for the defaults file of a chip target
        # stage 2 needs the framework's configuration library. Where it lives in an environment of its own (docs/environment.md),
        # CENSUS_RESOLVER_PYTHON names that interpreter (scripts/run_analysis.sh sets it, added 2026-12-02)
        resolver = os.environ.get("CENSUS_RESOLVER_PYTHON", sys.executable)
        subprocess.run([resolver, "-I", os.path.join(HERE, "..", "src", "effective.py"), census, work, history, baselines, cat_path, renames],
                       check=True, env=env, stdout=subprocess.DEVNULL)
        rows, _repos = estimate.load(work)
    finally:
        shutil.rmtree(work, ignore_errors=True)
    group_of = {(p["repo"], p["dir"]): p["frame_gap_group"] for p in projects}
    for r in rows:
        r["group"] = group_of[(r["repo"], r["dir"])]
    return rows


def widely_copied_build_files(census, repos, threshold=10):
    """Repositories whose every project build file (a CMakeLists.txt or Makefile that declares an ESP-IDF project) is
    held, with the same blob, by at least `threshold` collected repositories. Code search does not return every copy of
    a file that many repositories hold (src/coverage.py measures this), so such repositories are easier to miss."""
    project_blob = set()
    with open(os.path.join(census, "facts.jsonl")) as f:
        for line in f:
            fact = json.loads(line)
            if fact.get("idf_project") or fact.get("idf_make_project"):
                project_blob.add(fact["sha"])
    holders, mine = {}, {}
    for path in sorted(glob.glob(os.path.join(census, "repos", "*.jsonl"))):
        with open(path) as f:
            for line in f:
                rec = json.loads(line)
                if not rec.get("ok"):
                    continue
                shas = {sha for _p, sha, kind in rec.get("files", []) if kind in ("cmake", "makefile") and sha in project_blob}
                for sha in shas:
                    holders[sha] = holders.get(sha, 0) + 1
                if rec["repo"] in repos:
                    mine[rec["repo"]] = shas
    return {r: bool(mine.get(r)) and min(holders[s] for s in mine[r]) >= threshold for r in repos}


def compare(rows, test):
    """Weighted share of each group with its interval, and the difference missed minus found with an interval."""
    res, reps = {}, {}
    for g in ("found", "missed"):
        sel = [r for r in rows if r["group"] == g]
        frame = estimate.Frame(sel)
        pairs = [(r, *test(r)) for r in sel]
        res[g] = frame.share(pairs)
        reps[g] = frame.boot_shares(pairs)[0]
    if res["found"] and res["missed"]:
        d = reps["missed"] - reps["found"]
        d = d[np.isfinite(d)]
        res["difference"] = res["missed"]["share"] - res["found"]["share"]
        res["difference_ci"] = [float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))] if len(d) else None
    return res


def main():
    census, adir, history, baselines, cat_path, renames, out_json = sys.argv[1:8]
    frames, _owner_type = tables.load_frames(census)
    projects = group_projects(adir, frames)
    with open(cat_path) as f:
        cat = json.load(f)
    rows = evaluate(census, adir, history, baselines, cat_path, renames, projects)
    estimate.add_project_flags(rows, cat)
    with open(os.path.join(adir, "frame2_weights.json")) as f:
        design = json.load(f)[SECOND]
    missing = sorted({r["repo"] for r in rows if r["repo"] not in design})
    if missing:
        sys.exit(f"frame gap: {len(missing)} repositories have no design weight, run src/coverage.py first")
    tier1 = [it["id"] for it in cat["items"] if it["tier"] == 1]
    out = {"note": NOTE, "groups": {}}
    for g in ("found", "missed"):
        sel = [r for r in rows if r["group"] == g]
        repos = {r["repo"] for r in sel}
        out["groups"][g] = {"projects": len(sel), "repositories": len(repos), "owners": len({r["owner"] for r in sel}),
                            "design_weight": sum(design[x]["w"] for x in repos)}
    measures = {f"stratum_{s}": (lambda r, s=s: (True, r["stratum"] == s)) for s in ("full", "fragments", "none")}
    measures["class_application"] = lambda r: (True, r["class"] == "application")
    measures["any_tier1_hardening"] = lambda r: (True, r["any_hardening"])
    measures["any_tier1_weakening"] = lambda r: (True, r["any_weakening"])
    measures["no_tier1_departure"] = lambda r: (True, all(r["items"][i][4] not in ("hardening", "weakening") for i in tier1))
    for iid in PROTECTIONS:
        measures[f"{iid}_safe"] = lambda r, i=iid: (r["items"][i][1] is not None, bool(r["items"][i][1]))
    for iid in WEAKENINGS:
        measures[f"{iid}_unsafe"] = lambda r, i=iid: (r["items"][i][1] is not None, r["items"][i][1] is False)
    out["measures_unweighted"] = {name: compare(rows, test) for name, test in measures.items()}
    # one row per repository for the repository level measure, weighted by the design weight alone
    first_row = {}
    for r in rows:
        first_row.setdefault(r["repo"], r)
    widely = widely_copied_build_files(census, set(first_row))
    repo_rows = [{"repo": x, "owner": r["owner"], "group": r["group"], "w": design[x]["w"], "widely": widely[x]} for x, r in first_row.items()]
    out["repository_measures"] = {"build_files_widely_copied": compare(repo_rows, lambda r: (True, r["widely"]))}
    for r in rows:
        r["w"] *= design[r["repo"]]["w"]   # the project weight of stage 3 times the design weight of its repository
    out["measures"] = {name: compare(rows, test) for name, test in measures.items()}
    with open(out_json, "w") as f:
        json.dump(out, f, indent=1)
    worst = max((abs(m["difference"]), k) for k, m in out["measures"].items() if m.get("difference") is not None)
    print(f"frame gap: {out['groups']['missed']['repositories']} missed and {out['groups']['found']['repositories']} found repositories, "
          f"largest difference {worst[0]:.4f} ({worst[1]})")


if __name__ == "__main__":
    main()
