"""Check the study's own statistics code against reference libraries and independent code (rule 4.8).

usage: selftest_stats.py

Each check compares a function of src/estimate.py with a reference that does not share its code:
SciPy or statsmodels where they compute the same quantity, else a plain loop written here.

1. Weighted share with one project per owner and weight one equals the plain proportion.
2. Owner bootstrap on such data agrees with the percentile bootstrap of SciPy and lies close to the Wilson interval.
3. Clustered data with unequal weights: the share and its interval equal an independent loop over the same
   bootstrap draws, at exactly the 2.5 and 97.5 percentiles. A 90% interval and an interval that ignores the
   weights are both detected (two mutants).
4. The draws are owner resamples: every replicate draws as many owners as there are, with equal chances.
5. Small count branch equals the Clopper-Pearson interval of statsmodels.
6. Two projects of one repository weigh as one repository.
7. H2: Wilcoxon signed rank test, matched pairs rank biserial and pooled rate intervals against hand computations.
8. H3: the bootstrap p value of a clear difference is at the floor, and of no difference is large.
9. Trend test: statsmodels matches the Cochran-Armitage formula by hand, with its sign.
10. Clustered logistic regression of H5 (estimate.h5_fit): standard errors equal a sandwich estimate by hand.
11. Coverage of the first frame: share, and the bootstrap over sampled bins with distinct repositories.
12. Holm correction: statsmodels matches the step down rule by hand.
13. Negative test: a wrong expectation is detected.
Exit code 1 on any failure.
"""
import bisect
import os
import sys

import numpy as np
from scipy import stats
from statsmodels.stats.contingency_tables import Table
from statsmodels.stats.multitest import multipletests
from statsmodels.stats.proportion import proportion_confint

if os.geteuid() == 0:
    sys.exit("refusing to run as root. Use scripts/as_census.sh")

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import estimate


def loop_bootstrap(frame, rows, level=0.95, use_weights=True):
    """Independent percentile interval of a weighted share: replicate b gives every owner the weight of its draw count."""
    num = {o: 0.0 for o in frame.owners}
    den = {o: 0.0 for o in frame.owners}
    for r in rows:
        w = r["w"] if use_weights else 1.0
        den[r["owner"]] += w
        num[r["owner"]] += w * r["e"]
    reps = []
    for b in range(frame.draws.shape[0]):
        nb = db = 0.0
        for o, i in frame.idx.items():
            c = float(frame.draws[b, i])
            if use_weights:
                nb += c * num[o]
                db += c * den[o]
            else:      # mutant: every owner counts once, whatever its projects weigh
                nb += c * (num[o] / den[o] if den[o] else 0.0)
                db += c * (1.0 if den[o] else 0.0)
        if db > 0:
            reps.append(nb / db)
    a = (1 - level) / 2
    return float(np.percentile(reps, 100 * a)), float(np.percentile(reps, 100 * (1 - a)))


def main():
    bad = 0

    def check(name, ok, detail=""):
        nonlocal bad
        bad += not ok
        print(f"{'PASS' if ok else 'FAIL'} {name}{': ' + detail if detail else ''}")

    rng = np.random.default_rng(7)
    n = 2000
    events = rng.random(n) < 0.3
    rows = [{"owner": f"o{i}", "repo": f"o{i}/r", "w": 1.0, "e": bool(events[i])} for i in range(n)]
    frame = estimate.Frame(rows)
    got = frame.share((r, True, r["e"]) for r in rows)
    k = int(events.sum())
    check("weighted share equals the plain proportion", abs(got["share"] - k / n) < 1e-12, f"{got['share']:.6f} against {k / n:.6f}")
    ref = stats.bootstrap((events.astype(float),), np.mean, n_resamples=2000, method="percentile", random_state=np.random.default_rng(11)).confidence_interval
    check("owner bootstrap agrees with the SciPy percentile bootstrap", abs(got["ci"][0] - ref.low) < 0.006 and abs(got["ci"][1] - ref.high) < 0.006,
          f"ours {got['ci'][0]:.4f} to {got['ci'][1]:.4f}, SciPy {ref.low:.4f} to {ref.high:.4f}")
    wl, wh = proportion_confint(k, n, method="wilson")
    check("owner bootstrap lies close to the Wilson interval", abs(got["ci"][0] - wl) < 0.006 and abs(got["ci"][1] - wh) < 0.006,
          f"Wilson {wl:.4f} to {wh:.4f}")

    # 3. clustered data: owners with one to six repositories, repositories with one to four projects, events that
    # depend on the owner, so that clustering and weights both matter
    crng = np.random.default_rng(23)
    crow = []
    for o in range(300):
        p_owner = crng.beta(1, 3)
        for rr in range(int(crng.integers(1, 7))):
            nproj = int(crng.integers(1, 5))
            for _ in range(nproj):
                crow.append({"owner": f"c{o}", "repo": f"c{o}/r{rr}", "w": 1.0 / nproj, "e": bool(crng.random() < p_owner)})
    cframe = estimate.Frame(crow)
    cgot = cframe.share((r, True, r["e"]) for r in crow)
    wsum = sum(r["w"] for r in crow)
    whand = sum(r["w"] * r["e"] for r in crow) / wsum
    lo95, hi95 = loop_bootstrap(cframe, crow)
    check("clustered weighted share equals the hand computed weighted share", abs(cgot["share"] - whand) < 1e-9, f"{cgot['share']:.6f} against {whand:.6f}")
    check("clustered interval equals an independent loop over the same draws (2.5 and 97.5 percentiles)",
          cgot["ci_method"] == "owner_bootstrap" and abs(cgot["ci"][0] - lo95) < 1e-5 and abs(cgot["ci"][1] - hi95) < 1e-5,
          f"ours {cgot['ci'][0]:.5f} to {cgot['ci'][1]:.5f}, loop {lo95:.5f} to {hi95:.5f}")
    lo90, hi90 = loop_bootstrap(cframe, crow, level=0.90)
    check("mutant: a 90% interval would be detected", abs(cgot["ci"][0] - lo90) > 1e-4 or abs(cgot["ci"][1] - hi90) > 1e-4,
          f"90% loop {lo90:.5f} to {hi90:.5f}")
    lou, hiu = loop_bootstrap(cframe, crow, use_weights=False)
    check("mutant: an interval that ignores the weights would be detected", abs(cgot["ci"][0] - lou) > 1e-4 or abs(cgot["ci"][1] - hiu) > 1e-4,
          f"unweighted loop {lou:.5f} to {hiu:.5f}")

    # 4. the draws
    sums = cframe.draws.sum(axis=1)
    means = cframe.draws.mean(axis=0)
    check("every replicate draws as many owners as there are", bool(np.all(sums == len(cframe.owners))), f"{sums.min()} to {sums.max()}")
    check("every owner has the same chance (mean draw count near one)", abs(float(means.mean()) - 1) < 1e-6 and float(means.std()) < 0.1,
          f"mean {means.mean():.4f}, spread {means.std():.4f}")

    rows3 = [{"owner": f"o{i}", "repo": f"o{i}/r", "w": 1.0, "e": i < 3} for i in range(400)]
    got3 = estimate.Frame(rows3).share((r, True, r["e"]) for r in rows3)
    cl, ch = proportion_confint(3, 400, method="beta")
    check("small counts use the exact interval of statsmodels", got3["ci_method"] == "clopper_pearson_on_owners" and abs(got3["ci"][0] - cl) < 1e-12
          and abs(got3["ci"][1] - ch) < 1e-12, f"{got3['ci'][0]:.6f} to {got3['ci'][1]:.6f}")

    rows4 = [{"owner": "a", "repo": "a/x", "w": 0.5, "e": True}, {"owner": "a", "repo": "a/x", "w": 0.5, "e": False},
             {"owner": "b", "repo": "b/y", "w": 1.0, "e": False}]
    got4 = estimate.Frame(rows4).share((r, True, r["e"]) for r in rows4)
    check("two projects of one repository weigh as one repository", abs(got4["share"] - 0.25) < 1e-12, f"{got4['share']}")

    # 7. H2 on sixteen owners with two projects each. Item A has an unsafe default and item B a safe one.
    # hard[i] of the owner's two projects harden A, weak[i] weaken B.
    cat = {"items": [{"id": "A", "tier": 1}, {"id": "B", "tier": 1}]}
    hard = [1, 0, 0, 0, 0, 2, 0, 1, 0, 0, 0, 0, 1, 0, 0, 2]
    weak = [0, 1, 1, 2, 1, 0, 1, 0, 2, 1, 1, 0, 1, 2, 1, 0]
    h2rows = []
    for i in range(16):
        for j in range(2):
            dep_a = "hardening" if j < hard[i] else "none"
            dep_b = "weakening" if j < weak[i] else "none"
            h2rows.append({"owner": f"h{i}", "repo": f"h{i}/r", "w": 0.5,
                           "items": {"A": ["x", dep_a == "hardening", "x", False, dep_a], "B": ["x", dep_b != "weakening", "x", True, dep_b]}})
    hframe = estimate.Frame(h2rows)
    got_h2 = estimate.h2(h2rows, cat, hframe)
    diffs = np.array([weak[i] / 2 - hard[i] / 2 for i in range(16)])
    nz = diffs[diffs != 0]
    ref_w = stats.wilcoxon(nz, alternative="two-sided", zero_method="wilcox")
    ranks = stats.rankdata(np.abs(nz))
    r_hand = (ranks[nz > 0].sum() - ranks[nz < 0].sum()) / ranks.sum()
    check("H2 runs its test on the hand made data", "p" in got_h2, f"{len(nz)} owners with a non zero difference")
    check("H2 Wilcoxon p equals SciPy on the hand made differences", abs(got_h2.get("p", -1) - ref_w.pvalue) < 1e-12,
          f"{got_h2.get('p', float('nan')):.6f} against {ref_w.pvalue:.6f}")
    check("H2 rank biserial equals the hand computation", abs(got_h2.get("rank_biserial", -9) - r_hand) < 1e-12,
          f"{got_h2.get('rank_biserial', float('nan')):.4f} against {r_hand:.4f}")
    counts_ok = got_h2.get("owners_weakening_rate_higher") == int((nz > 0).sum()) and got_h2.get("owners_hardening_rate_higher") == int((nz < 0).sum())
    check("H2 owner counts", counts_ok, f"{got_h2.get('owners_weakening_rate_higher')} and {got_h2.get('owners_hardening_rate_higher')}")
    check("H2 pooled rates", abs(got_h2["pooled_hardening_rate"] - sum(hard) / 32) < 1e-12 and abs(got_h2["pooled_weakening_rate"] - sum(weak) / 32) < 1e-12)
    # pooled rate interval by an independent loop over the same draws
    reps = []
    for b in range(hframe.draws.shape[0]):
        hn = hd = 0.0
        for i in range(16):
            c = float(hframe.draws[b, hframe.idx[f"h{i}"]])
            hn += c * hard[i]
            hd += c * 2
        reps.append(hn / hd)
    lo_h, hi_h = np.percentile(reps, 2.5), np.percentile(reps, 97.5)
    ci_h = got_h2["pooled_hardening_rate_ci"]
    check("H2 pooled hardening rate interval equals an independent loop", abs(ci_h[0] - lo_h) < 1e-6 and abs(ci_h[1] - hi_h) < 1e-6,
          f"ours {ci_h}, loop {lo_h:.5f} to {hi_h:.5f}")
    # the exploratory version leaves pairs out: without item B every weakening disappears
    got_skip = estimate.h2(h2rows, cat, hframe, skip=lambda r, iid: iid == "B")
    check("H2 leaves out the pairs it is told to skip", got_skip["weakening_departures"] == 0 and got_skip["pairs_with_safe_default"] == 0,
          f"{got_skip['weakening_departures']} weakening, {got_skip['pairs_with_safe_default']} pairs")
    # what a full file states about its origin, by hand (review 2, N2): N8 changed from 5.5 to 6.0, N7b from 4.4 to 5.0,
    # and the first release a file states is never older than 5.2
    cases = [(None, "N8", "not_stated"), ("5.2", "N8", "stated_before_change"), ("5.5", "N8", "stated_before_change"),
             ("6.0", "N8", "stated_after_change"), ("6.1", "N8", "stated_after_change"), ("5.2", "N7b", "stated_after_change")]
    got_origin = [estimate.stated_origin({"first_line": first}, iid) for first, iid, _want in cases]
    check("stated origin of full files matches the hand classification", got_origin == [w for _f, _i, w in cases], f"{got_origin}")

    # 8. H3 bootstrap p value: two release lines, item X safe in 10% before and 90% after (clear), then equal
    def h3rows(before_share, after_share):
        out = []
        g = np.random.default_rng(5)
        for i in range(400):
            line = "5.5" if i < 200 else "6.0"
            safe = g.random() < (before_share if line == "5.5" else after_share)
            out.append({"owner": f"q{i}", "repo": f"q{i}/r", "w": 1.0, "line": line, "line_rule": "lock_file", "stratum": "none",
                        "items": {"N8": ["x", bool(safe), "x", None, None], "N7b": ["x", None, "x", None, None]}})
        return out
    clear = h3rows(0.1, 0.9)
    res_c = estimate.h3(clear, estimate.Frame(clear))["N8"]["all_strata"]
    same = h3rows(0.5, 0.5)
    res_s = estimate.h3(same, estimate.Frame(same))["N8"]["all_strata"]
    check("H3 p value of a clear difference is at the floor", res_c["p"] == 1.0 / estimate.N_BOOT, f"{res_c['p']}")
    check("H3 p value of no difference is large", res_s["p"] > 0.2, f"{res_s['p']:.3f}")
    # the two sided bootstrap p value by an independent loop over the same draws
    sframe = estimate.Frame(same)
    sums = {line: [np.zeros(len(sframe.owners)), np.zeros(len(sframe.owners))] for line in ("5.5", "6.0")}
    for r in same:
        i = sframe.idx[r["owner"]]
        sums[r["line"]][0][i] += r["w"] * bool(r["items"]["N8"][1])
        sums[r["line"]][1][i] += r["w"]
    reps = {}
    for line, (num_l, den_l) in sums.items():
        # single precision like the study's code, so that a replicate near zero falls on the same side
        n32, d32 = num_l.astype(np.float32), den_l.astype(np.float32)
        reps[line] = np.array([np.dot(sframe.draws[b], n32) / np.dot(sframe.draws[b], d32) for b in range(sframe.draws.shape[0])])
    diff = reps["6.0"] - reps["5.5"]
    p_loop = max(min(1.0, 2 * min(float((diff <= 0).mean()), float((diff >= 0).mean()))), 1.0 / estimate.N_BOOT)
    res_s2 = estimate.h3(same, sframe)["N8"]["all_strata"]
    check("H3 p value equals an independent two sided loop over the same draws", abs(res_s2["p"] - p_loop) < 1e-9, f"{res_s2['p']:.4f} against {p_loop:.4f}")

    # 9. trend test with its sign: events increase with the score, so z must be positive in both
    table = np.array([[90, 80, 70, 55], [10, 20, 30, 45]], dtype=float)     # without event, with event, four ordered groups
    res = Table(table).test_ordinal_association()
    scores = np.arange(4)
    tot, nn, p = table.sum(axis=0), table.sum(), table[1].sum() / table.sum()
    num = (scores * (table[1] - tot * p)).sum()
    var = p * (1 - p) * ((scores ** 2 * tot).sum() - (scores * tot).sum() ** 2 / nn)
    z_hand = num / np.sqrt(var)
    check("trend test matches the Cochran-Armitage formula, sign included", z_hand > 0 and abs(res.zscore - z_hand) / abs(z_hand) < 0.005,
          f"statsmodels z {res.zscore:.4f}, by hand {z_hand:.4f}")
    res_rev = Table(table[:, ::-1]).test_ordinal_association()
    check("trend test sign flips when the order of the groups flips", res_rev.zscore < 0, f"{res_rev.zscore:.4f}")

    # 10. H5: the clustered logistic regression of estimate.h5_fit against a sandwich estimate by hand
    g = np.random.default_rng(31)
    hrows, hrepos = [], {}
    for o in range(240):
        org = int(g.random() < 0.4)
        wf = int(g.random() < 0.5)
        u = g.normal(0, 0.8)               # an owner effect, so that clustering matters
        for rr in range(int(g.integers(1, 4))):
            repo = f"u{o}/r{rr}"
            hrepos[repo] = {"owner_type": "Organization" if org else "User", "has_ci": bool(wf), "n_commits": int(g.integers(1, 400)),
                            "n_authors": int(g.integers(1, 6)), "commit_date": "2025-06-01T00:00:00+00:00", "first_commit": "2023-01-01T00:00:00+00:00"}
            for _ in range(int(g.integers(1, 3))):
                app = int(g.random() < 0.6)
                lin = -1.2 + 0.7 * org - 0.4 * wf + 0.5 * app + u
                yv = int(g.random() < 1 / (1 + np.exp(-lin)))
                hrows.append({"owner": f"u{o}", "repo": repo, "any_hardening": yv, "any_weakening": int(g.random() < 0.3),
                              "class": "application" if app else "example_or_test", "line": "5.5", "target": "esp32",
                              "bt_enabled": False, "stratum": "fragments"})
    fit = estimate.h5_fit(hrows, hrepos, {})
    import pandas as pd  # noqa: PLC0415
    import statsmodels.api as sm  # noqa: PLC0415
    df = pd.DataFrame([{"y": r["any_hardening"], "organisation": int(hrepos[r["repo"]]["owner_type"] == "Organization"),
                        "workflow": int(hrepos[r["repo"]]["has_ci"]), "application": int(r["class"] == "application"),
                        "log2_commits": np.log2(max(1, hrepos[r["repo"]]["n_commits"])), "log2_authors": np.log2(1 + hrepos[r["repo"]]["n_authors"]),
                        "owner": r["owner"]} for r in hrows])
    x = sm.add_constant(df[["organisation", "workflow", "application", "log2_commits", "log2_authors"]].astype(float))
    y = df["y"].to_numpy(float)
    plain = sm.Logit(y, x).fit(disp=0)
    beta = plain.params.to_numpy()
    xm = x.to_numpy()
    pr = 1 / (1 + np.exp(-xm @ beta))
    bread = np.linalg.inv(xm.T @ (xm * (pr * (1 - pr))[:, None]))
    scores_i = xm * (y - pr)[:, None]
    groups = pd.factorize(df["owner"])[0]
    meat = np.zeros((xm.shape[1], xm.shape[1]))
    for gi in np.unique(groups):
        s_g = scores_i[groups == gi].sum(axis=0)
        meat += np.outer(s_g, s_g)
    n_obs, k_par, n_cl = xm.shape[0], xm.shape[1], len(np.unique(groups))
    corr = n_cl / (n_cl - 1) * (n_obs - 1) / (n_obs - k_par)
    se_hand = np.sqrt(np.diag(corr * bread @ meat @ bread))
    ok = True
    detail = []
    for j, term in enumerate(x.columns):
        if term == "const":
            continue
        t = fit["hardening"]["terms"].get(term)
        if t is None:
            ok = False
            detail.append(f"{term} missing")
            continue
        se_ours = (np.log(t["ci"][1]) - np.log(t["ci"][0])) / (2 * stats.norm.ppf(0.975))
        ok &= abs(se_ours - se_hand[j]) / se_hand[j] < 1e-4 and abs(np.log(t["odds_ratio"]) - beta[j]) < 1e-6
        detail.append(f"{term} se {se_ours:.4f}/{se_hand[j]:.4f}")
    check("H5 cluster robust standard errors equal the sandwich estimate by hand", ok, ", ".join(detail))

    # 11. coverage of the first frame (src/coverage.py): share and bin bootstrap against an independent loop
    import coverage  # noqa: PLC0415
    import enumerate as enumeration  # noqa: PLC0415
    found = ["A", "B", "C", "D"]
    first = {"A", "C"}
    bins_of = {"A": {0, 16}, "B": {32}, "C": {48}, "D": {48, 64}}
    sample_bins = [0, 16, 32, 48, 64, 80]
    est = coverage.coverage_estimate(found, first, bins_of, sample_bins, np.random.default_rng(3), n_boot=500)
    loop_rng = np.random.default_rng(3)
    counts = loop_rng.multinomial(len(sample_bins), np.full(len(sample_bins), 1.0 / len(sample_bins)), size=500)
    reps, reps_distinct = [], []
    for c in counts:
        num = den = 0.0
        for r in found:
            for i, b in enumerate(sample_bins):
                if b in bins_of[r]:
                    den += c[i] / len(bins_of[r])
                    num += c[i] / len(bins_of[r]) * (r in first)
        if den > 0:
            reps.append(num / den)
        seen = {r for i, b in enumerate(sample_bins) if c[i] for r in found if b in bins_of[r]}
        if seen:
            reps_distinct.append(len(seen & first) / len(seen))
    check("coverage share counts each repository once", abs(est["share"] - 0.5) < 1e-12, f"{est['share']}")
    same = abs(est["ci"][0] - np.percentile(reps, 2.5)) < 1e-12 and abs(est["ci"][1] - np.percentile(reps, 97.5)) < 1e-12
    check("coverage interval equals an independent loop with each repository split over its sampled bins",
          same and est["ci"][0] <= 0.5 <= est["ci"][1], f"{est['ci']}")
    check("mutant: the earlier replicate with distinct repositories would be detected",
          abs(est["ci"][0] - np.percentile(reps_distinct, 2.5)) > 1e-6 or abs(est["ci"][1] - np.percentile(reps_distinct, 97.5)) > 1e-6)
    # design weighted estimate: hand computed case (A spans 4 bins of the axis, B 1, C 2, D 2)
    sizes = {"A": {"n_matching": 4, "files": [["a1", "x", 0], ["a2", "x", 16], ["a3", "x", 96], ["a4", "x", 112]]},
             "B": {"n_matching": 1, "files": [["b1", "x", 32]]},
             "C": {"n_matching": 2, "files": [["c1", "x", 48], ["c2", "x", 100]]},
             "D": {"n_matching": 2, "files": [["d1", "x", 48], ["d2", "x", 64]]}}
    dw, w = coverage.design_weighted(found, first, bins_of, sample_bins, sizes, 10, np.random.default_rng(3), n_boot=200)
    check("design weighted share equals the hand computation (1/3)", abs(dw["share"] - 1 / 3) < 1e-12, f"{dw['share']:.6f}")
    check("design weights k/m by hand", [w[r]["w"] for r in found] == [0.5, 1.0, 0.5, 1.0], f"{[w[r]['w'] for r in found]}")
    check("hits and sizes agree on every link of the hand case",
          dw["links_check"]["observed_links"] == dw["links_check"]["observed_links_in_sizes"] == 6, f"{dw['links_check']}")
    # simulation: the multiplicity estimate is unbiased for the coverage of the population, the share of the sample is not
    sim = np.random.default_rng(11)
    starts = [lo for lo, _hi in enumeration.size_bins()]
    n_rep = 3000
    m_of = sim.choice([1, 2, 3, 5, 8], size=n_rep, p=[0.4, 0.25, 0.15, 0.12, 0.08])
    c_of = {1: 0.80, 2: 0.88, 3: 0.93, 5: 0.97, 8: 0.99}
    pop_bins = {f"r{i}": set(sim.choice(starts, size=m, replace=False).tolist()) for i, m in enumerate(m_of)}
    pop_first = {f"r{i}" for i, m in enumerate(m_of) if sim.random() < c_of[m]}
    truth = len(pop_first) / n_rep
    pop_sizes = {r: {"n_matching": len(b), "files": [[str(x), "x", x] for x in sorted(b)]} for r, b in pop_bins.items()}
    est_dw, est_plain, est_n = [], [], []
    for _ in range(150):
        sb = [b for b in starts if sim.random() < 0.1]
        sset = set(sb)
        fnd = sorted(r for r, b in pop_bins.items() if b & sset)
        bo = {r: pop_bins[r] & sset for r in fnd}
        d, _w = coverage.design_weighted(fnd, pop_first, bo, sb, pop_sizes, 10, np.random.default_rng(1), n_boot=20)
        est_dw.append(d["share"])
        est_n.append(d["estimated_repositories"])
        est_plain.append(sum(r in pop_first for r in fnd) / len(fnd))
    check("simulation: the design weighted coverage is unbiased", abs(np.mean(est_dw) - truth) < 0.004,
          f"mean {np.mean(est_dw):.4f} truth {truth:.4f}")
    check("simulation: the weighted count of repositories is unbiased", abs(np.mean(est_n) / n_rep - 1) < 0.02,
          f"mean {np.mean(est_n):.0f} of {n_rep}")
    check("negative test: the plain share of the sample overstates the coverage", np.mean(est_plain) - truth > 0.01,
          f"mean {np.mean(est_plain):.4f} truth {truth:.4f}")
    check("coverage maps a slice to the sampled bin that holds it",
          [sample_bins[bisect.bisect_right(sample_bins, x) - 1] for x in (0, 15, 16, 33, 80)] == [0, 0, 16, 32, 80])

    ps = [0.01, 0.04, 0.03]
    adj = multipletests(ps, method="holm")[1]
    order = np.argsort(ps)
    hand = np.empty(3)
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (3 - rank) * ps[i]))
        hand[i] = running
    check("Holm correction matches the step down rule", np.allclose(adj, hand), f"{adj.round(4).tolist()}")

    check("negative test: a wrong expected share is detected", not abs(got["share"] - 0.5) < 1e-3)
    print(f"statistics selftest: {'all checks passed' if not bad else str(bad) + ' failed'}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
