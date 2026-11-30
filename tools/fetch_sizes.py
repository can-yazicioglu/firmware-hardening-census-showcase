#!/usr/bin/env python3
"""Sizes of the files that the second frame's queries can match, for the qualifying repositories of its sample.

Why: the second frame samples size bins, so a repository is sampled when any of its matching files lies in a
sampled bin. A repository whose files span m bins is sampled with probability about 1 - 0.9^m, not 0.1. To
weight the coverage estimate by this (src/coverage.py), every sampled repository needs m, which needs the sizes
of all its matching files, also those in bins that were not read.

How: the same git route as the collection (part A section 6). A blobless clone of depth one, the pinned commit
of the collection, its tree, then only the blobs of the matching files, whose sizes git reports. No file is
checked out and no content is stored, only path, blob hash and size. The REST tree endpoint is not open to this
session, so it is not used.

A file counts as matching when its base name holds the query's file name term, ignoring case (E3: "sdkconfig",
Z3: "prj.conf"). This mirrors the hits of the search, which include names such as sdkconfig.defaults.esp32 and
usbd_next_prj.conf. src/coverage.py checks the rule against the hits of the sampled bins and reports agreement.

usage: fetch_sizes.py <census_dir> <analysis_dir> [workers]
Writes <census_dir>/sizes/<query>.jsonl, one line per repository, and resumes from what is there.
Refuses to run as root.
"""
import collections
import concurrent.futures
import glob
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading

if os.geteuid() == 0:
    sys.exit("refusing to run as root. Use scripts/as_census.sh")

TERMS = {"E3": "sdkconfig", "Z3": "prj.conf"}
FRAMEWORK = {"E3": "esp", "Z3": "zephyr"}
MAX_FILES = 300          # matching files whose size is read per repository. Beyond this m is large anyway
TIMEOUT = 180


def git(args, cwd=None, inp=None, env_extra=None):
    """git with hooks, local file transport and credential helpers off, as in the collection."""
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
    if env_extra:
        env.update(env_extra)
    base = ["git", "-c", "core.hooksPath=/dev/null", "-c", "protocol.file.allow=never", "-c", "credential.helper=", "-c", "gc.auto=0"]
    return subprocess.run(base + args, cwd=cwd, input=inp, capture_output=True, timeout=TIMEOUT, check=False, env=env)


def matches(path, term):
    return term in path.rsplit("/", 1)[-1].lower()


def sizes_of(repo, commit, term, work_root):
    rec = {"repo": repo, "commit": commit}
    cdir = tempfile.mkdtemp(prefix="sz_", dir=work_root)
    try:
        r = git(["clone", "-q", "--depth", "1", "--filter=blob:none", "--no-checkout", "--no-tags", "--single-branch",
                 f"https://github.com/{repo}.git", cdir])
        if r.returncode != 0:
            rec["error"] = "clone: " + r.stderr.decode("utf-8", "replace").strip()[-160:]
            return rec
        head = git(["rev-parse", "HEAD"], cwd=cdir).stdout.decode().strip()
        rec["head_is_pinned"] = head == commit
        if head != commit:
            f = git(["fetch", "-q", "--depth", "1", "--no-tags", "origin", commit], cwd=cdir)
            if f.returncode != 0:
                rec["error"] = "pinned commit not reachable: " + f.stderr.decode("utf-8", "replace").strip()[-120:]
                return rec
        lt = git(["ls-tree", "-r", "-z", commit], cwd=cdir).stdout.decode("utf-8", "replace")
        files = []
        for ent in lt.split("\0"):
            if not ent or "\t" not in ent:
                continue
            meta, path = ent.split("\t", 1)
            mode, typ, sha = meta.split()
            if typ == "blob" and mode != "120000" and matches(path, term):
                files.append((path, sha))
        files.sort()
        rec["n_matching"] = len(files)
        files = files[:MAX_FILES]
        size = {}
        if files:
            want = "\n".join(sorted({s for _p, s in files})) + "\n"
            git(["-c", "fetch.negotiationAlgorithm=noop", "fetch", "origin", "--no-tags", "--no-write-fetch-head",
                 "--recurse-submodules=no", "--filter=blob:none", "--stdin"], cwd=cdir, inp=want.encode())
            out = git(["cat-file", "--batch-check=%(objectname) %(objecttype) %(objectsize)"], cwd=cdir, inp=want.encode(),
                      env_extra={"GIT_NO_LAZY_FETCH": "1"}).stdout.decode()
            for line in out.splitlines():
                parts = line.split()
                if len(parts) == 3 and parts[1] == "blob":
                    size[parts[0]] = int(parts[2])
        rec["files"] = [[p, s, size.get(s)] for p, s in files]
        rec["n_size_missing"] = sum(1 for _p, s in files if s not in size)
        return rec
    except subprocess.TimeoutExpired:
        rec["error"] = "timeout"
        return rec
    finally:
        shutil.rmtree(cdir, ignore_errors=True)


def sample_repos(census, q):
    repos = set()
    with open(os.path.join(census, "enum", q, "hits.jsonl")) as f:
        for line in f:
            try:
                h = json.loads(line)
            except ValueError:
                continue
            repos.update(it["repo"] for it in h["items"] if not it["fork"])
    return repos


def main():
    census, adir = sys.argv[1:3]
    workers = int(sys.argv[3]) if len(sys.argv) > 3 else 8
    holds = collections.defaultdict(set)
    with open(os.path.join(adir, "projects.jsonl")) as f:
        for line in f:
            p = json.loads(line)
            if not p["upstream_copy"]:
                holds[p["framework"]].add(p["repo"])
    commit = {}
    for path in sorted(glob.glob(os.path.join(census, "repos", "*.jsonl"))):
        with open(path) as f:
            for line in f:
                r = json.loads(line)
                if r.get("ok"):
                    commit[r["repo"]] = r["commit"]
    out_dir = os.path.join(census, "sizes")
    work_root = os.path.join(census, "work")
    os.makedirs(out_dir, exist_ok=True)
    os.makedirs(work_root, exist_ok=True)
    for q, term in TERMS.items():
        out_path = os.path.join(out_dir, q + ".jsonl")
        done = set()
        if os.path.exists(out_path):
            with open(out_path) as f:
                done = {json.loads(line)["repo"] for line in f if line.strip()}
        todo = sorted(r for r in sample_repos(census, q) if r in holds[FRAMEWORK[q]] and r not in done and r in commit)
        lock = threading.Lock()
        n_err = 0
        with open(out_path, "a") as out, concurrent.futures.ThreadPoolExecutor(workers) as ex:
            futs = [ex.submit(sizes_of, r, commit[r], term, work_root) for r in todo]
            for i, fut in enumerate(concurrent.futures.as_completed(futs), 1):
                rec = fut.result()
                n_err += "error" in rec
                with lock:
                    out.write(json.dumps(rec) + "\n")
                    out.flush()
                if i % 250 == 0:
                    print(f"{q}: {i} of {len(todo)}, errors {n_err}", flush=True)
        print(f"{q}: done, {len(todo)} now, {len(done)} before, errors {n_err}", flush=True)
    # code search indexes files below 384 kB only, so src/coverage.py ignores larger files when it counts bins


if __name__ == "__main__":
    main()
