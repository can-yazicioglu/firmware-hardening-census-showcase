#!/usr/bin/env python3
"""Stage 2 in resumable chunks, for a workspace that may restart during a long run (added 2026-12-02).

usage: run_stage2_chunks.py <census_dir> <analysis_dir> <history_dir> <baselines_dir> <catalogue.resolved.json> <renames.json> [chunk_size]

Runs the steps of src/effective.py with its own functions (decide for every project, evaluate_line for the
projects of a release line) and writes the same two files, esp_items<suffix>.jsonl and stage2<suffix>.json. The
only difference is that the projects of a release line are evaluated in chunks of chunk_size projects (default
1,000), each in a worker process of its own. A finished chunk is kept in <analysis_dir>/stage2_chunks<suffix>-<key>/
and a new start skips it, so a run that was stopped continues where it ended. The key is a hash of the code of
stage 2, of projects.jsonl and repos.jsonl and of the settings below, so a chunk of other code, other inputs or
other settings is never reused. When every chunk exists, they are joined in the order of src/effective.py: release
lines in sorted order and, within a line, projects by chip target, repository and directory. A project is evaluated
on its own (the resolver loads its files into the tree of its release line and chip target), so the chunks give
the records of an unbroken run. The settings of src/effective.py apply: EFFECTIVE_LINE_SHIFT, EFFECTIVE_SUFFIX,
EFFECTIVE_WORKERS and EFFECTIVE_FROZEN_TARGET_FILES. EFFECTIVE_LIMIT is not supported. Run it with the python of
the resolver environment, like stage 2. Refuses to run as root.
"""
import collections
import hashlib
import json
import multiprocessing
import os
import shutil
import sys
import tempfile

if os.geteuid() == 0:
    sys.exit("refusing to run as root. Use scripts/as_census.sh")

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import effective  # our own stage 2


def evaluate_chunk(task):
    """Worker: evaluate one chunk in a directory of its own, then move its records and counts into the chunk store."""
    line, index, plans, census, adir, history, cat_path, renames_path, baselines, store = task
    work = tempfile.mkdtemp(prefix="chunk_", dir=store)
    shutil.copy(os.path.join(adir, "release_dates.json"), os.path.join(work, "release_dates.json"))
    part, counts = effective.evaluate_line((line, plans, census, work, history, cat_path, renames_path, baselines))
    name = os.path.join(store, f"{line or 'none'}.{index:05d}")
    os.replace(part, name + ".jsonl")
    with open(name + ".counts.tmp", "w") as f:
        json.dump(counts, f)
    os.replace(name + ".counts.tmp", name + ".counts.json")   # written last: its presence marks a finished chunk
    shutil.rmtree(work)
    return line, index, len(plans)


def main():
    census, adir, history, baselines, cat_path, renames_path = sys.argv[1:7]
    size = int(sys.argv[7]) if len(sys.argv) > 7 else 1000
    if os.environ.get("EFFECTIVE_LIMIT"):
        sys.exit("EFFECTIVE_LIMIT is not supported here. Use src/effective.py")
    suffix = os.environ.get("EFFECTIVE_SUFFIX", "")
    src = os.path.dirname(os.path.abspath(effective.__file__))
    inputs = {"code_sha256": effective.sha256_of(*(os.path.join(src, n) for n in ("effective.py", "idfconf.py"))),
              "projects_sha256": effective.sha256_of(os.path.join(adir, "projects.jsonl")),
              "repos_sha256": effective.sha256_of(os.path.join(adir, "repos.jsonl"))}
    settings = {k: os.environ.get(k, "") for k in ("EFFECTIVE_LINE_SHIFT", "EFFECTIVE_FROZEN_TARGET_FILES")}
    key = hashlib.sha256(json.dumps([inputs, settings, size], sort_keys=True).encode()).hexdigest()[:12]
    store = os.path.join(adir, f"stage2_chunks{suffix}-{key}")
    os.makedirs(store, exist_ok=True)
    for name in os.listdir(store):   # what a stopped worker left behind
        if name.startswith("chunk_"):
            shutil.rmtree(os.path.join(store, name), ignore_errors=True)

    effective.load_facts(census)
    releases = effective.Releases(history, baselines, os.path.join(adir, "release_dates.json"), renames_path)
    repos = {}
    with open(os.path.join(adir, "repos.jsonl")) as f:
        for line in f:
            r = json.loads(line)
            repos[r["repo"]] = r
    plans = []
    with open(os.path.join(adir, "projects.jsonl")) as f:
        for raw in f:
            p = json.loads(raw)
            if p["framework"] == "esp" and p["status"] == "included":
                plans.append(effective.decide(p, census, releases, repos))
    groups = collections.defaultdict(list)
    for rec, plan in plans:
        groups[rec["line"] or ""].append((rec, plan))
    n_projects = len(plans)
    del plans
    chunks = []   # (line, index, plans) in the order of the output
    for line, group in sorted(groups.items()):
        ordered = sorted(group, key=lambda rp: (rp[0]["target"], rp[0]["repo"], rp[0]["dir"]))
        chunks += [(line, i // size, ordered[i:i + size]) for i in range(0, len(ordered), size)]
    del groups

    def done(line, index):
        return os.path.exists(os.path.join(store, f"{line or 'none'}.{index:05d}.counts.json"))

    todo = [(line, index, part, census, adir, history, cat_path, renames_path, baselines, store)
            for line, index, part in chunks if not done(line, index)]
    print(f"chunk store {store}: {len(chunks) - len(todo)} of {len(chunks)} chunks present, {len(todo)} to do", flush=True)
    workers = int(os.environ.get("EFFECTIVE_WORKERS", "2"))
    if todo:
        # As in src/effective.py, the parent only waits while the pool works. It must not print then: a worker that is
        # forked while the parent holds the lock of its output would wait for that lock forever. The chunk store shows
        # the progress.
        with multiprocessing.get_context("fork").Pool(processes=workers, maxtasksperchild=1) as pool:
            pool.map(evaluate_chunk, todo, chunksize=1)

    counts = collections.Counter()
    for k in ("foreign_target_not_esp_idf", "foreign_esp8266_symbol", "foreign_header_names_other_framework", "foreign_symbols_not_esp_idf",
              "resolver_errors", "evaluated_full", "evaluated_fragments", "evaluated_none"):
        counts[k] += 0
    counts["projects"] = n_projects
    written = 0
    out_path = os.path.join(adir, f"esp_items{suffix}.jsonl")
    with open(out_path + ".tmp", "w") as out:
        for line, index, _plans in chunks:
            name = os.path.join(store, f"{line or 'none'}.{index:05d}")
            with open(name + ".counts.json") as f:
                counts.update(json.load(f))
            with open(name + ".jsonl") as f:
                for row in f:
                    out.write(row)
                    written += 1
    if written != n_projects:
        sys.exit(f"the chunks hold {written} records for {n_projects} projects")
    os.replace(out_path + ".tmp", out_path)
    summary = dict(sorted(counts.items()))
    summary["inputs"] = inputs
    with open(os.path.join(adir, f"stage2{suffix}.json"), "w") as f:
        json.dump(summary, f, indent=1)
    print(json.dumps(summary))


if __name__ == "__main__":
    main()
