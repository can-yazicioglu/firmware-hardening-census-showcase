"""Stage 3 of the analysis: estimates and tests of method part B, sections 6 to 10, for ESP-IDF.

usage: estimate.py <analysis_dir> <resolved_catalogue.json> <baselines_dir> [out_name]

Reads the per project item table of stage 2 and writes <analysis_dir>/<out_name>
(default results.json). Every number of the paper comes from this file.
"""
import collections
import datetime
import json
import os
import sys

import numpy as np
from scipy import stats
from statsmodels.stats.contingency_tables import Table
from statsmodels.stats.multitest import multipletests

if os.geteuid() == 0:
    sys.exit("refusing to run as root. Use scripts/as_census.sh")

SEED = 20261129
N_BOOT = 2000
COHORTS = [("up to 3.3", 0.0, 3.3), ("4.0 to 4.2", 4.0, 4.2), ("4.3 to 4.4", 4.3, 4.4), ("5.0 to 5.1", 5.0, 5.1),
           ("5.2 to 5.3", 5.2, 5.3), ("5.4 to 5.5", 5.4, 5.5), ("6.0 and later", 6.0, 99.0)]
FLIPS = {"N7b": ("4.4", "5.0"), "N8": ("5.5", "6.0")}
EVIDENCE_RULES = ("header", "lock_file", "workflow_file")
MIN_OWNERS_LISTED = 30
MIN_OWNERS_H1 = 100


def cohort_of(line):
    major, minor = (int(x) for x in line.split("."))
    v = major + minor / 10
    for i, (_name, lo, hi) in enumerate(COHORTS):
        if lo - 1e-9 <= v <= hi + 1e-9:
            return i
    return len(COHORTS) - 1


# fields of a stage 2 record that stage 3 never reads. Dropping them, and storing each item as a tuple of interned
# values, keeps the population and the shifted sensitivity population in memory at the same time.
UNUSED_FIELDS = ("file_and_tree_differ", "round_trip_differ", "sdkconfig_files_not_used", "round_trip_compared", "round_trip_one_sided",
                 "fingerprint_share", "copies", "has_both")


def compact(value):
    return sys.intern(value) if isinstance(value, str) else value


def load(adir, items_name="esp_items.jsonl"):
    rows = []
    with open(os.path.join(adir, items_name)) as f:
        for line in f:
            r = json.loads(line)
            if r.get("foreign") or r.get("error") or "items" not in r:
                continue
            for k in UNUSED_FIELDS:
                r.pop(k, None)
            r["items"] = {sys.intern(k): tuple(compact(x) for x in v) for k, v in r["items"].items()}
            for k in ("owner", "repo", "stratum", "line", "line_rule", "target", "target_rule", "class"):
                if isinstance(r.get(k), str):
                    r[k] = sys.intern(r[k])
            rows.append(r)
    repos = {}
    with open(os.path.join(adir, "repos.jsonl")) as f:
        for line in f:
            r = json.loads(line)
            repos[r["repo"]] = r
    per_repo = collections.Counter(r["repo"] for r in rows)
    for r in rows:
        r["w"] = 1.0 / per_repo[r["repo"]]
    return rows, repos


class Frame:
    """Owner level sums for fast weighted shares and owner bootstrap."""

    def __init__(self, rows):
        self.rows = rows
        self.owners = sorted({r["owner"] for r in rows})
        self.idx = {o: i for i, o in enumerate(self.owners)}
        self.rng = np.random.default_rng(SEED)
        # resample counts per owner, kept in single precision to bound memory (2,000 rows by owners)
        self.draws = self.rng.multinomial(len(self.owners), np.full(len(self.owners), 1.0 / len(self.owners)), size=N_BOOT).astype(np.float32)

    def share(self, pairs):
        """pairs: iterable of (row, in_denominator, in_numerator). Returns the weighted share with its interval and the counts."""
        num = np.zeros(len(self.owners))
        den = np.zeros(len(self.owners))
        n_proj = n_event = 0
        repos, owners_event = set(), set()
        for r, d, e in pairs:
            if not d:
                continue
            i = self.idx[r["owner"]]
            den[i] += r["w"]
            n_proj += 1
            repos.add(r["repo"])
            if e:
                num[i] += r["w"]
                n_event += 1
                owners_event.add(r["owner"])
        n_owners = int((den > 0).sum())
        if n_owners == 0:
            return None
        est = float(num.sum() / den.sum())
        k = len(owners_event)
        out = {"share": est, "projects": n_proj, "projects_with_event": n_event, "repositories": len(repos), "owners": n_owners, "owners_with_event": k}
        if k < 5 or n_owners - k < 5:
            lo = 0.0 if k == 0 else float(stats.beta.ppf(0.025, k, n_owners - k + 1))
            hi = 1.0 if k == n_owners else float(stats.beta.ppf(0.975, k + 1, n_owners - k))
            out.update({"ci": [lo, hi], "ci_method": "clopper_pearson_on_owners"})
        else:
            d = self.draws @ den.astype(np.float32)
            b = (self.draws @ num.astype(np.float32))[d > 0] / d[d > 0]
            out.update({"ci": [float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))], "ci_method": "owner_bootstrap"})
        return out

    def boot_shares(self, pairs):
        """Bootstrap replicates of a weighted share (for differences and medians)."""
        num = np.zeros(len(self.owners))
        den = np.zeros(len(self.owners))
        for r, d, e in pairs:
            if d:
                den[self.idx[r["owner"]]] += r["w"]
                if e:
                    num[self.idx[r["owner"]]] += r["w"]
        d = self.draws @ den.astype(np.float32)
        with np.errstate(invalid="ignore", divide="ignore"):
            return (self.draws @ num.astype(np.float32)) / d, (float(num.sum() / den.sum()) if den.sum() else float("nan"))


def item_tables(rows, cat, frame, subset=None):
    """Main estimates per item (RQ1 and RQ2)."""
    sel = rows if subset is None else [r for r in rows if subset(r)]
    out = {}
    for it in cat["items"]:
        iid = it["id"]
        app = [(r, r["items"][iid][1] is not None, bool(r["items"][iid][1])) for r in sel]
        safe = frame.share(app)
        if safe is None:
            continue
        entry = {"name": it["name"], "tier": it["tier"], "polarity": it["polarity"], "group": it["group"], "safe": safe}
        if safe["owners"] >= MIN_OWNERS_LISTED:
            known = [r for r in sel if r["items"][iid][4] is not None]
            for dep in ("none", "hardening", "weakening"):
                entry["departure_" + dep] = frame.share((r, True, r["items"][iid][4] == dep) for r in known)
            entry["default_safe"] = frame.share((r, r["items"][iid][3] is not None, bool(r["items"][iid][3])) for r in sel)
            entry["states"] = dict(collections.Counter(r["items"][iid][0] for r in sel if r["items"][iid][1] is not None).most_common())
            by_repo = collections.defaultdict(bool)
            for r in sel:
                if r["items"][iid][1] is not None:
                    by_repo[r["repo"]] |= bool(r["items"][iid][1])
            entry["repositories_with_any_safe_project"] = [sum(by_repo.values()), len(by_repo)]
        else:
            entry["note"] = "fewer than 30 applicable owners, counts only"
        out[iid] = entry
    return out


def h1(rows, cat, frame):
    reps, points, ids = [], [], []
    for it in cat["items"]:
        if it["tier"] != 1:
            continue
        iid = it["id"]
        known = [r for r in rows if r["items"][iid][4] is not None]
        if len({r["owner"] for r in known}) < MIN_OWNERS_H1:
            continue
        b, est = frame.boot_shares((r, True, r["items"][iid][4] == "none") for r in known)
        reps.append(b)
        points.append(est)
        ids.append(iid)
    if not ids:
        return {"items": 0}
    med = np.nanmedian(np.vstack(reps), axis=0)
    lo, hi = float(np.nanpercentile(med, 2.5)), float(np.nanpercentile(med, 97.5))
    m = float(np.median(points))
    return {"items": len(ids), "item_ids": ids, "median_share_at_default": m, "ci": [lo, hi], "smallest": float(min(points)),
            "supported": bool(m >= 0.95 and lo >= 0.90), "criterion": "median at least 0.95 and lower bound at least 0.90"}


def h2(rows, cat, frame=None, skip=None):
    """H2 of part B section 7. skip(r, iid) leaves a pair out (used only by the exploratory versions).
    With a frame, the two pooled rates get 95% intervals from the owner bootstrap (part B section 7 asks for them)."""
    tier1 = [it["id"] for it in cat["items"] if it["tier"] == 1]
    agg = collections.defaultdict(lambda: [0, 0, 0, 0])     # owner -> hardening, pairs with unsafe default, weakening, pairs with safe default
    for r in rows:
        a = agg[r["owner"]]
        for iid in tier1:
            _st, _safe, _dst, dsafe, dep = r["items"][iid]
            if dep is None or (skip is not None and skip(r, iid)):
                continue
            if dsafe:
                a[3] += 1
                a[2] += dep == "weakening"
            else:
                a[1] += 1
                a[0] += dep == "hardening"
    both = [(v[0] / v[1], v[2] / v[3]) for v in agg.values() if v[1] > 0 and v[3] > 0]
    tot = np.array(list(agg.values()), dtype=float).sum(axis=0) if agg else np.zeros(4)
    out = {"owners_with_both_kinds_of_pairs": len(both),
           "pooled_hardening_rate": float(tot[0] / tot[1]) if tot[1] else None, "pooled_weakening_rate": float(tot[2] / tot[3]) if tot[3] else None,
           "pairs_with_unsafe_default": int(tot[1]), "pairs_with_safe_default": int(tot[3]),
           "hardening_departures": int(tot[0]), "weakening_departures": int(tot[2]),
           "owners_both_rates_zero": sum(1 for h, w in both if h == 0 and w == 0)}
    if frame is not None and agg:
        # pooled rate = sum of departures over sum of pairs. Bootstrap over owners: each replicate weights every owner
        # by the number of times it was drawn (the same draws as every other interval of the study).
        m = np.zeros((len(frame.owners), 4))
        for o, v in agg.items():
            m[frame.idx[o]] = v
        reps = (frame.draws @ m.astype(np.float32)).astype(np.float64)
        with np.errstate(invalid="ignore", divide="ignore"):
            hard, weak = reps[:, 0] / reps[:, 1], reps[:, 2] / reps[:, 3]
        for name, reps_rate in (("pooled_hardening_rate_ci", hard), ("pooled_weakening_rate_ci", weak)):
            ok = reps_rate[np.isfinite(reps_rate)]
            out[name] = [float(np.percentile(ok, 2.5)), float(np.percentile(ok, 97.5))] if len(ok) else None
        diff = (weak - hard)[np.isfinite(weak - hard)]
        out["pooled_difference_ci"] = [float(np.percentile(diff, 2.5)), float(np.percentile(diff, 97.5))] if len(diff) else None
    diffs = np.array([w - h for h, w in both])
    nz = diffs[diffs != 0]
    if len(nz) >= 10:
        res = stats.wilcoxon(nz, alternative="two-sided", zero_method="wilcox")
        ranks = stats.rankdata(np.abs(nz))
        wp, wm = float(ranks[nz > 0].sum()), float(ranks[nz < 0].sum())
        out.update({"wilcoxon_statistic": float(res.statistic), "p": float(res.pvalue), "rank_biserial": (wp - wm) / (wp + wm),
                    "owners_weakening_rate_higher": int((nz > 0).sum()), "owners_hardening_rate_higher": int((nz < 0).sum()),
                    "owners_equal": int((diffs == 0).sum())})
    else:
        out["note"] = "fewer than ten owners with a non zero difference, no test"
    return out


def h3(rows, frame):
    out = {}
    for iid, (before, after) in FLIPS.items():
        res = {"before_line": before, "after_line": after}
        for label, strata in (("all_strata", None), ("full_stratum", ("full",)), ("other_strata", ("fragments", "none"))):
            sel = [r for r in rows if r["line_rule"] in EVIDENCE_RULES and (strata is None or r["stratum"] in strata)]
            g1 = [(r, r["line"] == before and r["items"][iid][1] is not None, bool(r["items"][iid][1])) for r in sel]
            g2 = [(r, r["line"] == after and r["items"][iid][1] is not None, bool(r["items"][iid][1])) for r in sel]
            s1, s2 = frame.share(g1), frame.share(g2)
            entry = {"before": s1, "after": s2}
            if s1 and s2:
                b1, e1 = frame.boot_shares(g1)
                b2, e2 = frame.boot_shares(g2)
                d = (b2 - b1)[np.isfinite(b2 - b1)]
                p = float(min(1.0, 2 * min((d <= 0).mean(), (d >= 0).mean()))) if len(d) else None
                entry.update({"difference": e2 - e1, "ci": [float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))] if len(d) else None,
                              "p": max(p, 1.0 / N_BOOT) if p is not None else None, "p_floor": 1.0 / N_BOOT})
            res[label] = entry
        # full files first generated before the change that still hold the old default
        sticky = [r for r in rows if r["stratum"] == "full" and r.get("first_line") and r["line_rule"] == "header"
                  and cohort_key(r["first_line"]) <= cohort_key(before) and cohort_key(r["line"]) >= cohort_key(after)
                  and r["items"][iid][1] is not None]
        res["generated_before_now_after"] = {"projects": len(sticky), "not_safe": sum(1 for r in sticky if not r["items"][iid][1])}
        # descriptive context for the figure: the safe share on every release line where the item applies (stated evidence only)
        evid = [r for r in rows if r["line_rule"] in EVIDENCE_RULES]
        lines = sorted({r["line"] for r in evid if r["items"][iid][1] is not None}, key=cohort_key)
        res["by_line"] = {line: frame.share((r, r["line"] == line and r["items"][iid][1] is not None, bool(r["items"][iid][1])) for r in evid)
                          for line in lines}
        out[iid] = res
    return out


def cohort_key(line):
    return [int(x) for x in line.split(".")]


def one_per_owner(rows):
    rng = np.random.default_rng(SEED)
    by = collections.defaultdict(list)
    for r in sorted(rows, key=lambda r: (r["owner"], r["repo"], r["dir"])):
        by[r["owner"]].append(r)
    return [v[int(rng.integers(len(v)))] for _o, v in sorted(by.items())]


def h4(rows):
    sample = one_per_owner(rows)
    out = {"owners": len(sample)}
    for name, event in (("stack_protector_on", lambda r: r["items"]["M1"][1]),
                        ("any_tier1_hardening", lambda r: r["any_hardening"])):
        table = np.zeros((2, len(COHORTS)))
        for r in sample:
            e = event(r)
            if e is None:
                continue
            table[1 if e else 0, cohort_of(r["line"])] += 1
        keep = table.sum(axis=0) > 0
        entry = {"cohorts": [COHORTS[i][0] for i in range(len(COHORTS)) if keep[i]], "with_event": table[1, keep].astype(int).tolist(),
                 "without_event": table[0, keep].astype(int).tolist()}
        if keep.sum() >= 3 and table[1].sum() >= 5 and table[0].sum() >= 5:
            res = Table(table[:, keep]).test_ordinal_association()
            entry.update({"z": float(res.zscore), "p": float(res.pvalue)})
        else:
            entry["note"] = "too few events or cohorts, no test"
        out[name] = entry
    return out


def h5(rows, repos, arch):
    """Both versions of the correlate models: as frozen in part B 1.0, and as amended in 1.1, which leaves out
    projects of the none stratum (no configuration file that stage 2 reads, so no departure is possible) to avoid separation."""
    out = {"preregistered": h5_fit(rows, repos, arch)}
    out["amended_with_configuration_only"] = h5_fit([r for r in rows if r["stratum"] != "none"], repos, arch)
    # the amended model is the confirmatory one from version 1.1 on
    for k in ("projects", "owners", "reference_cohort", "hardening", "weakening"):
        out[k] = out["amended_with_configuration_only"].get(k)
    return out


def h5_fit(rows, repos, arch):
    import pandas as pd  # noqa: PLC0415  only this analysis needs pandas
    import statsmodels.api as sm  # noqa: PLC0415
    recs = []
    for r in rows:
        rp = repos[r["repo"]]
        try:
            age = (datetime.datetime.fromisoformat(rp["commit_date"]) - datetime.datetime.fromisoformat(rp["first_commit"])).days / 365.25
        except (TypeError, ValueError):
            age = np.nan
        recs.append({"owner": r["owner"], "hardening": int(r["any_hardening"]), "weakening": int(r["any_weakening"]),
                     "organisation": int(rp.get("owner_type") == "Organization"), "workflow": int(bool(rp.get("has_ci"))),
                     "application": int(r["class"] == "application"), "log2_commits": np.log2(max(1, rp.get("n_commits") or 1)),
                     "log2_authors": np.log2(1 + (rp.get("n_authors") or 0)), "age_years": max(age, 0.0) if age == age else np.nan,
                     "cohort": COHORTS[cohort_of(r["line"])][0], "riscv": int(arch.get((r["line"], r["target"]), False)),
                     "bluetooth": int(bool(r.get("bt_enabled"))), "stratum": r["stratum"]})
    df = pd.DataFrame(recs).dropna()
    out = {"projects": len(df), "owners": int(df["owner"].nunique())}
    ref_cohort = df["cohort"].mode().iloc[0]
    strata = pd.get_dummies(df["stratum"], prefix="stratum", dtype=float)
    ref_stratum = "stratum_none" if "stratum_none" in strata.columns else "stratum_fragments"
    strata = strata.drop(columns=[ref_stratum], errors="ignore")
    x = pd.concat([df[["organisation", "workflow", "application", "log2_commits", "log2_authors", "age_years", "riscv", "bluetooth"]],
                   pd.get_dummies(df["cohort"], prefix="cohort", dtype=float).drop(columns=[f"cohort_{ref_cohort}"]),
                   strata], axis=1).astype(float)
    x = x.loc[:, x.nunique() > 1]
    x = sm.add_constant(x)
    groups = pd.factorize(df["owner"])[0]
    out["reference_cohort"] = ref_cohort
    out["reference_stratum"] = ref_stratum
    for outcome in ("hardening", "weakening"):
        y = df[outcome]
        entry = {"events": int(y.sum())}
        if y.sum() < 20 or (len(y) - y.sum()) < 20:
            entry["note"] = "fewer than 20 events or non events, no model"
        else:
            try:
                fit = sm.Logit(y, x).fit(disp=0, maxiter=200, cov_type="cluster", cov_kwds={"groups": groups})
                ci = fit.conf_int()
                entry["max_abs_coefficient"] = float(np.abs(fit.params).max())
                entry["separation_suspected"] = bool(np.abs(fit.params).max() > 15 or not np.all(np.isfinite(fit.bse)))
                entry["terms"] = {t: {"odds_ratio": float(np.exp(fit.params[t])), "ci": [float(np.exp(ci.loc[t, 0])), float(np.exp(ci.loc[t, 1]))],
                                      "p": float(fit.pvalues[t])} for t in fit.params.index if t != "const"}
                entry["converged"] = bool(fit.mle_retvals.get("converged", True))
            except Exception as e:  # noqa: BLE001  a model that cannot be fitted is reported as such
                entry["note"] = f"model failed: {type(e).__name__}: {str(e)[:120]}"
        out[outcome] = entry
    return out


def reweighted(rows):
    """Shallow copies of the rows with the weight one divided by the number of rows of the same repository."""
    per_repo = collections.Counter(r["repo"] for r in rows)
    return [{**r, "w": 1.0 / per_repo[r["repo"]]} for r in rows]


def residue_pair(r, iid):
    """A project and item pair whose departure can be a value carried over from an older default: one of the two
    items whose default changed between release lines (N7b, N8), in a committed full file. A full file keeps the
    value written by the release that first generated it, so on a newer line the old default reads as a departure."""
    return r["stratum"] == "full" and iid in FLIPS


def stated_origin(r, iid):
    """What a full file states about its origin, relative to the default change of item iid. The file states the release
    that first generated it in CONFIG_IDF_INIT_VERSION from 5.2. When an older file has no such line, the build writes the
    current release, so a file first generated before 5.2 states the first release from 5.2 that regenerated it
    (ESP-IDF v5.2.8, tools/cmake/kconfig.cmake lines 108 to 112). stated_before_change: the file existed on a line with the
    old default, so an old value in it can be carried over. stated_after_change: first generated after the change, or
    first generated before 5.2 and first regenerated after the change, which the file does not tell apart.
    not_stated: no first release in the file."""
    first = r.get("first_line")
    if not first:
        return "not_stated"
    return "stated_before_change" if cohort_key(first) <= cohort_key(FLIPS[iid][0]) else "stated_after_change"


def add_project_flags(rows, cat):
    tier1 = [it["id"] for it in cat["items"] if it["tier"] == 1]
    for r in rows:
        deps = [r["items"][i][4] for i in tier1]
        r["any_hardening"] = any(d == "hardening" for d in deps)
        r["any_weakening"] = any(d == "weakening" for d in deps)
        r["any_weakening_no_residue"] = any(r["items"][i][4] == "weakening" for i in tier1 if not residue_pair(r, i))
        r["any_hardening_no_residue"] = any(r["items"][i][4] == "hardening" for i in tier1 if not residue_pair(r, i))


EXPLORATORY_NOTE = ("Exploratory analyses added on 2026-11-30, after the ESP-IDF data had been seen, in answer to an independent review. "
                    "They are not part of the confirmatory family and have no Holm correction. See the change log of part B.")


def exploratory(rows, cat, frame, repos, arch):
    """Analyses that separate what the confirmatory tests mix: projects that cannot depart from a default (no
    configuration file), explicit settings in defaults files, and values that full files carry over from older defaults."""
    out = {"note": EXPLORATORY_NOTE}
    strata = {"full": [r for r in rows if r["stratum"] == "full"], "fragments": [r for r in rows if r["stratum"] == "fragments"],
              "with_configuration": [r for r in rows if r["stratum"] != "none"]}
    # H1 and the any departure shares by stratum. The none stratum cannot depart from a default by construction.
    out["h1_by_stratum"] = {k: h1(v, cat, frame) for k, v in strata.items()}
    out["any_departure_by_stratum"] = {
        k: {"hardening": frame.share((r, True, r["any_hardening"]) for r in v),
            "weakening": frame.share((r, True, r["any_weakening"]) for r in v),
            "hardening_without_residue": frame.share((r, True, r["any_hardening_no_residue"]) for r in v),
            "weakening_without_residue": frame.share((r, True, r["any_weakening_no_residue"]) for r in v)} for k, v in strata.items()}
    # H2 by stratum, and without the pairs that can be residue of a changed default
    out["h2_by_stratum"] = {k: h2(strata[k], cat, frame) for k in ("full", "fragments")}
    out["h2_without_default_change_residue"] = h2(rows, cat, frame, skip=residue_pair)
    # what the full files state about the origin of the left out pairs (review 2, N2). Only a stated first release
    # before the change shows that a value can be carried over (see stated_origin).
    origin = collections.Counter()
    for r in rows:
        if r["stratum"] != "full":
            continue
        for iid in FLIPS:
            dep = r["items"][iid][4]
            if dep in ("hardening", "weakening"):
                origin[f"{dep}_{iid}_{stated_origin(r, iid)}"] += 1
    out["changed_item_pairs_in_full_files_by_stated_origin"] = dict(sorted(origin.items()))
    out["h2_without_pairs_stated_before_change"] = h2(rows, cat, frame,
                                                      skip=lambda r, i: residue_pair(r, i) and stated_origin(r, i) == "stated_before_change")
    out["h2_without_pairs_stated_before_change_or_not_stated"] = h2(
        rows, cat, frame, skip=lambda r, i: residue_pair(r, i) and stated_origin(r, i) in ("stated_before_change", "not_stated"))
    tier1 = [it["id"] for it in cat["items"] if it["tier"] == 1]
    src = collections.Counter()
    by_item = collections.defaultdict(collections.Counter)
    by_item_stratum = collections.defaultdict(collections.Counter)
    for r in rows:
        for iid in tier1:
            dep = r["items"][iid][4]
            if dep in ("hardening", "weakening"):
                where = "fragments" if r["stratum"] == "fragments" else ("full_changed_default_item" if residue_pair(r, iid) else "full_other_item")
                src[f"{dep}_{where}"] += 1
                by_item[dep][iid] += 1
                by_item_stratum[f"{dep}_{r['stratum']}"][iid] += 1
    out["departure_sources"] = dict(sorted(src.items()))
    out["departures_by_item"] = {dep: dict(c.most_common()) for dep, c in by_item.items()}
    out["departures_by_item_and_stratum"] = {k: dict(c.most_common()) for k, c in sorted(by_item_stratum.items())}
    # H3: what the natural experiments can and cannot show
    h3x = {}
    for iid, (before, after) in FLIPS.items():
        e = {}
        evid = [r for r in rows if r["line_rule"] in EVIDENCE_RULES]
        # projects without a full file take the default of their line unless they write the item themselves
        for side, test in (("before", lambda r, b=before: cohort_key(r["line"]) <= cohort_key(b)),
                           ("after", lambda r, a=after: cohort_key(r["line"]) >= cohort_key(a))):
            frag = [r for r in evid if r["stratum"] == "fragments" and test(r) and r["items"][iid][1] is not None]
            wrote = [r for r in frag if iid in (r.get("explicit") or [])]
            e[f"fragments_{side}"] = {"projects": len(frag), "writing_the_item": len(wrote),
                                      "writing_it_safe": sum(1 for r in wrote if r["items"][iid][1]),
                                      "writing_it_unsafe": sum(1 for r in wrote if not r["items"][iid][1])}
            nocfg = [r for r in evid if r["stratum"] == "none" and test(r) and r["items"][iid][1] is not None]
            e[f"none_{side}"] = {"projects": len(nocfg), "safe": sum(1 for r in nocfg if r["items"][iid][1])}
        # full files on a line after the change, by the first release they state (see stated_origin)
        full_after = [r for r in rows if r["stratum"] == "full" and r["line_rule"] == "header" and cohort_key(r["line"]) >= cohort_key(after)
                      and r["items"][iid][1] is not None]
        groups = {g: (lambda r, g=g, i=iid: stated_origin(r, i) == g) for g in ("stated_before_change", "stated_after_change", "not_stated")}
        e["full_files_after_change"] = {g: frame.share((r, f(r), bool(r["items"][iid][1])) for r in full_after) for g, f in groups.items()}
        e["full_files_after_change_counts"] = {g: {"projects": sum(1 for r in full_after if f(r)),
                                                   "not_safe": sum(1 for r in full_after if f(r) and not r["items"][iid][1])}
                                               for g, f in groups.items()}
        h3x[iid] = e
    out["h3_what_changes"] = h3x
    # H4 by stratum and on stated evidence only: the cohorts differ in their mix of strata and release line rules
    out["h4_by_subset"] = {"full": h4(strata["full"]), "fragments": h4(strata["fragments"]),
                           "release_line_from_stated_evidence": h4([r for r in rows if r["line_rule"] in EVIDENCE_RULES])}
    out["cohort_mix"] = {COHORTS[i][0]: {"projects": sum(1 for r in rows if cohort_of(r["line"]) == i),
                                         "full": sum(1 for r in rows if cohort_of(r["line"]) == i and r["stratum"] == "full"),
                                         "line_from_commit_date": sum(1 for r in rows if cohort_of(r["line"]) == i and r["line_rule"] == "commit_date")}
                         for i in range(len(COHORTS))}
    # H5 weakening model without the residue pairs
    saved = [r["any_weakening"] for r in rows]
    for r in rows:
        r["any_weakening"] = r["any_weakening_no_residue"]
    try:
        fit = h5_fit([r for r in rows if r["stratum"] != "none"], repos, arch)
        w5 = fit.get("weakening") or {}
        tested = [(t, w5["terms"][t]["p"]) for t in ("organisation", "workflow", "application") if t in (w5.get("terms") or {})]
        if tested:
            rej, adj, _a, _b = multipletests([p for _t, p in tested], alpha=0.05, method="holm")
            w5["holm_over_the_three_tested_terms"] = {t: {"p_holm": float(a), "reject_at_0.05": bool(j)}
                                                      for (t, _p), a, j in zip(tested, adj, rej, strict=True)}
        out["h5_weakening_without_residue"] = w5
    finally:
        for r, v in zip(rows, saved, strict=True):
            r["any_weakening"] = v
    return out


def validation(adir, scanned):
    """Round trip agreement, fingerprint accuracy and the share of file values that the tree reads differently.
    Lines are adjacent when they are neighbours in the list of scanned lines (5.5 and 6.0 are one line apart)."""
    pos = {line: i for i, line in enumerate(scanned)}
    rt_compared = rt_differ = both = rt_one_sided = 0
    rt_items = collections.Counter()
    fp_total = fp_exact = fp_within1 = 0
    old_total = old_exact = old_within1 = 0
    old_by_rule = collections.Counter()
    differ_projects = total = 0
    shares = []
    with open(os.path.join(adir, "esp_items.jsonl")) as f:
        for line in f:
            r = json.loads(line)
            if r.get("fingerprint_share") is not None:
                shares.append(r["fingerprint_share"])
            if "items" not in r:
                continue
            total += 1
            differ_projects += bool(r.get("file_and_tree_differ"))
            if "round_trip_compared" in r:
                both += 1
                rt_one_sided += r.get("round_trip_one_sided", 0)
                rt_compared += r["round_trip_compared"]
                rt_differ += len(r["round_trip_differ"])
                rt_items.update(r["round_trip_differ"].keys())
            if r["stratum"] == "full" and r["line_rule"] == "header" and r.get("fingerprint_line") and not r.get("line_moved_for_target"):
                fp_total += 1
                fp_exact += r["fingerprint_line"] == r["line"]
                fp_within1 += abs(pos[r["fingerprint_line"]] - pos[r["line"]]) <= 1
            if r["stratum"] == "full" and r["line_rule"] == "fingerprint" and r.get("stated_line") and not r.get("line_moved_for_target"):
                # full files without a version in the header (written before 5.1): the fingerprint against the release
                # that a lock file or a workflow file of the project names. That release is the one the project builds
                # with now, which can be newer than the release that wrote the file, so this bounds the error from one side.
                old_total += 1
                old_by_rule[r["stated_rule"]] += 1
                old_exact += r["fingerprint_line"] == r["stated_line"]
                old_within1 += abs(pos[r["fingerprint_line"]] - pos[r["stated_line"]]) <= 1
    hist = np.histogram(shares, bins=[0, 0.5, 0.6, 0.7, 0.8, 0.9, 0.95, 1.0000001])[0].tolist() if shares else []
    return {"round_trip": {"projects_with_both": both, "item_comparisons": rt_compared, "differences": rt_differ,
                           "agreement": (1 - rt_differ / rt_compared) if rt_compared else None, "items_most_different": rt_items.most_common(10),
                           "items_defined_on_one_side_only": rt_one_sided,
                           "fragments_reported_on_explicit_settings_only": bool(rt_compared) and (1 - rt_differ / rt_compared) < 0.90},
            "fingerprint": {"files_with_stated_version": fp_total, "exact_line": fp_exact, "within_one_line": fp_within1},
            "fingerprint_without_header_version": {"files_with_lock_or_workflow_line": old_total, "same_line": old_exact,
                                                   "within_one_line": old_within1, "by_rule": dict(old_by_rule)},
            "full_file_symbol_share_histogram": {"bins": [0, 0.5, 0.6, 0.7, 0.8, 0.9, 0.95, 1.0], "counts": hist},
            "projects_where_file_and_tree_differ_on_an_item": differ_projects, "projects_evaluated": total}


def main():
    adir, cat_path, baselines = sys.argv[1:4]
    out_name = sys.argv[4] if len(sys.argv) > 4 else "results.json"
    with open(cat_path) as f:
        cat = json.load(f)
    rows, repos = load(adir)
    add_project_flags(rows, cat)
    frame = Frame(rows)
    arch = {}
    with open(os.path.join(baselines, "summary.json")) as f:
        summary = json.load(f)
    for tag, info in summary.items():
        line = ".".join(tag.lstrip("v").split(".")[:2])
        for target in info["targets"]:
            with open(os.path.join(baselines, tag, target + ".json")) as f:
                arch[(line, target)] = json.load(f).get("IDF_TARGET_ARCH_RISCV", ["n"])[0] == "y"
    res = {"seed": SEED, "bootstrap_resamples": N_BOOT,
           "population": {"projects": len(rows), "repositories": len({r["repo"] for r in rows}), "owners": len(frame.owners),
                          "by_stratum": dict(collections.Counter(r["stratum"] for r in rows)), "by_class": dict(collections.Counter(r["class"] for r in rows)),
                          "by_line_rule": dict(collections.Counter(r["line_rule"] for r in rows)),
                          "by_target_rule": dict(collections.Counter(r["target_rule"] for r in rows)),
                          "by_cohort": dict(collections.Counter(COHORTS[cohort_of(r["line"])][0] for r in rows)),
                          "by_target": dict(collections.Counter(r["target"] for r in rows).most_common()),
                          "projects_with_any_tier1_hardening": frame.share((r, True, r["any_hardening"]) for r in rows),
                          "projects_with_any_tier1_weakening": frame.share((r, True, r["any_weakening"]) for r in rows),
                          "projects_with_unused_configuration_files": sum(1 for r in rows if r.get("n_sdkconfig_files_not_used", 0) > 0),
                          "projects_line_moved_for_target": sum(1 for r in rows if r.get("line_moved_for_target")),
                          "projects_with_own_kconfig_file": sum(1 for r in rows if r.get("n_kconfig_files", 0) > 0),
                          # release lines that ship no Python generator, so the old generator check cannot cover them
                          "projects_on_lines_2_0_to_3_0": sum(1 for r in rows if cohort_key(r["line"]) < [3, 1])},
           "items": item_tables(rows, cat, frame)}
    strata = {"stratum_full": lambda r: r["stratum"] == "full", "stratum_fragments": lambda r: r["stratum"] == "fragments",
              "stratum_none": lambda r: r["stratum"] == "none", "class_application": lambda r: r["class"] == "application",
              "class_example_or_test": lambda r: r["class"] == "example_or_test"}
    for i, (name, _lo, _hi) in enumerate(COHORTS):
        strata["cohort_" + name] = lambda r, i=i: cohort_of(r["line"]) == i
    # part B section 6 (reporting strata: target) and section 12 (results shown by the rule that gave the release line)
    for t in sorted({r["target"] for r in rows}):
        strata["target_" + t] = lambda r, t=t: r["target"] == t
    for rule in sorted({r["line_rule"] for r in rows}):
        strata["line_rule_" + rule] = lambda r, rule=rule: r["line_rule"] == rule
    # the chip target is inferred too (part B 4.4). Chip dependent items are shown apart for a stated target.
    for rule in sorted({r["target_rule"] for r in rows}):
        strata["target_rule_" + rule] = lambda r, rule=rule: r["target_rule"] == rule
    res["items_by_stratum"] = {k: {iid: {"safe": v["safe"]} for iid, v in item_tables(rows, cat, frame, f).items()} for k, f in strata.items()}
    res["h1_default_following"] = h1(rows, cat, frame)
    res["h2_asymmetry"] = h2(rows, cat, frame)
    res["h3_default_changes"] = h3(rows, frame)
    res["h4_trend"] = h4(rows)
    res["h5_correlates"] = h5(rows, repos, arch)
    # Holm correction over the confirmatory family of part B, section 7
    family = []
    if "p" in res["h2_asymmetry"]:
        family.append(("h2", res["h2_asymmetry"]["p"]))
    for iid, v in res["h3_default_changes"].items():
        if v["all_strata"].get("p") is not None:
            family.append((f"h3_{iid}", v["all_strata"]["p"]))
    for k in ("stack_protector_on", "any_tier1_hardening"):
        if "p" in res["h4_trend"].get(k, {}):
            family.append((f"h4_{k}", res["h4_trend"][k]["p"]))
    for outcome in ("hardening", "weakening"):
        for term in ("organisation", "workflow", "application"):
            t = res["h5_correlates"].get(outcome, {}).get("terms", {}).get(term)
            if t:
                family.append((f"h5_{outcome}_{term}", t["p"]))
    # part B section 7 names eleven tests (one for H2, two for H3, two for H4, six for H5). A test that cannot run
    # would shrink the family, so the size is recorded and checked by the paper's claim tests.
    res["holm_family_size"] = len(family)
    if family:
        rej, adj, _a, _b = multipletests([p for _n, p in family], alpha=0.05, method="holm")
        res["holm"] = {n: {"p": p, "p_holm": float(a), "reject_at_0.05": bool(rj)} for (n, p), a, rj in zip(family, adj, rej, strict=True)}
    scanned = sorted({".".join(tag.lstrip("v").split(".")[:2]) for tag in summary}, key=cohort_key)
    res["validation"] = validation(adir, scanned)
    res["exploratory"] = exploratory(rows, cat, frame, repos, arch)
    # co-occurrence of the platform security features named in part B section 8: secure boot, flash encryption,
    # signed applications, anti-rollback and download mode restriction. A feature counts when its item is in the safe state.
    core = {"secure_boot": "B1", "flash_encryption": "S1", "signed_apps": "B2", "anti_rollback": "B4", "download_mode_restricted": "D1"}
    combo = collections.Counter()
    for r in rows:
        combo[tuple(k for k, iid in core.items() if r["items"][iid][1] is True)] += 1
    res["co_occurrence_projects"] = {" + ".join(k) or "none of them": v for k, v in combo.most_common()}
    # part B section 8: the two frameworks compared on explicit choices only. For ESP-IDF these are the settings that a
    # project's own defaults files write (fragments stratum), because a full file also holds every generated default.
    tier1_ids = [it["id"] for it in cat["items"] if it["tier"] == 1]

    def explicit_side(r, safe_side):
        written = set(r.get("explicit") or [])
        return any(r["items"][i][1] is safe_side for i in tier1_ids if i in written)
    frag = [r for r in rows if r["stratum"] == "fragments"]
    res["explicit_choices_esp"] = {"projects": len(frag),
                                   "any_tier1_item_set_to_safe": frame.share((r, True, explicit_side(r, True)) for r in frag),
                                   "any_tier1_item_set_to_unsafe": frame.share((r, True, explicit_side(r, False)) for r in frag)}
    # sensitivity analyses on the headline items. N8 and N7b, whose defaults depend on the release line, were added
    # on 2026-12-01 after the analysis (method part B change log), so that the sensitivity covers every item of Table 3
    # whose share depends on the inferred release line
    head = ("B1", "S1", "M1", "N2", "B6", "N4", "N8", "N7b")
    sens = {"full_stratum_only": lambda r: r["stratum"] == "full", "application_class_only": lambda r: r["class"] == "application",
            "at_least_ten_commits": lambda r: (repos[r["repo"]].get("n_commits") or 0) >= 10,
            "release_line_from_stated_evidence": lambda r: r["line_rule"] in EVIDENCE_RULES}
    res["sensitivity"] = {}
    res["sensitivity_hypotheses"] = {"note": "H1 criterion and H2 test in each sensitivity subset, exploratory, no Holm correction"}
    head_cat = {"items": [it for it in cat["items"] if it["id"] in head]}
    for name, f in sens.items():
        # within a subset every repository again counts once (weights recomputed on the subset)
        sub = reweighted([r for r in rows if f(r)])
        fr = Frame(sub) if sub else None
        res["sensitivity"][name] = {iid: v["safe"] for iid, v in item_tables(sub, head_cat, fr).items()} if sub else {}
        if sub:
            res["sensitivity_hypotheses"][name] = {"h1": h1(sub, cat, fr), "h2": h2(sub, cat, fr)}
    shifted = os.path.join(adir, "esp_items_shifted.jsonl")
    if os.path.exists(shifted):
        # fragments and none strata resolved with the previous release line (part B, section 10)
        # a shifted file from an earlier run of stage 2 must not be mixed with a newer main file (review 2, C2)
        with open(os.path.join(adir, "stage2.json")) as f1, open(os.path.join(adir, "stage2_shifted.json")) as f2:
            main_inputs, shifted_inputs = json.load(f1).get("inputs"), json.load(f2).get("inputs")
        if not main_inputs or main_inputs != shifted_inputs:
            sys.exit("stage2_shifted.json was made by other code or from other inputs than stage2.json. Run stage 2 shifted again.")
        srows, _r = load(adir, "esp_items_shifted.jsonl")
        if {(r["repo"], r["dir"]) for r in srows} != {(r["repo"], r["dir"]) for r in rows}:
            sys.exit("esp_items_shifted.jsonl holds another set of projects than esp_items.jsonl. Run stage 2 shifted again.")
        add_project_flags(srows, cat)
        sfr = Frame(srows)
        res["sensitivity"]["previous_release_line_for_strata_without_full_file"] = {
            iid: v["safe"] for iid, v in item_tables(srows, head_cat, sfr).items()}
        res["sensitivity_hypotheses"]["previous_release_line_for_strata_without_full_file"] = {"h1": h1(srows, cat, sfr), "h2": h2(srows, cat, sfr)}
    single = one_per_owner(rows)
    for r in single:
        r["w_saved"], r["w"] = r["w"], 1.0
    fr = Frame(single)
    res["sensitivity"]["one_project_per_owner"] = {iid: v["safe"] for iid, v in item_tables(single, head_cat, fr).items()}
    res["sensitivity_hypotheses"]["one_project_per_owner"] = {"h1": h1(single, cat, fr), "h2": h2(single, cat, fr)}
    for r in single:
        r["w"] = r.pop("w_saved")
    with open(os.path.join(adir, out_name), "w") as f:
        json.dump(res, f, indent=1)
    print(json.dumps({"projects": len(rows), "owners": len(frame.owners), "items_reported": len(res["items"]),
                      "confirmatory_tests": len(family), "written": out_name}))


if __name__ == "__main__":
    main()
