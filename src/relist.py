"""Rewrite the tree listing of repositories that were collected before listings kept blob hashes.

usage: relist.py <census_dir> [max_seconds] [workers]

Method part A, version 1.3, keeps the blob hash of every listed file. For each
repository collected under the earlier rule this script fetches the tree of the
pinned commit again (no file content), applies the same rule for vendored
framework trees and writes the listing in the new form. A repository whose
pinned commit can no longer be fetched is recorded in relist-failed.jsonl and
keeps its old listing. Resumable.
"""
import glob
import json
import os
import shutil
import sys
import time
from concurrent.futures import ThreadPoolExecutor

if os.geteuid() == 0:
    sys.exit("refusing to run as root. Use scripts/as_census.sh")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # our own src dir
import fetch


def relist(root, full, commit):
    cdir = os.path.join(root, "work", "relist_" + fetch.safe(full))
    try:
        shutil.rmtree(cdir, ignore_errors=True)
        os.makedirs(cdir)
        fetch.sh(["init", "-q"], cwd=cdir)
        fetch.sh(["remote", "add", "origin", f"https://github.com/{full}.git"], cwd=cdir)
        r = fetch.sh(["fetch", "-q", "--depth", "1", "--filter=blob:none", "--no-tags", "origin", commit], cwd=cdir, timeout=fetch.CLONE_TIMEOUT)
        if r.returncode != 0:
            return {"repo": full, "ok": False, "error": r.stderr.decode("utf-8", "replace").strip()[-160:]}
        got = fetch.sh(["rev-parse", "FETCH_HEAD"], cwd=cdir).stdout.decode().strip()
        if got != commit:
            return {"repo": full, "ok": False, "error": f"fetched {got[:12]} instead of the pinned commit"}
        _blobs, _links, _e, _z, _allpref, outside = fetch.list_tree(cdir, commit)
        fetch.write_tree(root, full, outside)
        old = fetch.tree_path(root, full)[:-len(".tsv.gz")] + ".txt.gz"
        if os.path.exists(old):
            os.remove(old)
        return {"repo": full, "ok": True, "n": len(outside)}
    except (OSError, ValueError, fetch.subprocess.TimeoutExpired) as e:
        return {"repo": full, "ok": False, "error": f"{type(e).__name__}: {e}"[:200]}
    finally:
        shutil.rmtree(cdir, ignore_errors=True)


def main():
    root = sys.argv[1]
    deadline = time.time() + (int(sys.argv[2]) if len(sys.argv) > 2 else 540)
    workers = int(sys.argv[3]) if len(sys.argv) > 3 else 8
    todo = {}
    for rp in glob.glob(os.path.join(root, "repos", "part-*.jsonl")):
        with open(rp) as f:
            for line in f:
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                if r.get("ok") and r.get("commit") and not os.path.exists(fetch.tree_path(root, r["repo"])):
                    todo[r["repo"]] = r["commit"]
    failed_path = os.path.join(root, "relist-failed.jsonl")
    already = set()
    if os.path.exists(failed_path):
        with open(failed_path) as f:
            already = {json.loads(line)["repo"] for line in f if line.strip()}
    work = [(k, v) for k, v in sorted(todo.items()) if k not in already]
    print(f"{time.strftime('%H:%M:%S')} relist: {len(work)} repositories to list again, {len(already)} failed earlier", flush=True)
    n = ok = 0

    def guarded(item):
        return relist(root, *item) if time.time() < deadline else None

    with ThreadPoolExecutor(max_workers=workers) as ex, open(failed_path, "a") as bad:
        for res in ex.map(guarded, work):
            if res is None:
                break
            n += 1
            ok += res["ok"]
            if not res["ok"]:
                bad.write(json.dumps(res) + "\n")
                bad.flush()
            if n % 1000 == 0:
                print(f"{time.strftime('%H:%M:%S')} relisted {n} ({ok} ok)", flush=True)
    print(f"{time.strftime('%H:%M:%S')} relist stop: {n} done this run ({ok} ok), {len(work) - n} left", flush=True)


if __name__ == "__main__":
    main()
