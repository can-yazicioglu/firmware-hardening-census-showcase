"""Collector for firmware build configuration files in public repositories.

Subcommands
  discover <esp|zephyr> <out_dir> [max_slices]   size-sliced code search -> candidates.json
  fetch    <esp|zephyr> <out_dir> <n_repos>      blobless shallow clone, tree listing, config blobs
  meta     <out_dir>                             repository metadata through the search API

Safety
  * refuses to run as root
  * repositories are never checked out and none of their code is executed.
    Only git objects are read (ls-tree, cat-file).
  * the pilot sample is not a random sample. It tests the method.
"""
import json
import os
import random
import re
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # our own src dir
from gh import GitHub

if os.geteuid() == 0:
    sys.exit("refusing to run as root. Use scripts/as_census.sh")

SEED = 20261129
MAX_CFG_PER_REPO = 25
MAX_BLOB_BYTES = 400_000

PROFILES = {
    "esp": {
        "query": "filename:sdkconfig",
        "slices": [(40, 44), (90, 92), (140, 142), (200, 202), (280, 283), (400, 405), (600, 610),
                   (900, 920), (1400, 1450), (2200, 2300), (4000, 4300), (9000, 11000),
                   (20000, 21000), (26000, 26500), (30000, 30400), (34000, 34400), (38000, 38500),
                   (43000, 43600), (48000, 49000), (55000, 57000), (64000, 68000), (75000, 85000)],
        "skip_owners": {"espressif"},
        "is_cfg": re.compile(r"(^|/)sdkconfig(\.defaults[^/]*)?$"),
        # a directory holding all of these files is a vendored copy of the framework
        "tree_markers": ("tools/idf.py", "components/esptool_py/Kconfig.projbuild"),
    },
    "zephyr": {
        "query": "filename:prj.conf",
        "slices": [(20, 22), (40, 41), (60, 61), (80, 81), (100, 101), (130, 131), (160, 162),
                   (200, 202), (250, 253), (300, 303), (380, 385), (480, 488), (600, 612),
                   (800, 820), (1100, 1140), (1600, 1700), (2500, 2800), (4000, 6000)],
        "skip_owners": {"zephyrproject-rtos", "nrfconnect", "zephyrproject"},
        "is_cfg": re.compile(r"(^|/)prj[^/]*\.conf$"),
        "tree_markers": ("scripts/kconfig/kconfig.py", "kernel/Kconfig"),
    },
}


def safe(s):
    return re.sub(r"[^A-Za-z0-9._-]", "_", s)


def discover(kind, out, max_slices):
    p = PROFILES[kind]
    gh = GitHub()
    cands, slices_log = {}, []
    for lo, hi in p["slices"][:max_slices]:
        d = gh.code_search(f"{p['query']} size:{lo}..{hi}")
        if not d:
            print("search failed for slice", lo, hi, flush=True)
            continue
        for it in d.get("items", []):
            rp = it["repository"]
            if rp["owner"]["login"] in p["skip_owners"] or rp.get("fork"):
                continue
            cands.setdefault(rp["full_name"], []).append(it["path"])
        slices_log.append({"lo": lo, "hi": hi, "total_count": d.get("total_count"), "returned": len(d.get("items", []))})
        print(f"slice {lo}..{hi}: total={d.get('total_count')} repos_so_far={len(cands)}", flush=True)
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "candidates.json"), "w") as f:
        json.dump({"kind": kind, "query": p["query"], "slices": slices_log, "repos": cands,
                   "collected_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}, f)
    print("candidate repos:", len(cands))


def git(args, cwd=None, inp=None, timeout=90):
    base = ["git", "-c", "core.hooksPath=/dev/null", "-c", "protocol.file.allow=never",
            "-c", "credential.helper=", "-c", "advice.detachedHead=false"]
    return subprocess.run(base + args, cwd=cwd, input=inp, capture_output=True, timeout=timeout, check=False)


def vendored_prefixes(paths, markers):
    pset, pref, m0 = set(paths), set(), markers[0]
    for q in paths:
        if q == m0 or q.endswith("/" + m0):
            base = q[: -len(m0)]
            if all((base + m) in pset for m in markers):
                pref.add(base)
    return pref


def fetch_one(kind, out, full):
    p = PROFILES[kind]
    cdir = os.path.join(out, "clones", safe(full))
    rec = {"repo": full, "ok": False}
    try:
        if os.path.exists(cdir):
            shutil.rmtree(cdir)
        r = git(["clone", "-q", "--depth", "1", "--filter=blob:none", "--no-checkout", "--no-tags",
                 "--single-branch", f"https://github.com/{full}.git", cdir], timeout=120)
        if r.returncode != 0:
            rec["error"] = "clone: " + r.stderr.decode("utf-8", "replace")[-200:]
            return rec
        rec["commit"] = git(["rev-parse", "HEAD"], cwd=cdir).stdout.decode().strip()
        rec["commit_date"] = git(["log", "-1", "--format=%cI"], cwd=cdir).stdout.decode().strip()
        rec["branch"] = git(["rev-parse", "--abbrev-ref", "HEAD"], cwd=cdir).stdout.decode().strip()
        lt = git(["ls-tree", "-r", "-z", "HEAD"], cwd=cdir).stdout.decode("utf-8", "replace")
        tree = []
        for ent in lt.split("\0"):
            if not ent:
                continue
            head, path = ent.split("\t", 1)
            mode, typ, sha = head.split()
            if typ == "blob":
                tree.append((path, sha, mode))
        paths = [t[0] for t in tree]
        vend = vendored_prefixes(paths, p["tree_markers"])
        cfg = [t for t in tree if p["is_cfg"].search(t[0])]
        kept = [t for t in cfg if not any(t[0].startswith(v) for v in vend)]
        kept.sort()
        if len(kept) > MAX_CFG_PER_REPO:  # deterministic even spread
            step = len(kept) / MAX_CFG_PER_REPO
            kept = [kept[int(i * step)] for i in range(MAX_CFG_PER_REPO)]
        low = [q.lower() for q in paths]
        rec.update({
            "n_files": len(tree), "n_cfg_all": len(cfg), "n_cfg_vendored": len(cfg) - len([t for t in cfg if not any(t[0].startswith(v) for v in vend)]),
            "is_framework_root": "" in vend, "vendored_prefixes": sorted(vend)[:5],
            "has_ci": any(q.startswith(".github/workflows/") or q in (".gitlab-ci.yml", ".travis.yml") for q in paths),
            "has_dependencies_lock": any(q.endswith("dependencies.lock") for q in paths),
            "has_idf_component_yml": any(q.endswith("idf_component.yml") for q in paths),
            "has_west_yml": any(q.endswith("west.yml") for q in paths),
            "has_platformio": any(q.endswith("platformio.ini") for q in paths),
            "has_partitions_csv": any(re.search(r"partitions[^/]*\.csv$", q) for q in low),
            "has_pem_or_key": sum(1 for q in low if q.endswith((".pem", ".key"))),
            "has_kicad_or_gerber": any(q.endswith((".kicad_pcb", ".kicad_sch", ".sch", ".brd", ".gbr")) for q in low),
            "files": [],
        })
        if kept and not rec["is_framework_root"]:
            oids = sorted({t[1] for t in kept})
            git(["-c", "fetch.negotiationAlgorithm=noop", "fetch", "origin", "--no-tags", "--no-write-fetch-head",
                 "--recurse-submodules=no", "--filter=blob:none", "--stdin"], cwd=cdir,
                inp=("\n".join(oids) + "\n").encode(), timeout=120)
            fdir = os.path.join(out, "files", safe(full))
            os.makedirs(fdir, exist_ok=True)
            for path, sha, mode in kept:
                if mode == "120000":  # symlink, skip
                    continue
                c = git(["cat-file", "blob", sha], cwd=cdir, timeout=60)
                if c.returncode != 0 or len(c.stdout) > MAX_BLOB_BYTES:
                    continue
                fn = safe(path)[-150:] + "." + sha[:10]
                with open(os.path.join(fdir, fn), "wb") as f:
                    f.write(c.stdout)
                rec["files"].append({"path": path, "sha": sha, "size": len(c.stdout), "local": os.path.join(safe(full), fn)})
        rec["ok"] = True
    except subprocess.TimeoutExpired:
        rec["error"] = "timeout"
    except (OSError, ValueError, subprocess.SubprocessError) as e:  # keep the run alive, record the failure
        rec["error"] = f"{type(e).__name__}: {e}"[:300]
    finally:
        shutil.rmtree(cdir, ignore_errors=True)  # keep disk small, we store what we need
    return rec


def fetch(kind, out, n):
    with open(os.path.join(out, "candidates.json")) as f:
        cands = json.load(f)["repos"]
    names = sorted(cands)
    random.Random(SEED).shuffle(names)
    names = names[:n]
    done_path = os.path.join(out, "repos.jsonl")
    done = set()
    if os.path.exists(done_path):  # resumable
        with open(done_path) as f:
            done = {json.loads(line)["repo"] for line in f if line.strip()}
    todo = [x for x in names if x not in done]
    print(f"sampled {len(names)}, already done {len(done)}, to do {len(todo)}", flush=True)
    t0, k = time.time(), 0
    with ThreadPoolExecutor(max_workers=6) as ex, open(done_path, "a") as outf:
        for rec in ex.map(lambda x: fetch_one(kind, out, x), todo):
            outf.write(json.dumps(rec) + "\n")
            outf.flush()
            k += 1
            if k % 50 == 0:
                print(f"fetched {k}/{len(todo)} in {time.time() - t0:.0f}s", flush=True)
    print(f"fetch done: {k} repos in {time.time() - t0:.0f}s")


def meta(out):
    gh = GitHub()
    with open(os.path.join(out, "repos.jsonl")) as f:
        names = [json.loads(line)["repo"] for line in f if line.strip()]
    mpath = os.path.join(out, "meta.jsonl")
    have = set()
    if os.path.exists(mpath):
        with open(mpath) as f:
            have = {json.loads(line)["repo"] for line in f if line.strip()}
    todo = [x for x in names if x not in have]
    batches, cur, ln = [], [], 0
    for x in todo:  # the search query is limited to 256 characters
        add = len("repo:" + x) + 1
        if cur and (ln + add > 240 or len(cur) >= 6):
            batches.append(cur)
            cur, ln = [], 0
        cur.append(x)
        ln += add
    if cur:
        batches.append(cur)
    with open(mpath, "a") as outf:
        for i, b in enumerate(batches):
            r = gh.get("/search/repositories", params={"q": " ".join("repo:" + x for x in b) + " fork:true", "per_page": 20}, bucket="search")
            if r is None or r.status_code != 200:
                continue
            outf.writelines(json.dumps({
                "repo": it["full_name"], "stars": it["stargazers_count"], "forks": it["forks_count"],
                "created_at": it["created_at"], "pushed_at": it["pushed_at"], "size_kb": it["size"],
                "archived": it["archived"], "fork": it["fork"], "owner_type": it["owner"]["type"],
                "license": (it.get("license") or {}).get("spdx_id"), "topics": it.get("topics", []),
                "language": it.get("language"), "description": it.get("description")}) + "\n"
                for it in r.json().get("items", []))
            outf.flush()
            if (i + 1) % 20 == 0:
                print(f"meta batches {i + 1}/{len(batches)}", flush=True)
    print("meta done")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "discover":
        discover(sys.argv[2], sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 10**6)
    elif cmd == "fetch":
        fetch(sys.argv[2], sys.argv[3], int(sys.argv[4]))
    elif cmd == "meta":
        meta(sys.argv[2])
    else:
        sys.exit(__doc__)
