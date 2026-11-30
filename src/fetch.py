"""Collect one snapshot of every candidate repository.

usage: fetch.py <census_dir> [max_seconds] [workers]

Reads the candidate repositories from <census_dir>/enum/*/hits.jsonl and, for
each repository not yet done, performs the collection steps frozen in
docs/method-collection.md. The run is resumable.

Safety
  * refuses to run as root
  * no checkout, no hooks, no submodules. Only git objects are read.
  * configuration files are stored in filtered and redacted form
  * build files are never stored. Only a few extracted facts are kept.
"""
import collections
import glob
import gzip
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor

if os.geteuid() == 0:
    sys.exit("refusing to run as root. Use scripts/as_census.sh")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # our own src dir
from redact import filter_config

MAX_BLOBS = 4000
MAX_BLOB_BYTES = 400_000
MAX_PATHS_STORED = 5000
CLONE_TIMEOUT = 120
HISTORY_DEPTH = 5000

ESP_MARK = "components/esptool_py/Kconfig.projbuild"
ESP_MARK_ANY = ("tools/idf.py", "make/project.mk")
ZEPHYR_MARK = "kernel/Kconfig"
ZEPHYR_MARK_ANY = ("scripts/kconfig/kconfig.py", "Kconfig.zephyr")

RE_IDF_CMAKE = re.compile(rb"tools/cmake/project\.cmake")
RE_IDF_MAKE = re.compile(rb"make/project\.mk")
RE_ZEPHYR_FIND = re.compile(rb"find_package\s*\(\s*Zephyr", re.IGNORECASE)
RE_ZEPHYR_BOILER = re.compile(rb"cmake/app/boilerplate\.cmake")
RE_CMAKE_SET = re.compile(
    rb"set\s*\(\s*(SDKCONFIG_DEFAULTS|SDKCONFIG|CONF_FILE|OVERLAY_CONFIG|EXTRA_CONF_FILE|BOARD|IDF_TARGET)\s+([^)]{0,400})\)",
    re.IGNORECASE)
RE_CI_IMAGE = re.compile(
    rb"(espressif/idf(?:-rust)?:[\w.\-]+|zephyrprojectrtos/[\w\-]+:[\w.\-]+|nordicplayground/nrfconnect-sdk:[\w.\-]+"
    rb"|esp_idf_version:\s*[\w.\-]+|ncs[_-]version:\s*[\w.\-]+)")
RE_PIO = re.compile(rb"^\s*(platform|framework|board)\s*=\s*([^\r\n;#]{0,120})", re.MULTILINE)
RE_URL_USERINFO = re.compile(rb"(://)[^/@\s]+@")
RE_SECRET_LINE = re.compile(rb"(?i)(token|password|passwd|secret)")

known_lock = threading.Lock()
known_blobs = set()      # blob hashes already stored or summarised


def sh(args, cwd=None, inp=None, timeout=90, env_extra=None):
    env = dict(os.environ)
    if env_extra:
        env.update(env_extra)
    base = ["git", "-c", "core.hooksPath=/dev/null", "-c", "protocol.file.allow=never", "-c", "credential.helper=", "-c", "gc.auto=0"]
    return subprocess.run(base + args, cwd=cwd, input=inp, capture_output=True, timeout=timeout, check=False, env=env)


def safe(s):
    return re.sub(r"[^A-Za-z0-9._-]", "_", s)


def shard(name):
    return hashlib.sha1(name.encode(), usedforsecurity=False).hexdigest()[:2]


def vendored(paths_set, paths):
    """Return (esp_prefixes, zephyr_prefixes): directories that are a copy of a framework tree."""
    esp, zep = set(), set()
    for p in paths:
        if p == ESP_MARK or p.endswith("/" + ESP_MARK):
            base = p[: -len(ESP_MARK)]
            if any((base + m) in paths_set for m in ESP_MARK_ANY):
                esp.add(base)
        elif p == ZEPHYR_MARK or p.endswith("/" + ZEPHYR_MARK):
            base = p[: -len(ZEPHYR_MARK)]
            if any((base + m) in paths_set for m in ZEPHYR_MARK_ANY):
                zep.add(base)
    return esp, zep


def kind_of(path, dirs_with_main_or_sdkconfig):
    base = path.rsplit("/", 1)[-1]
    low = base.lower()
    if base.startswith("sdkconfig"):
        return "sdkconfig"
    if low.endswith(".conf"):
        return "conf"
    if base == "CMakeLists.txt":
        return "cmake"
    if base == "Makefile":
        d = path[: -len(base)]
        return "makefile" if d in dirs_with_main_or_sdkconfig else None
    if base in ("dependencies.lock", "idf_component.yml", "west.yml", "platformio.ini", ".gitmodules"):
        return base
    if low.endswith(".csv") and "partition" in low:
        return "partcsv"
    if path.startswith(".github/workflows/") and low.endswith((".yml", ".yaml")):
        return "ci"
    return None


PRIORITY = {"sdkconfig": 0, "conf": 1, "dependencies.lock": 2, "idf_component.yml": 2, "west.yml": 2, "platformio.ini": 2,
            ".gitmodules": 2, "partcsv": 3, "makefile": 4, "ci": 5, "cmake": 6}


def summarise(kind, data):
    """Turn a build or metadata file into a small dict of facts. The file itself is not kept."""
    if kind == "cmake":
        return {"idf_project": bool(RE_IDF_CMAKE.search(data)), "zephyr_app": bool(RE_ZEPHYR_FIND.search(data) or RE_ZEPHYR_BOILER.search(data)),
                "zephyr_boilerplate": bool(RE_ZEPHYR_BOILER.search(data)),
                "sets": [[m.group(1).decode().upper(), " ".join(m.group(2).decode("utf-8", "replace").split())[:300]]
                         for m in RE_CMAKE_SET.finditer(data)][:12]}
    if kind == "makefile":
        return {"idf_make_project": bool(RE_IDF_MAKE.search(data))}
    if kind == "ci":
        return {"images": sorted({m.group(1).decode("utf-8", "replace") for m in RE_CI_IMAGE.finditer(data)})[:10]}
    if kind == "platformio.ini":
        return {"keys": [[m.group(1).decode(), m.group(2).decode("utf-8", "replace").strip()[:80]] for m in RE_PIO.finditer(data)][:40]}
    return None


def scrub_text(data):
    """Metadata files kept as text: drop lines that could hold a secret and strip user info from addresses."""
    out = [RE_URL_USERINFO.sub(rb"\1", line) for line in data.splitlines() if not RE_SECRET_LINE.search(line)]
    return b"\n".join(out) + b"\n"


def list_tree(cdir, rev):
    """Read the tree of one commit. Returns the regular files, the submodule entries, the prefixes of
    vendored framework trees and the files outside those trees."""
    lt = sh(["ls-tree", "-r", "-z", rev], cwd=cdir).stdout.decode("utf-8", "replace")
    blobs, links = [], []
    for ent in lt.split("\0"):
        if not ent or "\t" not in ent:
            continue
        meta, path = ent.split("\t", 1)
        mode, typ, sha = meta.split()
        if typ == "blob" and mode != "120000":
            blobs.append((path, sha))
        elif typ == "commit":
            links.append([path, sha])
    paths = [b[0] for b in blobs]
    esp_pref, zep_pref = vendored(set(paths), paths)
    allpref = tuple(sorted(esp_pref | zep_pref))
    outside = [b for b in blobs if not (allpref and b[0].startswith(allpref))] if "" not in allpref else []
    return blobs, links, esp_pref, zep_pref, allpref, outside


def tree_path(root, full):
    return os.path.join(root, "trees", shard(full), safe(full) + ".tsv.gz")


def write_tree(root, full, outside):
    """Store the listing of the files outside vendored trees: blob hash, tab, path. Capped.
    Returns True when the cap cut the listing."""
    path = tree_path(root, full)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = f"{path}.{threading.get_ident()}.tmp"
    with gzip.open(tmp, "wt", encoding="utf-8", errors="replace") as f:
        f.write("\n".join(f"{s}\t{p}" for p, s in outside[:MAX_PATHS_STORED]))
    os.replace(tmp, path)
    return len(outside) > MAX_PATHS_STORED


def clone_wanted(name, done, fail_days, today):
    """Part A section 6: collect a repository that was never tried, or that failed only on earlier days and not yet on
    two different days (the retry on a later day). A repository that failed on two different days stays excluded."""
    if name not in done:
        return True
    if done[name]:
        return False
    days = fail_days.get(name, set())
    return today not in days and len(days) < 2


def collect(root, full):
    cdir = os.path.join(root, "work", safe(full))
    rec = {"repo": full, "ok": False, "t": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    try:
        shutil.rmtree(cdir, ignore_errors=True)
        r = sh(["clone", "-q", "--depth", "1", "--filter=blob:none", "--no-checkout", "--no-tags", "--single-branch",
                f"https://github.com/{full}.git", cdir], timeout=CLONE_TIMEOUT)
        if r.returncode != 0:
            rec["error"] = "clone: " + r.stderr.decode("utf-8", "replace").strip()[-160:]
            return rec
        head = sh(["log", "-1", "--format=%H %cI"], cwd=cdir).stdout.decode().split()
        if len(head) != 2:
            rec["error"] = "empty repository"
            return rec
        rec["commit"], rec["commit_date"] = head
        blobs, links, esp_pref, zep_pref, _allpref, outside = list_tree(cdir, "HEAD")
        rec.update({"n_files": len(blobs), "submodules": links[:50], "esp_tree_prefixes": sorted(esp_pref)[:20], "zephyr_tree_prefixes": sorted(zep_pref)[:20],
                    "framework_root": ("esp" if "" in esp_pref else "zephyr" if "" in zep_pref else None)})
        rec["n_files_outside_vendored"] = len(outside)
        dirs_ms = set()
        for p, _s in outside:
            d, _, base = p.rpartition("/")
            if base.startswith("sdkconfig"):
                dirs_ms.add(d + "/" if d else "")
            if "/main/" in "/" + p:
                top = ("/" + p).split("/main/", 1)[0].lstrip("/")
                dirs_ms.add(top + "/" if top else "")
        wanted = []
        for p, s in outside:
            k = kind_of(p, dirs_ms)
            if k:
                wanted.append((PRIORITY[k], p, s, k))
        wanted.sort()
        rec["n_wanted"] = len(wanted)
        rec["n_dropped_limit"] = max(0, len(wanted) - MAX_BLOBS)
        wanted = wanted[:MAX_BLOBS]
        ext = collections.Counter((p.rsplit("/", 1)[-1].rsplit(".", 1)[-1].lower() if "." in p.rsplit("/", 1)[-1] else "") for p, _s in outside)
        rec["ext_top"] = ext.most_common(25)
        with known_lock:
            need = sorted({s for _pr, _p, s, _k in wanted if s not in known_blobs})
        files, facts_new, dropped_size, missing = [], {}, 0, 0
        if need:
            sh(["-c", "fetch.negotiationAlgorithm=noop", "fetch", "origin", "--no-tags", "--no-write-fetch-head", "--recurse-submodules=no",
                "--filter=blob:none", "--stdin"], cwd=cdir, inp=("\n".join(need) + "\n").encode(), timeout=180)
            out = sh(["cat-file", "--batch"], cwd=cdir, inp=("\n".join(need) + "\n").encode(), timeout=180,
                     env_extra={"GIT_NO_LAZY_FETCH": "1"}).stdout
            pos, content = 0, {}
            while pos < len(out):
                nl = out.find(b"\n", pos)
                if nl < 0:
                    break
                hdr = out[pos:nl].split()
                if len(hdr) == 3 and hdr[1] == b"blob":
                    size = int(hdr[2])
                    content[hdr[0].decode()] = out[nl + 1: nl + 1 + size]
                    pos = nl + 1 + size + 1
                else:  # "<sha> missing"
                    missing += 1
                    pos = nl + 1
            kind_by_sha = {}
            for _pr, _p, s, k in wanted:
                kind_by_sha.setdefault(s, k)
            for s, data in content.items():
                k = kind_by_sha.get(s)
                if len(data) > MAX_BLOB_BYTES:
                    dropped_size += 1
                    continue
                if k in ("sdkconfig", "conf"):
                    text, n_cfg, n_red = filter_config(data)
                    facts_new[s] = {"k": k, "cfg_lines": n_cfg, "redacted": n_red}
                    if n_cfg:
                        store_blob(root, s, text)
                elif k in ("cmake", "makefile", "ci", "platformio.ini"):
                    facts_new[s] = {"k": k, **summarise(k, data)}
                else:
                    facts_new[s] = {"k": k}
                    store_blob(root, s, scrub_text(data))
        for _pr, p, s, k in wanted:
            files.append([p, s, k])
        rec.update({"files": files, "n_fetched": len(facts_new), "n_missing": missing, "n_dropped_size": dropped_size})
        # commit history metadata without trees or blobs
        try:
            sh(["fetch", "-q", "--filter=tree:0", f"--depth={HISTORY_DEPTH}", "--no-tags", "origin"], cwd=cdir, timeout=90)
            lg = sh(["log", "--format=%cI %ae"], cwd=cdir, env_extra={"GIT_NO_LAZY_FETCH": "1"}, timeout=60).stdout.decode("utf-8", "replace").splitlines()
            if lg:
                # author addresses are only counted. They are never stored.
                rec.update({"n_commits": len(lg), "first_commit": lg[-1].split(" ", 1)[0], "history_truncated": len(lg) >= HISTORY_DEPTH,
                            "n_authors": len({ln.split(" ", 1)[1] for ln in lg if " " in ln})})
        except subprocess.TimeoutExpired:
            rec["history_error"] = "timeout"
        # tree listing: paths outside vendored trees, capped
        rec["paths_truncated"] = write_tree(root, full, outside)
        rec["facts"] = facts_new
        rec["ok"] = True
    except subprocess.TimeoutExpired:
        rec["error"] = "timeout"
    except (OSError, ValueError) as e:
        rec["error"] = f"{type(e).__name__}: {e}"[:200]
    finally:
        shutil.rmtree(cdir, ignore_errors=True)
    return rec


def store_blob(root, sha, data):
    d = os.path.join(root, "blobs", sha[:2])
    os.makedirs(d, exist_ok=True)
    path = os.path.join(d, sha)
    if not os.path.exists(path):
        tmp = f"{path}.{threading.get_ident()}.tmp"
        with open(tmp, "wb") as f:
            f.write(data)
        os.replace(tmp, path)


def candidates(root):
    """Non-fork repositories from all enumeration hits, in first seen order."""
    seen, order = set(), []
    for hp in sorted(glob.glob(os.path.join(root, "enum", "*", "hits.jsonl"))):
        with open(hp) as f:
            for line in f:
                try:
                    items = json.loads(line)["items"]
                except (ValueError, KeyError):
                    continue        # a line being written right now
                for it in items:
                    if not it["fork"] and it["repo"] not in seen:
                        seen.add(it["repo"])
                        order.append(it["repo"])
    return order


def main():
    root = sys.argv[1]
    budget = int(sys.argv[2]) if len(sys.argv) > 2 else 540
    workers = int(sys.argv[3]) if len(sys.argv) > 3 else 6
    deadline = time.time() + budget
    os.makedirs(os.path.join(root, "repos"), exist_ok=True)
    done, facts_path = {}, os.path.join(root, "facts.jsonl")
    fail_days = collections.defaultdict(set)      # repository -> days on which a clone failed
    for rp in glob.glob(os.path.join(root, "repos", "part-*.jsonl")):
        with open(rp) as f:
            for line in f:
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                done[r["repo"]] = done.get(r["repo"], False) or r["ok"]
                if not r["ok"]:
                    fail_days[r["repo"]].add(r["t"][:10])
    if os.path.exists(facts_path):
        with open(facts_path) as f:
            for line in f:
                try:
                    known_blobs.add(json.loads(line)["sha"])
                except (ValueError, KeyError):
                    continue
    part = os.path.join(root, "repos", f"part-{int(time.time())}.jsonl")
    n = ok = 0
    t0 = time.time()

    def guarded(name):
        if time.time() > deadline:
            return None
        rec = collect(root, name)
        if not rec["ok"]:
            # part A section 6: a failed or timed out clone is retried once in the same run
            first = rec.get("error")
            rec = collect(root, name)
            rec["attempts"], rec["first_error"] = 2, first
        return rec

    def wanted(name):
        return clone_wanted(name, done, fail_days, time.strftime("%Y-%m-%d", time.gmtime()))

    with ThreadPoolExecutor(max_workers=workers) as ex, open(part, "a") as out, open(facts_path, "a") as fout:
        while time.time() < deadline:
            todo = [c for c in candidates(root) if wanted(c)]
            print(f"{time.strftime('%H:%M:%S')} round: {len(todo)} candidates to collect, {len(done)} done, known blobs {len(known_blobs)}", flush=True)
            if not todo:
                if enumeration_finished(root):
                    print("enumeration finished and every candidate is collected", flush=True)
                    break
                time.sleep(60)      # wait for the enumeration to find more repositories
                continue
            for rec in ex.map(guarded, todo[:3000]):
                if rec is None:
                    break
                facts = rec.pop("facts", {})
                with known_lock:
                    for s, fa in facts.items():
                        if s not in known_blobs:
                            known_blobs.add(s)
                            fout.write(json.dumps({"sha": s, **fa}) + "\n")
                out.write(json.dumps(rec) + "\n")
                done[rec["repo"]] = done.get(rec["repo"], False) or rec["ok"]
                if not rec["ok"]:
                    fail_days[rec["repo"]].add(rec["t"][:10])
                n += 1
                ok += rec["ok"]
                if n % 500 == 0:
                    out.flush()
                    fout.flush()
                    print(f"{time.strftime('%H:%M:%S')} collected {n} ({ok} ok) in {time.time() - t0:.0f}s", flush=True)
            out.flush()
            fout.flush()
    print(f"stop: collected {n} ({ok} ok) in {time.time() - t0:.0f}s", flush=True)


def enumeration_finished(root):
    states = glob.glob(os.path.join(root, "enum", "*", "state.json"))
    if len(states) < 6:
        return False
    for sp in states:
        try:
            with open(sp) as f:
                if not json.load(f).get("finished"):
                    return False
        except (OSError, ValueError):
            return False
    return True


if __name__ == "__main__":
    main()
