"""Enumeration summary and coverage estimate of the first frame (method part A, sections 2 and 3).

usage: coverage.py <census_dir> <analysis_dir> <upstream_dir>

For every discovery query: requests, leaves by kind, the total the search reported
over all size slices, the distinct files and repositories retrieved, and the
share of reported files that were retrieved. For the sampled second frame (E3,
Z3): among the repositories it found that hold a project of its framework that
is not an unchanged upstream copy, the share that the first frame also found.
That share is the estimate fixed in part A (section 2). Both frames use the same index, so a
repository that the index misses is missed by both, and the estimate describes coverage among
indexed repositories. Its interval is a percentile bootstrap over the sampled size bins, which
are the clusters of the sample. A repository whose files lie in k sampled bins counts 1/k in each
of them, so that a replicate is the same statistic as the estimate (erratum of 2026-11-30, part A).

Design weighted estimate (correction of 2026-11-30, part A): a repository whose matching files
span m bins of the whole axis is sampled with probability about 1 - 0.9^m, so the sample holds
too many repositories with many configuration files, which the first frame finds more often. The
multiplicity estimator (each repository counts 1/m in each sampled bin that holds one of its
files) is unbiased for totals under the bin sample, and its bin sums give the same bootstrap.
m comes from the sizes of the repository's matching files at the pinned commit
(tools/fetch_sizes.py). Checks: the bins of the hits agree with the sizes, and 10 times the
weighted count of repositories that the first frame found is compared with the count of first
frame repositories that hold a matching file (a second method, rule 4.5).
Writes <analysis_dir>/coverage.json and <analysis_dir>/frame2_weights.json (k, m and the
design weight k/m of every repository of the sample).
"""
import bisect
import collections
import glob
import gzip
import hashlib
import json
import os
import re
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # our own src dir
import enumerate as enumeration  # the sampled bins of the second frame are defined there

if os.geteuid() == 0:
    sys.exit("refusing to run as root. Use scripts/as_census.sh")

FIRST = {"esp": ("E1", "E2"), "zephyr": ("Z1", "Z2")}
SECOND = {"esp": "E3", "zephyr": "Z3"}
TERMS = {"E3": "sdkconfig", "Z3": "prj.conf"}   # the file name term of each second frame query (tools/fetch_sizes.py)
INDEX_LIMIT = 384 * 1024                         # code search indexes smaller files only
SEED = 20261129


def bin_bootstrap(links, f, sample_bins, rng, n_boot=2000):
    """Ratio of weighted sums over the sampled bins with a percentile bootstrap over the bins.
    links: (repository, bin, weight) for every sampled bin that holds a file of the repository. f: repository -> 0 or 1.
    Each replicate draws as many bins as were sampled, with replacement, and sums the bins it drew."""
    pos = {b: i for i, b in enumerate(sample_bins)}
    num, den = np.zeros(len(sample_bins)), np.zeros(len(sample_bins))
    for r, b, w in links:
        den[pos[b]] += w
        num[pos[b]] += w * f[r]
    share = float(num.sum() / den.sum())
    counts = rng.multinomial(len(sample_bins), np.full(len(sample_bins), 1.0 / len(sample_bins)), size=n_boot)
    d = counts @ den
    boot = (counts @ num)[d > 0] / d[d > 0]
    return share, [float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5))], float(den.sum())


def coverage_estimate(found, first, bins_of, sample_bins, rng, n_boot=2000):
    """Share of the qualifying repositories of the sample that the first frame also found (part A section 2), with a
    percentile bootstrap over the sampled bins. bins_of maps a repository to the sampled bins (their first sizes)
    that hold its files. A repository in k sampled bins counts 1/k in each, so the full sample gives the share."""
    f = {r: int(r in first) for r in found}
    links = [(r, b, 1.0 / len(bins_of[r])) for r in found for b in bins_of[r]]
    share, ci, _ = bin_bootstrap(links, f, sample_bins, rng, n_boot)
    if abs(share - sum(f.values()) / len(found)) > 1e-9:
        sys.exit("coverage: the split weights do not reproduce the share of the sample")
    return {"share": share, "ci": ci, "ci_method": "bootstrap over sampled bins, a repository in k sampled bins counts 1/k in each",
            "bins_with_qualifying": len({b for r in found for b in bins_of[r]})}


def load_sizes(census, q):
    """Latest size record of each repository (tools/fetch_sizes.py), or an empty dict."""
    out = {}
    path = os.path.join(census, "sizes", q + ".jsonl")
    if os.path.exists(path):
        with open(path) as fh:
            for line in fh:
                rec = json.loads(line)
                if "error" not in rec or rec["repo"] not in out:
                    out[rec["repo"]] = rec
    return out


def design_weighted(found, first, bins_of, sample_bins, sizes, rate, rng, n_boot=2000, paths_of=None):
    """Multiplicity estimate of the coverage: a repository with matching files in m bins of the axis counts 1/m in
    each sampled bin that holds one of its files. Repositories without sizes keep m = k (counted, reported)."""
    starts = [lo for lo, _hi in enumeration.size_bins()]
    sampled = set(sample_bins)
    paths_of = paths_of or collections.defaultdict(set)
    m, k, no_sizes, over_cap = {}, {}, 0, 0
    obs_links = obs_links_in_sizes = pred_links = pred_links_observed = 0
    for r in found:
        obs = bins_of[r]
        k[r] = len(obs)
        rec = sizes.get(r)
        if not rec or "error" in rec:
            no_sizes += 1
            m[r] = len(obs)
            continue
        over_cap += rec["n_matching"] > len(rec["files"])
        allb = {starts[bisect.bisect_right(starts, sz) - 1] for _p, _sha, sz in rec["files"] if sz is not None and sz < INDEX_LIMIT}
        obs_links += len(obs)
        obs_links_in_sizes += len(obs & allb)
        pred = allb & sampled
        pred_links += len(pred)
        pred_links_observed += len(pred & obs)
        m[r] = len(allb | obs)
    f = {r: int(r in first) for r in found}
    links = [(r, b, 1.0 / m[r]) for r in found for b in bins_of[r]]
    share, ci, den = bin_bootstrap(links, f, sample_bins, rng, n_boot)
    weights = {r: {"k": k[r], "m": m[r], "w": k[r] / m[r]} for r in found}
    # calibration: the weighted count of sampled repositories that the first frame found estimates how many first frame
    # repositories hold a matching file. Its bootstrap interval, and the count that the plain sample would imply.
    calib = count_interval([(r, b, w) for r, b, w in links if f[r]], sample_bins, rate, rng, n_boot)
    plain_first = rate * sum(1.0 / k[r] * len(bins_of[r]) for r in found if f[r])
    # variant: the search does not return every copy of a file that several repositories hold. Return rates by the
    # number of sampled repositories that hold the same blob are measured in the sampled bins, and each bin outside the
    # sample counts with the chance that at least one of the repository's files in it would be returned.
    vis, holders = visibility_rates(found, paths_of, sizes, sampled, starts)
    m_vis = {r: expected_visible_bins(sizes.get(r), bins_of[r], sampled, starts, vis, holders) for r in found}
    share_v, ci_v, _ = bin_bootstrap([(r, b, 1.0 / m_vis[r]) for r in found for b in bins_of[r]], f, sample_bins, rng, n_boot)
    dist = collections.Counter(min(v, 10) for v in m.values())
    # plain share of the sample found by the first frame, by the number of bins a repository's files span
    by_m = {}
    for label, sel in (("1", lambda x: x == 1), ("2", lambda x: x == 2), ("3+", lambda x: x >= 3)):
        group = [r for r in found if sel(m[r])]
        by_m[label] = {"repositories": len(group), "share_found_by_first_frame": (sum(f[r] for r in group) / len(group)) if group else None}
    return {"share": share, "ci": ci, "repositories_with_sizes": len(found) - no_sizes, "repositories_without_sizes": no_sizes,
            "repositories_over_file_cap": over_cap, "m_distribution": {("10+" if a == 10 else str(a)): n for a, n in sorted(dist.items())},
            "by_bins_spanned": by_m,
            "estimated_repositories": rate * den, "estimated_repositories_found_by_first_frame": rate * share * den,
            "estimated_repositories_found_by_first_frame_ci": calib, "plain_sample_implied_first_frame_repositories": plain_first,
            "visibility_variant": {"share": share_v, "ci": ci_v, "return_rate_by_copies": vis},
            "links_check": {"observed_links": obs_links, "observed_links_in_sizes": obs_links_in_sizes,
                            "predicted_sampled_links": pred_links, "predicted_sampled_links_observed": pred_links_observed}}, weights


def count_interval(links, sample_bins, rate, rng, n_boot=2000):
    """Percentile bootstrap over the sampled bins of rate times a weighted count."""
    pos = {b: i for i, b in enumerate(sample_bins)}
    tot = np.zeros(len(sample_bins))
    for _r, b, w in links:
        tot[pos[b]] += w
    counts = rng.multinomial(len(sample_bins), np.full(len(sample_bins), 1.0 / len(sample_bins)), size=n_boot)
    boot = rate * (counts @ tot)
    return [float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5))]


def copy_class(n):
    return "1" if n == 1 else "2-4" if n <= 4 else "5+"


def visibility_rates(found, paths_of, sizes, sampled, starts):
    """Share of the matching files in sampled bins that the search returned (the path is among the hits of the
    repository), by the number of sampled repositories that hold the same blob (1, 2 to 4, 5 or more).
    Returns the rates and the number of holders of every blob."""
    holders = collections.defaultdict(set)
    for r, rec in sizes.items():
        for _p, sha, _sz in rec.get("files", []):
            holders[sha].add(r)
    tot, got = collections.Counter(), collections.Counter()
    for r in found:
        rec = sizes.get(r)
        if not rec or "error" in rec:
            continue
        for _p, sha, sz in rec["files"]:
            if sz is None or sz >= INDEX_LIMIT:
                continue
            b = starts[bisect.bisect_right(starts, sz) - 1]
            if b in sampled:
                c = copy_class(len(holders[sha]))
                tot[c] += 1
                got[c] += _p in paths_of[r]
    return {c: got[c] / tot[c] for c in tot}, {sha: len(v) for sha, v in holders.items()}


def expected_visible_bins(rec, obs, sampled, starts, vis, holders):
    """Observed sampled bins plus, for every other bin of the axis that holds files of the repository, the chance that
    the search returns at least one of them (return rates from visibility_rates)."""
    if not rec or "error" in rec:
        return float(len(obs))
    by_bin = collections.defaultdict(list)
    for _p, sha, sz in rec["files"]:
        if sz is not None and sz < INDEX_LIMIT:
            by_bin[starts[bisect.bisect_right(starts, sz) - 1]].append(vis[copy_class(holders.get(sha, 1))])
    out = float(len(obs))
    for b, rates in by_bin.items():
        if b not in sampled and b not in obs:
            out += 1.0 - float(np.prod([1.0 - x for x in rates]))
    return max(out, 1.0)


def first_frame_with_matching_file(census, first, holds, term):
    """Second method for the calibration check: first frame repositories that hold a project and, in the stored tree
    listing (files outside vendored framework trees), a file whose base name holds the query's term."""
    n = 0
    for r in first & holds:
        safe = re.sub(r"[^A-Za-z0-9._-]", "_", r)
        shard = hashlib.sha1(r.encode(), usedforsecurity=False).hexdigest()[:2]
        path = os.path.join(census, "trees", shard, safe + ".tsv.gz")
        if not os.path.exists(path):
            continue
        with gzip.open(path, "rt", encoding="utf-8", errors="replace") as fh:
            if any(term in line.rstrip("\n").split("\t", 1)[-1].rsplit("/", 1)[-1].lower() for line in fh):
                n += 1
    return n


def main():
    census, adir, upstream = sys.argv[1:4]
    out = {"queries": {}}
    repos_by_query = {}
    bins_by_repo = collections.defaultdict(lambda: collections.defaultdict(set))
    paths_by_repo = collections.defaultdict(lambda: collections.defaultdict(set))
    for qdir in sorted(glob.glob(os.path.join(census, "enum", "*"))):
        q = os.path.basename(qdir)
        with open(os.path.join(qdir, "state.json")) as f:
            st = json.load(f)
        leaves = []
        if os.path.exists(os.path.join(qdir, "leaves.jsonl")):
            with open(os.path.join(qdir, "leaves.jsonl")) as f:
                leaves = [json.loads(line) for line in f]
        sample = st.get("sample")
        starts = [lo for lo, _hi in enumeration.sampled_bins(sample["rate"], sample["seed"])] if sample else []
        files, repos = set(), set()
        files_by_size = collections.defaultdict(set)      # files found in ranges of a single byte size
        with open(os.path.join(qdir, "hits.jsonl")) as f:
            for line in f:
                try:
                    h = json.loads(line)
                except ValueError:
                    continue
                for it in h["items"]:
                    if it["fork"]:
                        continue
                    files.add((it["repo"], it["path"]))
                    repos.add(it["repo"])
                    if h["lo"] == h["hi"]:
                        files_by_size[h["lo"]].add((it["repo"], it["path"]))
                    if starts:
                        # the sampled bin that holds this slice (a bin read in parts holds all its parts)
                        bins_by_repo[q][it["repo"]].add(starts[bisect.bisect_right(starts, h["lo"]) - 1])
                        paths_by_repo[q][it["repo"]].add(it["path"])
        reported = sum(leaf["total"] for leaf in leaves if leaf["extra"] == "")
        out["queries"][q] = {"requests": st["requests"], "started": st.get("started"), "finished": st.get("finished"), "pending_slices": len(st["pending"]),
                             "leaves": dict(collections.Counter(leaf["kind"] for leaf in leaves)), "reported_files": reported,
                             "retrieved_files": len(files), "file_coverage": (len(files) / reported) if reported else None,
                             "repositories": len(repos), "sample": st.get("sample")}
        # single byte sizes with more files than the search returns: how much of what was missed sits there
        big = [leaf for leaf in leaves if leaf["extra"] == "" and leaf["lo"] == leaf["hi"] and leaf["total"] > 1000]
        # (the reported totals are estimates and are sometimes below what is retrieved, so coverage is given inside and outside them)
        rep_in = sum(leaf["total"] for leaf in big)
        got_in = sum(len(files_by_size[leaf["lo"]]) for leaf in big)
        rep_out, got_out = reported - rep_in, len(files) - got_in
        out["queries"][q]["single_sizes_over_1000"] = {
            "sizes": len(big), "smallest_size": min((leaf["lo"] for leaf in big), default=None),
            "largest_size": max((leaf["lo"] for leaf in big), default=None), "reported_files": rep_in, "retrieved_files": got_in,
            "file_coverage_inside": (got_in / rep_in) if rep_in else None,
            "file_coverage_outside": (got_out / rep_out) if rep_out else None}
        repos_by_query[q] = repos
    # repositories that hold a project of each framework that is not an unchanged upstream copy. A copy of another
    # repository's project counts: the repository qualifies, whether or not its project is a duplicate.
    holds = collections.defaultdict(set)
    with open(os.path.join(adir, "projects.jsonl")) as f:
        for line in f:
            p = json.loads(line)
            if not p["upstream_copy"]:
                holds[p["framework"]].add(p["repo"])
    rng = np.random.default_rng(SEED)
    out["coverage"] = {}
    weights = {}
    for fw, q2 in SECOND.items():
        if q2 not in repos_by_query:
            continue
        first = set().union(*(repos_by_query.get(q, set()) for q in FIRST[fw]))
        found = sorted(r for r in repos_by_query[q2] if r in holds[fw])
        if not found:
            out["coverage"][fw] = {"qualifying_repositories_in_sample": 0}
            continue
        # every sampled bin is a cluster, also a bin without a qualifying repository (it still counts in the draw)
        sample_bins = [lo for lo, _hi in enumeration.sampled_bins(enumeration.SAMPLED[q2], enumeration.SAMPLE_SEED)]
        bins_of = {r: bins_by_repo[q2][r] for r in found}
        est = coverage_estimate(found, first, bins_of, sample_bins, rng)
        out["coverage"][fw] = {"qualifying_repositories_in_sample": len(found), "also_in_first_frame": sum(1 for r in found if r in first),
                               **est, "bins_sampled": len(sample_bins), "note": "coverage among repositories that code search indexes"}
        sizes = load_sizes(census, q2)
        if sizes:
            dw, w = design_weighted(found, first, bins_of, sample_bins, sizes, enumeration.SAMPLED[q2], rng, paths_of=paths_by_repo[q2])
            dw["first_frame_repositories_with_matching_file"] = first_frame_with_matching_file(census, first, holds[fw], TERMS[q2])
            out["coverage"][fw]["design_weighted"] = dw
            weights[q2] = w
    tags = {}
    for p in sorted(glob.glob(os.path.join(upstream, "*.tags.tsv"))):
        with open(p) as f:
            tags[os.path.basename(p)[: -len(".tags.tsv")]] = sum(1 for line in f if line.strip())
    out["upstream_tags"] = tags
    out["upstream_tags_total"] = sum(tags.values())
    with open(os.path.join(adir, "coverage.json"), "w") as f:
        json.dump(out, f, indent=1)
    if weights:
        with open(os.path.join(adir, "frame2_weights.json"), "w") as f:
            json.dump(weights, f)
    print(json.dumps({q: {k: v[k] for k in ("requests", "reported_files", "retrieved_files", "repositories")} for q, v in out["queries"].items()}))
    print(json.dumps(out["coverage"]), "upstream tags", out["upstream_tags_total"])


if __name__ == "__main__":
    main()
