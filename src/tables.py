"""Stage 1 of the analysis: build the repository table and the project table.

usage: tables.py <census_dir> <upstream_dir> <out_dir>

Reads the collection records, the fact table and the tree listings. Applies the
unit definitions and the exclusion rules of method part A (section 5) and the
class rule of part B (section 3). Writes
  <out_dir>/repos.jsonl      one line per collected repository
  <out_dir>/projects.jsonl   one line per project directory, with its flags
  <out_dir>/stage1.json      the counts of every step
No configuration value is read at this stage.
"""
import collections
import datetime
import glob
import gzip
import hashlib
import json
import os
import re
import sys

if os.geteuid() == 0:
    sys.exit("refusing to run as root. Use scripts/as_census.sh")

CLASS_WORDS = ("example", "sample", "demo", "test", "tutorial", "template")
LIB_MARKERS = ("idf_component.yml", "library.json", "library.properties", "zephyr/module.yml")
FRAMEWORK_REPOS = {"espressif/esp-idf", "zephyrproject-rtos/zephyr", "nrfconnect/sdk-nrf", "mcu-tools/mcuboot"}
# the first frame of each framework defines its population (method part A, version 1.2)
FIRST_FRAME = {"esp": {"E1", "E2"}, "zephyr": {"Z1", "Z2"}}
SECOND_FRAME = {"esp": "E3", "zephyr": "Z3"}
TRUNCATED_AT = 5000


def shard(name):
    return hashlib.sha1(name.encode(), usedforsecurity=False).hexdigest()[:2]


def safe(s):
    return re.sub(r"[^A-Za-z0-9._-]", "_", s)


def commit_time(iso):
    """A commit time as a UTC datetime, so that times with different offsets compare correctly."""
    try:
        t = datetime.datetime.fromisoformat(iso)
    except (AttributeError, ValueError):
        return datetime.datetime.max.replace(tzinfo=datetime.UTC)
    return t if t.tzinfo else t.replace(tzinfo=datetime.UTC)


def ignored(rel):
    """Files left out when project directories are compared (part A, section 5)."""
    parts = rel.split("/")
    if parts[-1] in ("sdkconfig", "sdkconfig.old"):
        return True
    return any(p == "build" or p.startswith(".") for p in parts[:-1])


def project_class(path, repo_is_library):
    parts = [p.lower() for p in path.split("/") if p]
    if any(p == w or p.startswith(w) for p in parts for w in CLASS_WORDS):
        return "example_or_test"
    if repo_is_library and parts:
        return "example_or_test"
    return "application"


def read_tree(census, repo):
    """Return [(path, blob hash)] of the stored listing, or None when the listing has no hashes."""
    p = os.path.join(census, "trees", shard(repo), safe(repo) + ".tsv.gz")
    if not os.path.exists(p):
        return None
    out = []
    with gzip.open(p, "rt", encoding="utf-8", errors="replace") as f:
        for line in f:
            sha, _, path = line.rstrip("\n").partition("\t")
            if path:
                out.append((path, sha))
    return out


def load_frames(census):
    """Which discovery queries found each repository, and the owner type the search reported."""
    frames, owner_type = collections.defaultdict(set), {}
    for hp in sorted(glob.glob(os.path.join(census, "enum", "*", "hits.jsonl"))):
        q = os.path.basename(os.path.dirname(hp))
        with open(hp) as f:
            for line in f:
                try:
                    items = json.loads(line)["items"]
                except (ValueError, KeyError):
                    continue
                for it in items:
                    if not it["fork"]:
                        frames[it["repo"]].add(q)
                        owner_type.setdefault(it["repo"], it.get("owner_type"))
    return frames, owner_type


def load_upstream(upstream_dir):
    blobs = set()
    for p in sorted(glob.glob(os.path.join(upstream_dir, "*.blobs.txt"))):
        with open(p) as f:
            blobs.update(line.strip() for line in f)
    return blobs


def find_projects(rec, facts):
    """Project directories of one repository by the unit definitions: {(framework, dir): definition kinds}."""
    found = collections.defaultdict(set)
    for path, sha, kind in rec.get("files", []):
        fact = facts.get(sha)
        if not fact:
            continue
        d = path.rpartition("/")[0]
        if kind == "cmake":
            if fact.get("idf_project"):
                found[("esp", d)].add("cmake")
            if fact.get("zephyr_app"):
                found[("zephyr", d)].add("cmake")
        elif kind == "makefile" and fact.get("idf_make_project"):
            found[("esp", d)].add("make")
    return found


def main():
    census, upstream_dir, out_dir = sys.argv[1:4]
    os.makedirs(out_dir, exist_ok=True)
    counts = collections.Counter()
    # every count the report may quote exists, also when it is zero
    for k in ("repositories_recorded", "repositories_failed", "repositories_excluded_framework_repository", "repositories_excluded_framework_copy",
              "repositories_excluded_no_listing_with_hashes", "repositories_in_scope", "repositories_without_project",
              "repositories_with_files_dropped_by_limit"):
        counts[k] += 0
    for fw in ("esp", "zephyr"):
        for st in ("found", "included", "upstream_copy", "duplicate", "second_frame_only", "other_framework_queries_only", "included_application",
                   "included_example_or_test"):
            counts[f"projects_{fw}_{st}"] += 0
    facts = {}
    with open(os.path.join(census, "facts.jsonl")) as f:
        for line in f:
            try:
                d = json.loads(line)
            except ValueError:
                continue
            facts[d.pop("sha")] = d
    frames, owner_type = load_frames(census)
    upstream = load_upstream(upstream_dir)
    counts["upstream_blob_hashes"] = len(upstream)

    records = {}
    for rp in sorted(glob.glob(os.path.join(census, "repos", "part-*.jsonl"))):
        with open(rp) as f:
            for line in f:
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                if r.get("ok") or r["repo"] not in records:
                    records[r["repo"]] = r      # a later successful attempt replaces a failed one
    projects = []
    with open(os.path.join(out_dir, "repos.jsonl"), "w") as rout:
        for repo in sorted(records):
            r = records[repo]
            counts["repositories_recorded"] += 1
            if not r.get("ok"):
                counts["repositories_failed"] += 1
                continue
            row = {"repo": repo, "owner": repo.split("/")[0], "owner_type": owner_type.get(repo), "frames": sorted(frames.get(repo, [])),
                   "commit": r["commit"], "commit_date": r["commit_date"], "n_commits": r.get("n_commits"), "first_commit": r.get("first_commit"),
                   "n_authors": r.get("n_authors"), "history_truncated": r.get("history_truncated"), "n_files": r.get("n_files"),
                   "has_ci": any(k == "ci" for _p, _s, k in r.get("files", [])),
                   "ci_images": sorted({i for _p, s, k in r.get("files", []) if k == "ci" for i in facts.get(s, {}).get("images", [])}),
                   "framework_root": r.get("framework_root"), "paths_truncated": bool(r.get("paths_truncated")),
                   "dropped_by_limit": r["n_dropped_limit"]}   # every collected record has it (review 2, C2)
            if r["n_dropped_limit"]:
                # the collector keeps at most a fixed number of files per repository, build files last (part A step 7)
                counts["repositories_with_files_dropped_by_limit"] += 1
            excluded = None
            if repo.lower() in FRAMEWORK_REPOS:
                excluded = "framework_repository"
            elif r.get("framework_root"):
                excluded = "framework_copy"
            tree = read_tree(census, repo)
            if tree is None and not excluded:
                excluded = "no_listing_with_hashes"
            row["excluded"] = excluded
            found = find_projects(r, facts) if not excluded else {}
            row["n_projects_found"] = len(found)
            rout.write(json.dumps(row) + "\n")
            if excluded:
                counts["repositories_excluded_" + excluded] += 1
                continue
            counts["repositories_in_scope"] += 1
            if not found:
                counts["repositories_without_project"] += 1
                continue
            paths = {p for p, _s in tree}
            is_library = any(m in paths for m in LIB_MARKERS)
            dirset = {d for (_fw, d) in found}

            def nearest(path, dirset=dirset):
                """The deepest project directory that holds the path, or None."""
                d = path.rpartition("/")[0]
                while True:
                    if d in dirset:
                        return d
                    if not d:
                        return None
                    d = d.rpartition("/")[0]

            # every listed file belongs to the deepest project directory that holds it
            owned = collections.defaultdict(list)
            for path, sha in tree:
                d = nearest(path)
                if d is not None:
                    owned[d].append((path, sha))
            fetched = collections.defaultdict(list)
            for path, sha, kind in r.get("files", []):
                d = nearest(path)
                if d is not None:
                    fetched[d].append((path, sha, kind))
            for (fw, d), kinds in sorted(found.items()):
                rel = [(p[len(d) + 1:] if d else p, s) for p, s in owned.get(d, [])]
                kept = sorted((p, s) for p, s in rel if not ignored(p))
                fp = hashlib.sha256("\n".join(f"{p}\t{s}" for p, s in kept).encode()).hexdigest() if kept else None
                projects.append({
                    "framework": fw, "repo": repo, "owner": row["owner"], "dir": d, "definition": sorted(kinds),
                    "class": project_class(d, is_library and d != ""), "n_files": len(rel), "n_files_compared": len(kept), "fingerprint": fp,
                    # project Kconfig files can select or imply framework options. They are counted, never parsed (part B 4.6)
                    "n_kconfig_files": sum(1 for p_, _s in rel if p_.rsplit("/", 1)[-1] in ("Kconfig", "Kconfig.projbuild")),
                    "upstream_copy": bool(kept) and all(s in upstream for _p, s in kept),
                    "listing_truncated": row["paths_truncated"], "first_commit": r.get("first_commit") or r["commit_date"],
                    "config_files": sorted([p, s, k] for p, s, k in fetched.get(d, []) if k in ("sdkconfig", "conf")),
                    "other_files": sorted([p, s, k] for p, s, k in fetched.get(d, []) if k not in ("sdkconfig", "conf")),
                })
    # The population of a framework is its first frame (part A section 2). Duplicates are therefore found among the
    # projects of the first frame only, so that an older copy in a repository outside the population can never remove
    # the population's own copy (found by the independent review of 2026-11-30, a correction of the code to the text).
    for p in projects:
        p["in_first_frame"] = bool(FIRST_FRAME[p["framework"]] & set(frames.get(p["repo"], ())))
    # duplicates across repositories: keep the copy in the repository with the earliest first commit
    groups = collections.defaultdict(list)
    for i, p in enumerate(projects):
        if p["fingerprint"] and not p["upstream_copy"] and p["in_first_frame"]:
            groups[(p["framework"], p["fingerprint"])].append(i)
    for idx in groups.values():
        idx.sort(key=lambda i: (commit_time(projects[i]["first_commit"]), projects[i]["repo"], projects[i]["dir"]))
        keeper_repo = projects[idx[0]]["repo"]
        n_other = len({projects[i]["repo"] for i in idx}) - 1
        for i in idx:
            projects[i]["copies"] = len(idx)
            projects[i]["copies_in_other_repositories"] = n_other
            # copies inside the keeper repository stay, copies in other repositories are dropped
            projects[i]["duplicate_of"] = None if projects[i]["repo"] == keeper_repo else f"{keeper_repo}:{projects[idx[0]]['dir']}"
    with open(os.path.join(out_dir, "projects.jsonl"), "w") as pout:
        for p in projects:
            p.setdefault("copies", 1)
            p.setdefault("copies_in_other_repositories", 0)
            p.setdefault("duplicate_of", None)
            # outside the first frame: found by the framework's own second frame query, or only by the queries of the
            # other framework. Neither is part of the population.
            outside = "second_frame_only" if SECOND_FRAME[p["framework"]] in frames.get(p["repo"], ()) else "other_framework_queries_only"
            status = ("upstream_copy" if p["upstream_copy"] else "duplicate" if p["duplicate_of"] else
                      "included" if p["in_first_frame"] else outside)
            p["status"] = status
            counts[f"projects_{p['framework']}_{status}"] += 1
            counts[f"projects_{p['framework']}_found"] += 1
            if status == "included":
                counts[f"projects_{p['framework']}_included_{p['class']}"] += 1
            pout.write(json.dumps(p) + "\n")
    for fw in ("esp", "zephyr"):
        inc = [p for p in projects if p["framework"] == fw and p["status"] == "included"]
        counts[f"repositories_with_included_{fw}_project"] = len({p["repo"] for p in inc})
        counts[f"owners_with_included_{fw}_project"] = len({p["owner"] for p in inc})
    with open(os.path.join(out_dir, "stage1.json"), "w") as f:
        json.dump(dict(sorted(counts.items())), f, indent=1)
    print(json.dumps(dict(sorted(counts.items()))))


if __name__ == "__main__":
    main()
