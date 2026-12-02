"""Write every number the paper quotes as a LaTeX value, from the report's numbers.json.

usage: paper_numbers.py <numbers.json> <out.tex> [--partial] [--extra name=file.json ...]

Extra JSON files are flattened into keys name.field (scalars only, one level of nesting).

The paper never types a number by hand. It writes \\N{key}, and this file
defines each key from the analysis output (rule 5.4). A key that does not
exist stops the LaTeX run. With --partial the PDF carries a mark that the data
are incomplete, so that no draft built before the end of the collection can be
mistaken for results.
"""
import json
import math
import sys


def pct(x, d=1):
    return "n/a" if x is None else f"{100 * x:.{d}f}"


def signed_pct(x, d=1):
    """A percentage that can be negative, with a mathematical minus sign rather than a hyphen."""
    if x is None:
        return "n/a"
    value = round(100 * x, d)
    return f"$-${-value:.{d}f}" if value < 0 else f"{abs(value):.{d}f}"


def num(n):
    return "n/a" if n is None else f"{n:,}".replace(",", "{,}")


def p_value(p):
    if p is None:
        return "n/a"
    if p < 0.001:
        return "<0.001"
    return f"{p:.3f}"


def main():
    src, out = sys.argv[1:3]
    partial = "--partial" in sys.argv[3:]
    with open(src) as f:
        n = json.load(f)
    v = {}

    def share(prefix, e, d=1):
        if not e:
            return
        v[prefix] = pct(e["share"], d)
        v[prefix + ".lo"] = pct(e["ci"][0], d)
        v[prefix + ".hi"] = pct(e["ci"][1], d)
        v[prefix + ".n"] = num(e["projects"])
        v[prefix + ".k"] = num(e["projects_with_event"])
        v[prefix + ".owners"] = num(e["owners"])
        v[prefix + ".repos"] = num(e["repositories"])
        # the exact interval of the small count rule describes owners, not the weighted share, and is marked (part B 6)
        v[prefix + ".mark"] = "$^\\dagger$" if e.get("ci_method") == "clopper_pearson_on_owners" else ""

    for k, val in n["flow"].items():
        if isinstance(val, (int, float)):
            v["flow." + k] = num(val)
    f1 = n["flow"]
    # combined rows of Table I, so that the printed table adds up (checked by the claim test flow_adds_up)
    v["flow.frameworkrepoorcopy"] = num(f1.get("repositories_excluded_framework_repository", 0) + f1.get("repositories_excluded_framework_copy", 0))
    v["flow.outsidefirstframe"] = num(f1.get("projects_esp_second_frame_only", 0) + f1.get("projects_esp_other_framework_queries_only", 0))
    v["flow.hostandotherkits"] = num(f1.get("stage2_foreign_target_not_esp_idf", 0) + f1.get("stage2_foreign_esp8266_symbol", 0))
    v["flow.otherexclusions"] = num(f1.get("stage2_foreign_header_names_other_framework", 0) + f1.get("stage2_foreign_symbols_not_esp_idf", 0)
                                    + f1.get("stage2_resolver_errors", 0) + f1.get("stage2_foreign_no_line", 0))
    pop = n["population"]
    for k in ("projects", "repositories", "owners"):
        v["pop." + k] = num(pop[k])
    for group in ("by_stratum", "by_class", "by_line_rule", "by_target_rule"):
        for k, val in pop[group].items():
            v[f"pop.{group[3:]}.{k}"] = num(val)
            v[f"pop.{group[3:]}.{k}.pct"] = pct(val / pop["projects"])
    share("pop.anyhard", pop["projects_with_any_tier1_hardening"], 2)
    share("pop.anyweak", pop["projects_with_any_tier1_weakening"], 2)
    for iid, e in n["items"].items():
        if e["safe"] and e["safe"]["owners"] < 30:
            # part B section 6: items with fewer than 30 applicable owners are reported with counts only
            v[f"{iid}.safe.n"], v[f"{iid}.safe.k"] = num(e["safe"]["projects"]), num(e["safe"]["projects_with_event"])
            v[f"{iid}.safe.owners"] = num(e["safe"]["owners"])
            continue
        if e["safe"]:
            v[f"{iid}.unsafe"] = pct(1 - e["safe"]["share"], 2)
        share(f"{iid}.safe", e["safe"], 1)
        share(f"{iid}.safe2", e["safe"], 2)
        share(f"{iid}.default", e.get("default_safe"), 1)
        share(f"{iid}.hard", e.get("hardening"), 2)
        share(f"{iid}.weak", e.get("weakening"), 2)
        for state, count in (e.get("states") or {}).items():
            v[f"{iid}.state.{state}"] = num(count)
        if e.get("states"):
            v[f"{iid}.states.total"] = num(sum(e["states"].values()))
    if pop.get("projects_with_unused_configuration_files") is not None:
        v["pop.unusedfiles"] = num(pop["projects_with_unused_configuration_files"])
        v["pop.unusedfiles.pct"] = pct(pop["projects_with_unused_configuration_files"] / pop["projects"])
    for group, count in (n.get("unused_configuration_files_by_group") or {}).items():
        v[f"pop.unusedfiles.{group}"] = num(count)
    h1 = n["h1"]
    if h1.get("items"):
        v["h1.items"] = num(h1["items"])
        v["h1.median"] = pct(h1["median_share_at_default"], 1)
        v["h1.lo"], v["h1.hi"] = pct(h1["ci"][0], 1), pct(h1["ci"][1], 1)
        # two decimals, so that the interval is not printed as a single value (second revision round, 2026-12-01)
        v["h1.median2"] = pct(h1["median_share_at_default"], 2)
        v["h1.lo2"], v["h1.hi2"] = pct(h1["ci"][0], 2), pct(h1["ci"][1], 2)
        v["h1.min"] = pct(h1["smallest"], 1)
        v["h1.verdict"] = "supported" if h1["supported"] else "not supported"
    h2 = n["h2"]
    for k in ("owners_with_both_kinds_of_pairs", "pairs_with_unsafe_default", "pairs_with_safe_default", "hardening_departures", "weakening_departures",
              "owners_weakening_rate_higher", "owners_hardening_rate_higher", "owners_equal", "owners_both_rates_zero"):
        if k in h2:
            v["h2." + k] = num(h2[k])
    for k in ("pooled_hardening_rate", "pooled_weakening_rate"):
        if h2.get(k) is not None:
            v["h2." + k] = pct(h2[k], 2)
    if "p" in h2:
        v["h2.p"], v["h2.r"] = p_value(h2["p"]), f"{h2['rank_biserial']:.2f}"
    for k in ("pooled_hardening_rate_ci", "pooled_weakening_rate_ci"):
        if h2.get(k):
            base = "h2." + k[: -len("_ci")]
            v[base + ".lo"], v[base + ".hi"] = pct(h2[k][0], 2), pct(h2[k][1], 2)
    if h2.get("pooled_difference_ci"):
        # weakening rate minus hardening rate, owner bootstrap, in percentage points
        v["h2.pooled_difference.lo"], v["h2.pooled_difference.hi"] = signed_pct(h2["pooled_difference_ci"][0], 2), signed_pct(h2["pooled_difference_ci"][1], 2)
    if pop.get("projects_on_lines_2_0_to_3_0") is not None:
        v["pop.oldestlines"] = num(pop["projects_on_lines_2_0_to_3_0"])
    if pop.get("projects_with_own_kconfig_file") is not None:
        v["pop.ownkconfig"] = num(pop["projects_with_own_kconfig_file"])
        v["pop.ownkconfig.pct"] = pct(pop["projects_with_own_kconfig_file"] / pop["projects"])
    if pop.get("projects_line_moved_for_target") is not None:
        v["pop.linemovedfortarget"] = num(pop["projects_line_moved_for_target"])
    if n.get("holm_family_size") is not None:
        v["holm.familysize"] = num(n["holm_family_size"])
    x = n.get("exploratory") or {}
    for stratum, e in (x.get("h1_by_stratum") or {}).items():
        if e.get("items"):
            v[f"x.h1.{stratum}.items"] = num(e["items"])
            v[f"x.h1.{stratum}.median"] = pct(e["median_share_at_default"], 1)
            v[f"x.h1.{stratum}.lo"], v[f"x.h1.{stratum}.hi"] = pct(e["ci"][0], 1), pct(e["ci"][1], 1)
    for stratum, e in (x.get("any_departure_by_stratum") or {}).items():
        for k2, label in (("hardening", "hard"), ("weakening", "weak"), ("hardening_without_residue", "hardnr"),
                          ("weakening_without_residue", "weaknr")):
            share(f"x.any.{stratum}.{label}", e.get(k2), 2)

    def h2_keys(prefix, e):
        if not e:
            return
        for k2 in ("pooled_hardening_rate", "pooled_weakening_rate"):
            if e.get(k2) is not None:
                v[f"{prefix}.{k2}"] = pct(e[k2], 2)
            if e.get(k2 + "_ci"):
                v[f"{prefix}.{k2}.lo"], v[f"{prefix}.{k2}.hi"] = pct(e[k2 + "_ci"][0], 2), pct(e[k2 + "_ci"][1], 2)
        if e.get("pooled_difference_ci"):
            # weakening rate minus hardening rate, 95% bootstrap interval over owners, in percentage points
            v[f"{prefix}.pooled_difference.lo"], v[f"{prefix}.pooled_difference.hi"] = (signed_pct(e["pooled_difference_ci"][0], 2),
                                                                                      signed_pct(e["pooled_difference_ci"][1], 2))
        for k2 in ("owners_weakening_rate_higher", "owners_hardening_rate_higher", "owners_equal", "owners_with_both_kinds_of_pairs",
                   "hardening_departures", "weakening_departures"):
            if k2 in e:
                v[f"{prefix}.{k2}"] = num(e[k2])
        if "p" in e:
            v[f"{prefix}.p"], v[f"{prefix}.r"] = p_value(e["p"]), f"{e['rank_biserial']:.2f}"
    h2_keys("x.h2nr", x.get("h2_without_default_change_residue"))
    # H2 without the pairs of the two changed items in full files that state a first release before the change,
    # and without those and the pairs in files that state none (review 2, N2)
    h2_keys("x.h2sb", x.get("h2_without_pairs_stated_before_change"))
    h2_keys("x.h2sbns", x.get("h2_without_pairs_stated_before_change_or_not_stated"))
    origin = x.get("changed_item_pairs_in_full_files_by_stated_origin") or {}
    if origin:
        weak = {k: c for k, c in origin.items() if k.startswith("weakening_")}
        v["x.res.weakening"] = num(sum(weak.values()))
        for o in ("stated_before_change", "stated_after_change", "not_stated"):
            v[f"x.res.weakening.{o.replace('_', '')}"] = num(sum(c for k, c in weak.items() if k.endswith("_" + o)))
    for stratum, e in (x.get("h2_by_stratum") or {}).items():
        h2_keys(f"x.h2.{stratum}", e)
    for k2, c in (x.get("departure_sources") or {}).items():
        v[f"x.src.{k2}"] = num(c)
    for iid, e in (x.get("h3_what_changes") or {}).items():
        for side in ("before", "after"):
            f = e.get(f"fragments_{side}") or {}
            for k2 in ("projects", "writing_the_item", "writing_it_safe", "writing_it_unsafe"):
                if k2 in f:
                    v[f"x.h3.{iid}.frag.{side}.{k2}"] = num(f[k2])
            nc = e.get(f"none_{side}") or {}
            for k2 in ("projects", "safe"):
                if k2 in nc:
                    v[f"x.h3.{iid}.none.{side}.{k2}"] = num(nc[k2])
        for g, sh in (e.get("full_files_after_change") or {}).items():
            share(f"x.h3.{iid}.fullafter.{g}", sh, 1)
        for g, c in (e.get("full_files_after_change_counts") or {}).items():
            v[f"x.h3.{iid}.fullafter.{g}.count"], v[f"x.h3.{iid}.fullafter.{g}.notsafe"] = num(c["projects"]), num(c["not_safe"])
    for subset, e in (x.get("h4_by_subset") or {}).items():
        for k2, t in e.items():
            if isinstance(t, dict) and "z" in t:
                v[f"x.h4.{subset}.{k2}.z"], v[f"x.h4.{subset}.{k2}.p"] = f"{t['z']:.2f}", p_value(t["p"])
    mix = x.get("cohort_mix") or {}
    if mix:
        names = list(mix)
        for label, name in (("first", names[0]), ("last", names[-1])):
            c = mix[name]
            if c["projects"]:
                v[f"x.cohort.{label}.fullpct"] = pct(c["full"] / c["projects"], 0)
                v[f"x.cohort.{label}.commitdatepct"] = pct(c["line_from_commit_date"] / c["projects"], 0)
    for k2, items in (x.get("departures_by_item_and_stratum") or {}).items():
        total = sum(items.values())
        if total:
            top = max(items, key=items.get)
            v[f"x.dep.{k2}.total"], v[f"x.dep.{k2}.top"], v[f"x.dep.{k2}.topcount"] = num(total), top, num(items[top])
    w5 = x.get("h5_weakening_without_residue") or {}
    tested = {t: w5["terms"][t] for t in ("organisation", "workflow", "application") if t in (w5.get("terms") or {})}
    if tested:
        v["x.h5wnr.minp"] = p_value(min(t["p"] for t in tested.values()))
    sh = n.get("sensitivity_hypotheses") or {}
    for name_s, e in sh.items():
        if isinstance(e, dict) and "p" in (e.get("h2") or {}):
            v[f"sens.h2.{name_s}.p"] = p_value(e["h2"]["p"])
    meds = [e["h1"]["median_share_at_default"] for k2, e in sh.items() if isinstance(e, dict) and (e.get("h1") or {}).get("items")]
    if meds:
        v["sens.h1.minmedian"] = pct(min(meds), 1)
    for iid, e in n["h3"].items():
        for stratum in ("all_strata", "full_stratum", "other_strata"):
            x = e.get(stratum, {})
            share(f"h3.{iid}.{stratum}.before", x.get("before"))
            share(f"h3.{iid}.{stratum}.after", x.get("after"))
            if x.get("difference") is not None:
                v[f"h3.{iid}.{stratum}.diff"] = pct(x["difference"], 1)
                v[f"h3.{iid}.{stratum}.diff.lo"], v[f"h3.{iid}.{stratum}.diff.hi"] = pct(x["ci"][0], 1), pct(x["ci"][1], 1)
                v[f"h3.{iid}.{stratum}.p"] = p_value(x["p"])
        g = e.get("generated_before_now_after", {})
        v[f"h3.{iid}.sticky.n"], v[f"h3.{iid}.sticky.k"] = num(g.get("projects")), num(g.get("not_safe"))
    for k, e in n["h4"].items():
        if isinstance(e, dict) and "z" in e:
            v[f"h4.{k}.z"], v[f"h4.{k}.p"] = f"{e['z']:.2f}", p_value(e["p"])
    for outcome in ("hardening", "weakening"):
        for term, t in n["h5"].get(outcome, {}).get("terms", {}).items():
            key = f"h5.{outcome}.{term.replace('_', '')}"
            v[key + ".or"], v[key + ".lo"], v[key + ".hi"], v[key + ".p"] = f"{t['odds_ratio']:.2f}", f"{t['ci'][0]:.2f}", f"{t['ci'][1]:.2f}", p_value(t["p"])
        v[f"h5.{outcome}.events"] = num(n["h5"].get(outcome, {}).get("events"))
    v["h5.projects"], v["h5.owners"] = num(n["h5"].get("projects")), num(n["h5"].get("owners"))
    for name, e in n["holm"].items():
        v[f"holm.{name.replace('_', '')}"] = p_value(e["p_holm"])
        v[f"holm.{name.replace('_', '')}.reject"] = "yes" if e["reject_at_0.05"] else "no"
    val = n["validation"]
    rt = val["round_trip"]
    v["val.rt.projects"], v["val.rt.comparisons"], v["val.rt.agreement"] = num(rt["projects_with_both"]), num(rt["item_comparisons"]), pct(rt["agreement"], 1)
    if "items_defined_on_one_side_only" in rt:
        v["val.rt.onesided"] = num(rt["items_defined_on_one_side_only"])
    fpo = val.get("fingerprint_without_header_version") or {}
    if fpo.get("files_with_lock_or_workflow_line"):
        v["val.fpold.n"] = num(fpo["files_with_lock_or_workflow_line"])
        v["val.fpold.exact"] = pct(fpo["same_line"] / fpo["files_with_lock_or_workflow_line"], 1)
        v["val.fpold.within1"] = pct(fpo["within_one_line"] / fpo["files_with_lock_or_workflow_line"], 1)
    fp = val["fingerprint"]
    if fp["files_with_stated_version"]:
        v["val.fp.n"] = num(fp["files_with_stated_version"])
        v["val.fp.exact"] = pct(fp["exact_line"] / fp["files_with_stated_version"], 1)
        v["val.fp.within1"] = pct(fp["within_one_line"] / fp["files_with_stated_version"], 1)
    z = n.get("zephyr") or {}
    if z.get("population"):
        for k in ("applications", "repositories", "owners"):
            v["z." + k] = num(z["population"][k])
        for k, e in (z.get("summary") or {}).items():
            share("z." + k.replace("_", ""), e)
        for k, e in (z.get("context") or {}).items():
            share("z.ctx." + k.replace("_", ""), e)
        for sym, rule in (z.get("rules") or {}).items():
            share(f"z.rule.{sym}.against", rule.get("against"), 1)
            share(f"z.rule.{sym}.inline", rule.get("in_line"), 1)
        # the file rule corrected on 2026-12-01: the applications it touches and the results of the frozen rule
        for k, val in (z.get("selection") or {}).items():
            v["z.sel." + k] = num(val)
            v["z.sel." + k + ".pct"] = pct(val / z["population"]["applications"], 1)
        frozen = z.get("frozen_rule") or {}
        for k, e in (frozen.get("summary") or {}).items():
            share("z.frozen." + k, e)
        share("z.frozen.marker.TEST_RANDOM_GENERATOR", (frozen.get("markers") or {}).get("TEST_RANDOM_GENERATOR"))
        wu = z.get("without_unresolved_selection") or {}
        if wu:
            v["z.resolved.applications"] = num(wu["applications"])
            for k, e in (wu.get("summary") or {}).items():
                share("z.resolved." + k, e)
            share("z.resolved.marker.TEST_RANDOM_GENERATOR", (wu.get("markers") or {}).get("TEST_RANDOM_GENERATOR"))
        # without every application that the broader check of the second revision round marks (2026-12-01)
        wa = z.get("without_any_unresolved_selection") or {}
        if wa:
            v["z.resolvedall.applications"] = num(wa["applications"])
            for k, e in (wa.get("summary") or {}).items():
                share("z.resolvedall." + k, e)
            share("z.resolvedall.marker.TEST_RANDOM_GENERATOR", (wa.get("markers") or {}).get("TEST_RANDOM_GENERATOR"))
        share("z.marker.TEST_RANDOM_GENERATOR", (z.get("markers") or {}).get("TEST_RANDOM_GENERATOR"))
    args = sys.argv[3:]

    def flatten(prefix, val, depth=0):
        if isinstance(val, bool) or val is None:
            return
        if isinstance(val, dict) and depth < 4:
            for k2, v2 in val.items():
                flatten(f"{prefix}.{k2}", v2, depth + 1)
        elif isinstance(val, (int, float)):
            last = prefix.rsplit(".", 1)[-1]
            v[prefix] = pct(val, 1) if last in ("share", "file_coverage", "file_coverage_inside", "file_coverage_outside") else num(val)
        elif isinstance(val, list) and prefix.endswith(".ci") and len(val) == 2:
            v[prefix[:-3] + ".lo"], v[prefix[:-3] + ".hi"] = pct(val[0], 1), pct(val[1], 1)

    for i, a in enumerate(args):
        if a != "--extra":
            continue
        name, path = args[i + 1].split("=", 1)
        with open(path) as f:
            extra = json.load(f)
        if name == "res" and "release_target_combinations" not in extra:
            # a summary written by the selftest before it covered every release and chip (review 2, C2)
            sys.exit(f"{path} comes from an older resolver selftest. Run the resolver_selftest step of run_analysis.sh again.")
        if name == "zref":
            v["zref.rules"] = num(len(extra["rules"]))
            v["zref.base"] = num(sum(1 for r in extra["rules"] if r["profile"] == "base"))
            v["zref.strict"] = num(sum(1 for r in extra["rules"] if r["profile"] == "strict"))
            v["zref.markers"] = num(len(extra["not_secure_markers"]))
            continue
        if name == "gap":
            # exploratory comparison of the repositories of the second frame sample that the first frame missed or found
            for g in ("found", "missed"):
                v[f"gap.{g}.repositories"], v[f"gap.{g}.projects"] = num(extra["groups"][g]["repositories"]), num(extra["groups"][g]["projects"])
            for m, e in extra["measures"].items():
                key = "gap." + m.replace("_", "")
                for g in ("found", "missed"):
                    if e.get(g):
                        v[f"{key}.{g}"] = pct(e[g]["share"], 1)
                if e.get("difference_ci"):
                    v[f"{key}.diff"] = signed_pct(e["difference"], 1)
                    v[f"{key}.diff.lo"], v[f"{key}.diff.hi"] = signed_pct(e["difference_ci"][0], 1), signed_pct(e["difference_ci"][1], 1)
            for m, e in (extra.get("repository_measures") or {}).items():
                key = "gap." + {"build_files_widely_copied": "copied"}.get(m, m.replace("_", ""))
                for g in ("found", "missed"):
                    if e.get(g):
                        v[f"{key}.{g}"] = pct(e[g]["share"], 1)
                if e.get("difference_ci"):
                    v[f"{key}.diff.lo"], v[f"{key}.diff.hi"] = signed_pct(e["difference_ci"][0], 1), signed_pct(e["difference_ci"][1], 1)
            # estimate: if the missed repositories were counted, a share would move by (missed share of repositories) x difference
            # the missed share of the compared repositories, with the design weights of the sample
            w_missed, w_found = extra["groups"]["missed"]["design_weight"], extra["groups"]["found"]["design_weight"]
            missed_share = w_missed / (w_missed + w_found)
            v["gap.missed.share"] = pct(missed_share, 1)
            v["gap.N8unsafe.shift"] = pct(missed_share * abs(extra["measures"]["N8_unsafe"]["difference"]), 1)
            items = [m for m in extra["measures"] if m[:2] in ("B1", "S1", "M1", "N4", "N1", "B6")]
            v["gap.otheritems.maxdiff"] = pct(max(abs(extra["measures"][m]["difference"]) for m in items), 1)
            continue
        if name == "board":
            # exploratory check of configuration files named after a board (threats to validity)
            diffs = extra["differences_by_item"]
            others = [sum(d.values()) for iid, d in diffs.items() if iid not in ("N7b", "N8")]
            v["board.maxother"] = num(max(others) if others else 0)
            rel = extra["release_of_board_file_where_N7b_or_N8_differs"].get("N8", {})
            v["board.N8.differ"] = num(sum(rel.values()))
            v["board.N8.older"] = num(rel.get("file_release_older", 0))
        if name == "hand":
            # hand check of part B section 9, filled by an independent reader
            for col in ("unit", "class", "target", "line"):
                e = extra.get(col) or {}
                if e.get("agreement") is not None:
                    v[f"hand.{col}.agreement"], v[f"hand.{col}.rated"] = pct(e["agreement"], 1), num(e["rated"])
                    v[f"hand.{col}.disagree"] = num(e["rated"] - e["agree"])
                for part in ("read_from_a_file", "inferred"):
                    sub = e.get(part) or {}
                    if sub.get("agreement") is not None:
                        v[f"hand.{col}.{part}.agreement"], v[f"hand.{col}.{part}.rated"] = pct(sub["agreement"], 1), num(sub["rated"])
                        v[f"hand.{col}.{part}.disagree"] = num(sub["rated"] - sub["agree"])
                    if "pipeline_newer" in sub:
                        v[f"hand.{col}.{part}.newer"] = num(sub["pipeline_newer"])
            v["hand.unit.yesno"] = num(extra["unit"].get("pipeline_yes_reader_no", 0))
            v["hand.n.esp"], v["hand.n.zephyr"] = num(extra["sample"]["esp_idf"]), num(extra["sample"]["zephyr"])
            continue
        if name == "handspot":
            # a person's check of 20 rows of the hand check, when an AI agent filled the sheet
            v["hand.spot.rows"], v["hand.spot.checked"] = num(extra["rows"]), num(extra["answers_checked"])
            v["hand.spot.confirmed"] = num(extra["answers_confirmed"])
            continue
        if name == "rater2":
            # second rater of the catalogue (threats to validity), filled by a person. The sample is stratified by
            # the first decision, so agreement is given per stratum next to the sample kappa.
            if extra.get("rated"):
                v["rater2.rated"], v["rater2.agreement"] = num(extra["rated"]), pct(extra["agreement"], 1)
                v["rater2.kappa"] = "n/a" if extra.get("kappa") is None else f"{extra['kappa']:.2f}"
                for first in ("include", "exclude"):
                    e = extra.get(f"first_{first}") or {}
                    if e.get("rated"):
                        v[f"rater2.{first}.rated"], v[f"rater2.{first}.agree"] = num(e["rated"]), num(e["agree"])
                        v[f"rater2.{first}.candidates"] = num(e["candidates"])
                v["rater2.weighted"] = pct(extra["weighted_agreement"], 1)
                adj = extra.get("adjudication")
                if adj:
                    v["rater2adj.disagree"], v["rater2adj.missed"] = num(adj["disagreements"]), num(adj.get("catalogue_missed_rule_a", 0))
                    v["rater2adj.tiertwo"], v["rater2adj.exclusion"] = num(adj.get("tier2_rule_not_on_sheet", 0)), num(adj.get("exclusion_not_on_sheet", 0))
                    v["rater2adj.explained"] = num(adj.get("tier2_rule_not_on_sheet", 0) + adj.get("exclusion_not_on_sheet", 0))
            continue
        if name == "xval":
            # exploratory breakdowns of the validation (tools/explore_validation.py, added 2026-12-01)
            ft = extra["file_and_tree"]
            v["xval.ft.projects"], v["xval.ft.fullprojects"] = num(ft["projects"]), num(ft["full_file_projects_evaluated"])
            v["xval.ft.omits.pairs"] = num(ft["file_omits_item_tree_applies"]["pairs"])
            tna = ft["file_value_tree_does_not_apply"]
            v["xval.ft.treena.pairs"], v["xval.ft.treena.top"], v["xval.ft.treena.toppairs"] = num(tna["pairs"]), tna["top_item"], num(tna["top_item_pairs"])
            differ = ft["both_apply_values_differ"]
            v["xval.ft.differ.pairs"], v["xval.ft.differ.tier1"] = num(differ["pairs"]), num(differ["tier1_pairs"])
            ex2 = extra["departure_exclusions"]
            v["xval.excl.pairs"], v["xval.excl.share"] = num(ex2["tier1_pairs_with_state_without_departure"]), pct(ex2["share_of_departure_pairs"], 2)
            for iid, c in extra["round_trip_by_item"].items():
                v[f"xval.rt.{iid}.safe"], v[f"xval.rt.{iid}.missed"] = num(c.get("full_file_safe", 0)), num(c.get("full_safe_fragments_unsafe", 0))
                v[f"xval.rt.{iid}.unsafe.missed"] = num(c.get("full_unsafe_fragments_safe", 0))
            for g, c in extra["round_trip_by_own_kconfig"].items():
                v[f"xval.rt.{g}.agreement"] = pct(c["agreement"], 2)
            b = extra["catalogue_bound"]
            v["xval.bound.down"], v["xval.bound.up"] = pct(b["h1_median_one_rank_down"], 2), pct(b["h1_median_one_rank_up"], 2)
            v["xval.bound.repos"], v["xval.bound.maxchange"] = num(b["repositories_departing"]), pct(b["weighted_share_max_change"], 3)
            # second revision round: the bound rounded up, as an upper limit must not be rounded down, and its denominator
            if b.get("weighted_share_max_change_points_rounded_up") is not None:
                v["xval.bound.maxchange.up"] = f"{b['weighted_share_max_change_points_rounded_up']:.3f}"
                v["xval.bound.population"] = num(b["population_repositories"])
            for iid, e in (extra.get("departure_exclusions_by_item") or {}).items():
                v[f"xval.excl.{iid}.pairs"], v[f"xval.excl.{iid}.prevalence"] = num(e["excluded_pairs"]), num(e["prevalence_projects"])
                v[f"xval.excl.{iid}.departure"] = num(e["departure_projects"])
            spread = extra.get("h1_item_spread") or {}
            if spread:
                v["xval.spread.items"], v["xval.spread.atleast98"] = num(spread["items"]), num(spread["at_least"]["0.98"])
                for iid, s in spread["below_0.98"].items():
                    v[f"xval.spread.below.{iid}"] = pct(s, 1)
            continue
        if name == "xsel":
            # exploratory check of the defaults files that ESP-IDF build files name (tools/explore_selection.py, second
            # revision round of 2026-12-01). Upper limits are rounded up, so that they are never understated.
            v["xsel.setting"], v["xsel.marked"] = num(extra["projects_setting_sdkconfig_defaults"]), num(extra["marked"])
            v["xsel.markednofull"] = num(extra["marked_without_full_file"])
            v["xsel.maxchange.up"] = f"{math.ceil(10 * extra['largest_change_points']) / 10:.1f}"
            v["xsel.h1.all"], v["xsel.h1.without"] = pct(extra["h1_median_all"], 2), pct(extra["h1_median_without_marked"], 2)
            tf = extra.get("target_files_without_base")
            if tf:
                # the corrected rule for the defaults file of a chip target next to the frozen rule (2026-12-02). The largest
                # change of a safe share is rounded up, because the paper states it as a limit
                v["xsel.tf.projects"] = num(tf["projects_holding_a_target_file_without_its_base_file"])
                v["xsel.tf.moved"], v["xsel.tf.full"] = num(tf["projects_moved_from_fragments_to_none"]), num(tf["projects_with_a_full_file"])
                v["xsel.tf.pairs"] = num(tf["pairs_of_project_and_item_that_change"])
                v["xsel.tf.maxchange.up"] = f"{math.ceil(100 * tf['largest_safe_share_change_points']) / 100:.2f}"
                v["xsel.tf.h1.frozen"], v["xsel.tf.h1.corrected"] = pct(tf["h1_median_frozen_rule"], 2), pct(tf["h1_median_corrected_rule"], 2)
            continue
        if name == "cat":
            v["cat.releases"] = num(len(extra["releases_scanned"]))
        if name == "cov":
            # checks of the design weighted coverage estimate (src/coverage.py)
            for fw, c in extra["coverage"].items():
                dw = c.get("design_weighted")
                if not dw:
                    continue
                lc = dw["links_check"]
                v[f"cov.dw.{fw}.linksobs"] = pct(lc["observed_links_in_sizes"] / lc["observed_links"], 1)
                v[f"cov.dw.{fw}.linkspred"] = pct(lc["predicted_sampled_links_observed"] / lc["predicted_sampled_links"], 1)
                v[f"cov.dw.{fw}.calibration"] = pct(dw["estimated_repositories_found_by_first_frame"] / dw["first_frame_repositories_with_matching_file"], 1)
                v[f"cov.dw.{fw}.estfirst"] = num(round(dw["estimated_repositories_found_by_first_frame"]))
                v[f"cov.dw.{fw}.withoutsizes"] = num(dw["repositories_without_sizes"])
                v[f"cov.dw.{fw}.share"], v[f"cov.dw.{fw}.lo"], v[f"cov.dw.{fw}.hi"] = pct(dw["share"], 1), pct(dw["ci"][0], 1), pct(dw["ci"][1], 1)
                v[f"cov.dw.{fw}.diff"] = pct(c["share"] - dw["share"], 1)
                lo, hi = dw["estimated_repositories_found_by_first_frame_ci"]
                v[f"cov.dw.{fw}.estfirst.lo"], v[f"cov.dw.{fw}.estfirst.hi"] = num(round(lo)), num(round(hi))
                v[f"cov.dw.{fw}.listed"] = num(dw["first_frame_repositories_with_matching_file"])
                v[f"cov.dw.{fw}.plainfirst"] = num(round(dw["plain_sample_implied_first_frame_repositories"]))
                rr = dw["visibility_variant"]["return_rate_by_copies"]
                v[f"cov.dw.{fw}.return.one"], v[f"cov.dw.{fw}.return.five"] = pct(rr["1"], 1), pct(rr["5+"], 1)
                v[f"cov.dw.{fw}.variant"] = pct(dw["visibility_variant"]["share"], 1)
                for g, e in dw["by_bins_spanned"].items():
                    v[f"cov.dw.{fw}.bym.{'one' if g == '1' else 'two' if g == '2' else 'three'}"] = pct(e["share_found_by_first_frame"], 1)
            variant_diffs = [abs(c["design_weighted"]["share"] - c["design_weighted"]["visibility_variant"]["share"])
                             for c in extra["coverage"].values() if c.get("design_weighted")]
            if variant_diffs:
                v["cov.dw.variantmaxdiff"] = f"{100 * max(variant_diffs):.1f}"
        flatten(name, extra)
    for target, c in (n.get("defaults") or {}).items():
        for k, val in c.items():
            if isinstance(val, int):
                v[f"def.{target}.{k}"] = num(val)
    v["def.changes"] = num(len(n.get("default_changes_esp32") or []))
    by_line = n.get("protections_by_line_esp32") or {}
    if by_line:
        order = sorted(by_line, key=lambda x: tuple(int(p) for p in x.split(".")))
        v["def.protections.firstline"], v["def.protections.lastline"] = order[0], order[-1]
        v["def.protections.first"], v["def.protections.last"] = num(by_line[order[0]]), num(by_line[order[-1]])
    # largest change of a headline share across the sensitivity analyses, in percentage points
    sens = n.get("sensitivity") or {}
    devs = {}
    for _name, d in sens.items():
        for iid, e in d.items():
            if e and n["items"].get(iid, {}).get("safe"):
                devs.setdefault(iid, []).append(abs(e["share"] - n["items"][iid]["safe"]["share"]))
    if devs:
        # the items whose default does not depend on the release line (N2 is reported apart, as its base is small)
        v["sens.maxdev"] = f"{100 * max(max(x) for iid, x in devs.items() if iid not in ('N2', 'N8', 'N7b')):.1f}"
        v["sens.maxdev.N2"] = f"{100 * max(devs.get('N2', [0])):.1f}"
    for name_s, d in sens.items():
        # N8 and N7b, whose defaults depend on the release line, are given per subset (added 2026-12-01)
        for iid in ("N8", "N7b"):
            if (d or {}).get(iid):
                v[f"sens.{name_s}.{iid}"] = pct(d[iid]["share"], 1)
    ex = n.get("explicit_choices_esp") or {}
    if ex.get("projects"):
        v["exp.esp.projects"] = num(ex["projects"])
        share("exp.esp.safe", ex.get("any_tier1_item_set_to_safe"), 1)
        share("exp.esp.unsafe", ex.get("any_tier1_item_set_to_unsafe"), 1)
    co = n.get("co_occurrence") or {}
    total = sum(co.values())
    if total:
        # unweighted project counts (the co-occurrence table of part B section 8 counts projects)
        v["co.none"] = num(co.get("none of them", 0))
        v["co.none.pct"] = pct(co.get("none of them", 0) / total, 2)
        v["co.any"] = num(total - co.get("none of them", 0))
        v["co.sbfe"] = num(sum(c for k, c in co.items() if all(x in k for x in ("secure_boot", "flash_encryption"))))
        five = ("secure_boot", "flash_encryption", "signed_apps", "anti_rollback", "download_mode_restricted")
        v["co.allfive"] = num(sum(c for k, c in co.items() if all(x in k.split(" + ") for x in five)))
    v = {k.replace("_", "").replace(" ", ""): val for k, val in v.items()}
    with open(out, "w") as f:
        f.write("% Generated by tools/paper_numbers.py from numbers.json. Do not edit by hand.\n")
        f.write("\\newif\\ifpartialdata\\partialdata" + ("true" if partial else "false") + "\n")
        # the hand check of part B section 9 is filled by the owner, the text shows a placeholder until then
        # the hand check is shown once the reader's sheet was compared and a person checked part of its answers
        f.write("\\newif\\ifhandcheck\\handcheck" + ("true" if "hand.n.esp" in v else "false") + "\n")
        f.write("\\newif\\ifhandspot\\handspot" + ("true" if "hand.spot.rows" in v else "false") + "\n")
        f.write("\\newif\\ifsecondrater\\secondrater" + ("true" if "rater2.rated" in v else "false") + "\n")
        for k in sorted(v):
            f.write(f"\\expandafter\\def\\csname num@{k}\\endcsname{{{v[k]}}}\n")
    print(f"{len(v)} values written to {out}{' (partial data)' if partial else ''}")


if __name__ == "__main__":
    main()
