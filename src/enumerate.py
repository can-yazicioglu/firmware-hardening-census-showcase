"""Enumerate every file that matches a discovery query on GitHub code search.

usage: enumerate.py <query_id> <out_dir> [max_seconds]

The search API returns at most 1,000 results per query. The file size
qualifier is used to split a query into slices that each stay below that
limit. A slice that cannot be split further (one byte size with more than
1,000 files) is read once and then split by content terms.
Every leaf records the total the API reported and the number of distinct
files retrieved, so coverage can be stated exactly.

The second frame (E3 and Z3) is read as a probability sample of file sizes,
see SAMPLED below and docs/method-collection.md, version 1.2.

The run is resumable. State is kept in <out_dir>/<query_id>/.
"""
import hashlib
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # our own src dir
from gh import GitHub

if os.geteuid() == 0:
    sys.exit("refusing to run as root. Use scripts/as_census.sh")

# Discovery queries. Frozen in docs/method-collection.md.
QUERIES = {
    "E1": 'filename:CMakeLists.txt "tools/cmake/project.cmake"',
    "E2": 'filename:Makefile "make/project.mk"',
    "E3": "filename:sdkconfig",
    "Z1": "filename:CMakeLists.txt find_package Zephyr",
    "Z2": 'filename:CMakeLists.txt "cmake/app/boilerplate.cmake"',
    "Z3": "filename:prj.conf",
}
# Content terms used only to split a single byte size that holds more than 1,000 files (part A section 3).
SPLIT_TERMS = ["main", "VERSION", "set", "include", "project", "components", "test", "example", "app", "src",
               "CONFIG", "y", "n", "ESP32", "WIFI", "BT", "LOG", "SIZE", "esp", "zephyr"]
MAX_TERMS = 8                # part A section 3: a depth of at most eight terms
MAX_FILE_SIZE = 400_000      # code search indexes files below 384 kB
# Second frame: the size axis is cut into bins (every size below 128 bytes is its own bin, and
# each octave above is cut into 128 equal bins). A bin is read when the hash of its first size,
# salted with SAMPLE_SEED, is divisible by the rate. Every file therefore has the same chance.
SAMPLED = {"E3": 10, "Z3": 10}
SAMPLE_SEED = "census-frame2-2026-11-29"
BINS_PER_OCTAVE = 128
PAGE = 100
LIMIT = 1000                 # results reachable per query


def path_terms(extra):
    """The content terms of a slice in the order they were added, with or without NOT.
    For example " NOT main set" gives ["main", "set"]."""
    return [w for w in extra.split() if w != "NOT"]


def next_term(extra):
    """The first term of the fixed list that the slice does not use yet, or None when the slice already
    uses eight terms. Until 2026-11-30 the depth counted every NOT term twice, see the change log of part A."""
    used = path_terms(extra)
    if len(used) >= MAX_TERMS:
        return None
    return next((t for t in SPLIT_TERMS if t not in used), None)


class SearchFailed(Exception):
    """A search request gave no usable answer after all retries."""


def size_bins(max_size=MAX_FILE_SIZE):
    """The fixed bins of the size axis as (lo, hi) pairs, both ends included."""
    bins = [(s, s) for s in range(BINS_PER_OCTAVE)]
    lo = BINS_PER_OCTAVE
    while lo <= max_size:
        width = (1 << (lo.bit_length() - 1)) // BINS_PER_OCTAVE
        bins.append((lo, min(lo + width - 1, max_size)))
        lo += width
    return bins


def sampled_bins(rate, seed=SAMPLE_SEED):
    out = []
    for lo, hi in size_bins():
        h = int(hashlib.sha256(f"{seed}:{lo}".encode()).hexdigest(), 16)
        if h % rate == 0:
            out.append((lo, hi))
    return out


class Enumerator:
    def __init__(self, qid, out_dir, max_seconds):
        self.qid, self.q = qid, QUERIES[qid]
        self.dir = os.path.join(out_dir, qid)
        os.makedirs(self.dir, exist_ok=True)
        self.state_path = os.path.join(self.dir, "state.json")
        self.hits_path = os.path.join(self.dir, "hits.jsonl")
        self.leaves_path = os.path.join(self.dir, "leaves.jsonl")
        self.deadline = time.time() + max_seconds
        self.gh = GitHub(min_interval_code=float(os.environ.get("CENSUS_CODE_INTERVAL", "6.5")))
        self.incomplete = 0
        self.incomplete_at_start = 0
        if os.path.exists(self.state_path):
            with open(self.state_path) as f:
                self.state = json.load(f)
        else:
            first = [[lo, hi, ""] for lo, hi in reversed(sampled_bins(SAMPLED[qid]))] if qid in SAMPLED else [[0, MAX_FILE_SIZE, ""]]
            self.state = {"pending": first, "requests": 0, "started": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "finished": None}
            if qid in SAMPLED:
                self.state["sample"] = {"rate": SAMPLED[qid], "seed": SAMPLE_SEED, "bins_per_octave": BINS_PER_OCTAVE, "bins": len(first)}
        self.hits = open(self.hits_path, "a")  # noqa: SIM115  kept open for the whole run
        self.leaves = open(self.leaves_path, "a")  # noqa: SIM115

    def save(self):
        tmp = self.state_path + ".tmp"
        with open(tmp, "w") as f:
            json.dump(self.state, f)
        os.replace(tmp, self.state_path)

    def search(self, lo, hi, extra, page=1, order=None):
        """One search request. Raises SearchFailed when no usable answer comes back, so that
        the caller retries the whole slice later and never records a partial leaf."""
        params = {"q": f"{self.q} size:{lo}..{hi}{extra}", "per_page": PAGE, "page": page}
        if order:
            params.update({"sort": "indexed", "order": order})
        last = None
        for _attempt in range(4):
            r = self.gh.get("/search/code", params=params, bucket="code")
            self.state["requests"] += 1
            if r is None:
                raise SearchFailed(f"no response for size {lo}..{hi} page {page}")
            if r.status_code == 422 and page > 1:
                return {"items": [], "total_count": 0}      # past the last reachable result
            if r.status_code != 200:
                raise SearchFailed(f"http {r.status_code} for size {lo}..{hi} page {page}")
            d = r.json()
            if d.get("incomplete_results"):
                last = d
                time.sleep(3)
                continue
            return d
        self.incomplete += 1
        return last

    def emit(self, d, lo, hi, extra, page, order):
        items = [{"repo": it["repository"]["full_name"], "repo_id": it["repository"]["id"], "fork": it["repository"].get("fork", False),
                  "owner_type": it["repository"]["owner"].get("type"), "path": it["path"], "sha": it["sha"]} for it in d.get("items", [])]
        self.hits.write(json.dumps({"lo": lo, "hi": hi, "extra": extra, "page": page, "order": order, "total": d.get("total_count"), "items": items}) + "\n")
        self.hits.flush()
        return {(it["repo"], it["path"], it["sha"]) for it in items}

    def read_pages(self, first, lo, hi, extra, order=None):
        seen = self.emit(first, lo, hi, extra, 1, order)
        total = min(first.get("total_count", 0), LIMIT)
        page = 2
        while (page - 1) * PAGE < total:
            d = self.search(lo, hi, extra, page, order)
            if not d.get("items"):
                break
            seen |= self.emit(d, lo, hi, extra, page, order)
            page += 1
        return seen

    def leaf(self, lo, hi, extra, total, got, kind):
        rec = {"lo": lo, "hi": hi, "extra": extra, "total": total, "retrieved": got, "kind": kind}
        if self.incomplete > self.incomplete_at_start:
            # answers still flagged incomplete after four tries, kept for this leaf (part A section 3)
            rec["incomplete_answers_kept"] = self.incomplete - self.incomplete_at_start
        self.leaves.write(json.dumps(rec) + "\n")
        self.leaves.flush()

    def step(self, lo, hi, extra, parent_total=None):
        self.incomplete_at_start = self.incomplete
        d = self.search(lo, hi, extra)
        total = d.get("total_count", 0)
        if total == 0:
            self.leaf(lo, hi, extra, 0, 0, "empty")
        elif total <= LIMIT:
            got = self.read_pages(d, lo, hi, extra)
            self.leaf(lo, hi, extra, total, len(got), "full")
        elif lo < hi:
            mid = (lo + hi) // 2
            self.state["pending"].extend([[mid + 1, hi, extra], [lo, mid, extra]])
        else:
            # one byte size with more than 1,000 files: one read, then content terms
            term = next_term(extra)
            if parent_total is not None and total >= 0.98 * parent_total:
                # The term did not divide the slice. It holds the files the parent slice already
                # read, so it is not read again. The next term is tried.
                got, kind = set(), "overflow-same-as-parent"
            else:
                # The search interface ignores the sort parameter (the sorted reads of five sizes returned
                # exactly the files of the default order), so the slice is read once.
                got = self.read_pages(d, lo, hi, extra)
                kind = "overflow"
            if (kind != "overflow" or len(got) < total) and term is not None:
                self.state["pending"].extend([[lo, hi, f"{extra} NOT {term}", total], [lo, hi, f"{extra} {term}", total]])
                self.leaf(lo, hi, extra, total, len(got), kind + "-split")
            else:
                self.leaf(lo, hi, extra, total, len(got), kind)

    def run(self):
        n, failures = 0, 0
        while self.state["pending"] and time.time() < self.deadline:
            entry = self.state["pending"].pop()
            lo, hi, extra = entry[:3]
            try:
                self.step(lo, hi, extra, entry[3] if len(entry) > 3 else None)
                failures = 0
            except SearchFailed as e:
                # part A section 6: a leaf that errors is retried at the end of the run. The pending list is worked
                # from its end, so the slice goes to its start. Wait, and stop after ten failures in a row.
                self.state["pending"].insert(0, entry)
                self.save()
                failures += 1
                print(f"{self.qid}: {e}. retry {failures}", flush=True)
                if failures >= 10:
                    print(f"{self.qid}: ten failures in a row, stopping this run", flush=True)
                    break
                time.sleep(60)
                continue
            n += 1
            self.save()
            if n % 25 == 0:
                print(f"{self.qid}: slices done this run {n}, pending {len(self.state['pending'])}, requests {self.state['requests']}", flush=True)
        if not self.state["pending"] and not self.state["finished"]:
            self.state["finished"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
            self.save()
        print(f"{self.qid}: stop. pending {len(self.state['pending'])}, requests {self.state['requests']}, "
              f"incomplete answers kept {self.incomplete}, finished {self.state['finished']}", flush=True)


if __name__ == "__main__":
    Enumerator(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 540).run()
