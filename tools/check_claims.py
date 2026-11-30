#!/usr/bin/env python3
"""Checks every worded claim of the paper against the data it rests on.

usage: check_claims.py <paper_dir> <report_dir> <analysis_dir> <results_name> [--partial]

Rule 5.4 makes every number of the paper traceable, which the \\N macros do. Words
such as "most", "almost never", "decreases" or "no association" are claims as well,
and they can become false when the data change. Each claim below names the file of
the paper that states it, an anchor text that must still be in that file, and a
test on the analysis output. A failing claim means that the text must change, not
the test. A claim whose anchor is gone fails too, so that text and tests stay
together. With --partial, a claim whose data do not exist yet is reported as SKIP.
Exit status 1 when any claim fails.
"""
import json
import os
import re
import sys

ALPHA = 0.05
SMALL = 0.05            # "almost never", "stay off": below five percent of applicable projects
MIN_OWNERS = 100        # the H1 rule for items with enough data


def load(path):
    if not os.path.exists(path):
        return None
    with open(path) as f:
        return json.load(f)


class Data:
    def __init__(self, report_dir, adir, results_name):
        self.n = load(os.path.join(report_dir, "numbers.json"))
        self.r = load(os.path.join(adir, results_name))
        self.cov = load(os.path.join(adir, "coverage.json"))
        self.res = load(os.path.join(adir, "resolver_selftest.json"))
        self.second = load(os.path.join(adir, "second_method.json"))
        self.board = load(os.path.join(adir, "explore_board_files.json"))
        self.gap = load(os.path.join(adir, "explore_frame_gap.json"))
        root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
        self.hand = load(os.path.join(root, "out", "hand_check", "agreement.json"))
        self.rater = load(os.path.join(root, "out", "second_rater", "agreement.json"))
        self.rater_items = load(os.path.join(adir, "explore_rater_items.json"))
        self.stage2 = load(os.path.join(adir, "stage2.json"))
        self.adir = adir

    def holm(self, key):
        return self.r["holm"][key]["reject_at_0.05"]

    def item(self, iid):
        return self.r["items"][iid]

    def tier1(self, polarity):
        return [iid for iid, v in self.r["items"].items() if v["tier"] == 1 and v["polarity"] == polarity
                and v.get("safe") and v["safe"]["owners"] >= MIN_OWNERS]


def applies_by_default(d):
    """Items that apply under the framework defaults on the ESP32 or the ESP32-C6. Items that only apply after another
    option is switched on (for example the mode of flash encryption) are conditional and are reported apart."""
    out = set()
    for target in ("esp32", "esp32c6"):
        for ids in (d.n["defaults"][target].get("items") or {}).values():
            out.update(ids)
    return out


def protections_stay_off(d):
    """Tier 1 protections that apply by default and are off by default for most projects: among the projects whose
    default is off, under five percent switch them on (hardening departures divided by the share with an unsafe default)."""
    rates = []
    default_items = applies_by_default(d)
    for i in [x for x in d.tier1("protection") if x in default_items]:
        v = d.item(i)
        off = 1 - v["default_safe"]["share"]
        if off >= 0.5:
            rates.append((v["departure_hardening"]["share"] / off, i))
    worst = max(rates, default=None)
    return worst is not None and worst[0] < SMALL, f"largest rate of switching on {worst}"


def weakenings_stay_off(d):
    """Tier 1 weakenings that are off by default for most projects: among the projects whose default is off,
    under five percent switch them on. N2 is left out because it applies only after the insecure unlock."""
    rates = []
    default_items = applies_by_default(d)
    for i in d.tier1("weakening"):
        v = d.item(i)
        on_safe = v["default_safe"]["share"]
        if on_safe >= 0.5 and i in default_items:
            rates.append((v["departure_weakening"]["share"] / on_safe, i))
    worst = max(rates, default=None)
    return worst is not None and worst[0] < SMALL, f"largest rate of switching on {worst}"


def flip(d, iid, before_line, after_line):
    h = d.r["h3_default_changes"][iid]
    a = h["all_strata"]
    ok = (h["before_line"], h["after_line"]) == (before_line, after_line) and a["before"]["share"] < 0.5 < a["after"]["share"] and d.holm("h3_" + iid)
    return ok, f"{iid} {h['before_line']}->{h['after_line']} safe {a['before']['share']:.3f}->{a['after']['share']:.3f} holm {d.holm('h3_' + iid)}"


def followed(d):
    a, da = flip(d, "N8", "5.5", "6.0")
    b, db = flip(d, "N7b", "4.4", "5.0")
    return a and b, f"{da}. {db}"


def weaken_at_least_as_often(d):
    h = d.r["h2_asymmetry"]
    ok = h["pooled_weakening_rate"] >= h["pooled_hardening_rate"] and h["owners_weakening_rate_higher"] >= h["owners_hardening_rate_higher"]
    return ok, (f"pooled weakening {h['pooled_weakening_rate']:.5f} hardening {h['pooled_hardening_rate']:.5f}, owners weakening higher "
                f"{h['owners_weakening_rate_higher']} hardening higher {h['owners_hardening_rate_higher']}")


def h1_supported(d):
    h = d.r["h1_default_following"]
    return bool(h["supported"]), f"median {h['median_share_at_default']:.4f} interval {h['ci']}"


def h1_lowest_is_n2(d):
    ids = d.r["h1_default_following"]["item_ids"]
    low = min(ids, key=lambda i: d.item(i)["departure_none"]["share"])
    return low == "N2", f"lowest {low}"


def n2_conditional(d):
    n2, n1 = d.item("N2"), d.item("N1")
    on = n1["states"].get("on", 0)
    ok = n2["safe"]["share"] < 0.5 and n2["safe"]["projects"] <= 1.01 * on
    return ok, f"N2 safe {n2['safe']['share']:.3f} over {n2['safe']['projects']} projects, N1 unlocked in {on}"


def n8_mixed(d):
    s = d.item("N8")["default_safe"]["share"]
    return 0.05 < s < 0.95, f"N8 default safe share {s:.3f}"


def defaults_esp32(d):
    c = d.n["defaults"]["esp32"]
    items = {k: set(v) for k, v in c["items"].items()}
    ok = (c["line"] == "6.1" and items.get("tier1_protection_unsafe") == {"B1", "B2", "S1", "M1", "N4", "H3d"}
          and items.get("tier1_protection_safe") == {"N10", "N11"} and items.get("tier1_weakening_unsafe") == {"N5c", "N5e", "N9"})
    return ok, f"line {c['line']}, {sorted((k, sorted(v)) for k, v in items.items() if k.startswith('tier1'))}"


def defaults_esp32c6(d):
    c6, c = d.n["defaults"]["esp32c6"]["items"], d.n["defaults"]["esp32"]["items"]
    ok = ({"S4", "I1"} <= set(c6.get("tier1_protection_unsafe", []))
          and set(c6.get("tier1_protection_safe", [])) - set(c.get("tier1_protection_safe", [])) == {"M2", "H1"})
    return ok, f"C6 unsafe {c6.get('tier1_protection_unsafe')}, C6 safe {c6.get('tier1_protection_safe')}"


def default_changes(d):
    ch = {(c["item"], c["from_line"], c["to_line"], c["from_state"], c["to_state"]) for c in d.n["default_changes_esp32"]}
    want = {("N7b", "4.4", "5.0", "on", "off"), ("N8", "5.5", "6.0", "on", "off")}
    return ch == want, f"{sorted(ch)}"


def default_changes_all_chips(d):
    """The same two items, and no other, changed between a safe and an unsafe default on every chip that both lines of
    the change support (out/baselines/esp-idf/summary.json lists the chips of each release)."""
    summary = load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out", "baselines", "esp-idf", "summary.json"))
    chips = {".".join(tag.lstrip("v").split(".")[:2]): set(v["targets"]) for tag, v in summary.items()}
    got = {}
    for c in d.n["default_changes_all_targets"]:
        got.setdefault((c["item"], c["from_line"], c["to_line"]), set()).add(c["target"])
    want = {("N7b", "4.4", "5.0"), ("N8", "5.5", "6.0")}
    ok = set(got) == want and all(got[k] == chips[k[1]] & chips[k[2]] for k in want)
    return ok, f"{ {k: len(v) for k, v in got.items()} }"


def coverage_overstated(d):
    """The design weighted coverage lies below the share of the sample fixed in advance, for both frameworks."""
    c = d.cov["coverage"]
    got = {fw: (c[fw]["share"], c[fw]["design_weighted"]["share"]) for fw in ("esp", "zephyr")}
    return all(dw < plain for plain, dw in got.values()), f"{got}"


def coverage_more_bins(d):
    """In the sample, repositories whose files span three or more bins were found by the first frame more often than
    repositories whose files lie in one bin, for both frameworks."""
    c = d.cov["coverage"]
    got = {fw: {g: c[fw]["design_weighted"]["by_bins_spanned"][g]["share_found_by_first_frame"] for g in ("1", "3+")} for fw in ("esp", "zephyr")}
    return all(v["3+"] > v["1"] for v in got.values()), f"{got}"


def coverage_intervals(d):
    """Both coverage estimates lie inside their own intervals (the corrected bootstrap)."""
    c = d.cov["coverage"]
    ok = all(c[fw]["ci"][0] <= c[fw]["share"] <= c[fw]["ci"][1]
             and c[fw]["design_weighted"]["ci"][0] <= c[fw]["design_weighted"]["share"] <= c[fw]["design_weighted"]["ci"][1]
             for fw in ("esp", "zephyr"))
    return ok, f"{ {fw: (c[fw]['share'], c[fw]['ci'], c[fw]['design_weighted']['share'], c[fw]['design_weighted']['ci']) for fw in ('esp', 'zephyr')} }"


def coverage_calibration(d):
    """The interval of the weighted count of first frame repositories with a matching file holds the count of the
    stored listings for both frameworks, and the plain sample implies a count outside it."""
    out, ok = {}, True
    for fw in ("esp", "zephyr"):
        dw = d.cov["coverage"][fw]["design_weighted"]
        lo, hi = dw["estimated_repositories_found_by_first_frame_ci"]
        listed, plain = dw["first_frame_repositories_with_matching_file"], dw["plain_sample_implied_first_frame_repositories"]
        ok &= lo <= listed <= hi and not lo <= plain <= hi
        out[fw] = (round(lo), listed, round(hi), round(plain))
    return ok, f"{out}"


def coverage_copies_returned_less(d):
    """In the sampled bins the search returned files whose content five or more sampled repositories hold less often
    than files whose content no other sampled repository holds, for both frameworks."""
    rr = {fw: d.cov["coverage"][fw]["design_weighted"]["visibility_variant"]["return_rate_by_copies"] for fw in ("esp", "zephyr")}
    return all(v["5+"] < v["1"] for v in rr.values()), f"{rr}"


def coverage_zephyr_one_in_five(d):
    """About one in five: the design weighted Zephyr coverage lies between 75 and 85 percent."""
    s = d.cov["coverage"]["zephyr"]["design_weighted"]["share"]
    return 0.75 <= s <= 0.85, f"{s:.4f}"


def gap_copied(d):
    """The missed repositories more often hold only widely copied project build files: the interval of the difference
    (missed minus found) lies above zero (exploratory, design weighted)."""
    ci = d.gap["repository_measures"]["build_files_widely_copied"]["difference_ci"]
    return ci[0] > 0, f"{ci}"


def hand_unit_direction(d):
    """Every disagreement on the unit is a directory that the pipeline counted and the reader did not."""
    u = d.hand["unit"]
    return u["rated"] - u["agree"] == u["pipeline_yes_reader_no"] > 0, f"{u}"


def hand_target_inferred_low(d):
    """Chips read from a file agree more often than chips taken from the framework default (where the repository names a chip)."""
    t = d.hand["target"]
    return t["read_from_a_file"]["agreement"] > t["inferred"]["agreement"], f"{t}"


def hand_line_newer(d):
    """In most disagreements of the inferred release lines, the pipeline's line was the newer one."""
    e = d.hand["line"]["inferred"]
    return e["pipeline_newer"] > (e["rated"] - e["agree"]) / 2, f"{e}"


def chip_defaults_agree(d):
    """No catalogue item has a default that is safe on one chip and unsafe on another in the same release line, while
    some items apply on some chips only."""
    c = d.n["chip_defaults"]
    return not c["items_with_safe_state_differing_between_chips"] and bool(c["items_whose_applicability_differs_between_chips"]), f"{c}"


def rater_adjudicated(d):
    """The adjudication names every disagreement of the second rater (catalogue_second_rater.py checks the symbols), and
    the tier 2 class holds exactly the disagreements where the catalogue included and the rater excluded."""
    a = d.rater["adjudication"]
    inc_disagree = d.rater["first_include"]["rated"] - d.rater["first_include"]["agree"]
    ok = a["disagreements"] == d.rater["rated"] - d.rater["agree"] and a.get("tier2_rule_not_on_sheet", 0) == inc_disagree
    return ok, f"{a}"


def rater_items_negligible(d):
    """The options that the catalogue missed are written by few repositories, and at most one departs from a default."""
    e = d.rater_items
    return e["repositories_writing_either"] < 50 and e["repositories_departing_either"] <= 1, f"{e}"


def gap_ci(d, measure):
    return d.gap["measures"][measure]["difference_ci"]


def gap_composition(d):
    """In the sample of the second frame, the repositories the first frame missed hold more full files and more
    applications: the interval of each difference (missed minus found) lies above zero (exploratory)."""
    full, app = gap_ci(d, "stratum_full"), gap_ci(d, "class_application")
    return full[0] > 0 and app[0] > 0, f"full {full}, application {app}"


def gap_same_departures(d):
    """The shares without any tier 1 departure, with any hardening and with any weakening do not differ between the
    groups: each interval of the difference holds zero (exploratory)."""
    cis = {m: gap_ci(d, m) for m in ("no_tier1_departure", "any_tier1_hardening", "any_tier1_weakening")}
    return all(lo <= 0 <= hi for lo, hi in cis.values()), f"{cis}"


def gap_n8(d):
    """Provisioning without security (N8) is kept more often in the missed repositories: the interval of the
    difference (missed minus found) lies above zero, so counting them would lower the safe share of N8 (exploratory)."""
    ci = gap_ci(d, "N8_unsafe")
    return ci[0] > 0, f"N8 unsafe difference {ci}"


def gap_other_items(d):
    """The point estimates of the other six compared items differ by less than two percentage points between the groups."""
    diffs = {m: e["difference"] for m, e in d.gap["measures"].items() if m[:2] in ("B1", "S1", "M1", "N4", "N1", "B6")}
    return len(diffs) == 6 and max(abs(x) for x in diffs.values()) < 0.02, f"{ {k: round(x, 4) for k, x in diffs.items()} }"


def h5_application(d):
    t = d.r["h5_correlates"]["hardening"]["terms"]["application"]
    return t["odds_ratio"] < 1 and d.holm("h5_hardening_application"), f"OR {t['odds_ratio']:.3f} holm {d.holm('h5_hardening_application')}"


def h5_no_other(d):
    keys = ["h5_hardening_organisation", "h5_hardening_workflow", "h5_weakening_organisation", "h5_weakening_workflow"]
    rej = [k for k in keys if d.holm(k)]
    return not rej, f"rejected {rej}"


def h5_class_weakening(d):
    return not d.holm("h5_weakening_application"), f"holm reject {d.holm('h5_weakening_application')}"


def h5_versions_agree(d):
    h5 = d.r["h5_correlates"]
    if "preregistered" not in h5:
        return None, "no preregistered version in the results"
    diffs = []
    for out in ("hardening", "weakening"):
        for term in ("organisation", "workflow", "application"):
            a, b = h5["preregistered"][out]["terms"][term], h5["amended_with_configuration_only"][out]["terms"][term]
            if (a["p"] < ALPHA) != (b["p"] < ALPHA) or (a["p"] < ALPHA and (a["odds_ratio"] < 1) != (b["odds_ratio"] < 1)):
                diffs.append(f"{out}.{term}")
    return not diffs, f"terms that differ {diffs}"


def h4_stack_down(d):
    z = d.r["h4_trend"]["stack_protector_on"]["z"]
    return z < 0 and d.holm("h4_stack_protector_on"), f"z {z:.2f} holm {d.holm('h4_stack_protector_on')}"


def h5_none(d):
    keys = [k for k in d.r["holm"] if k.startswith("h5_")]
    rej = [k for k in keys if d.holm(k)]
    return len(keys) == 6 and not rej, f"rejected {rej} of {len(keys)}"


def h5_smallest_is_class_hardening(d):
    keys = [k for k in d.r["holm"] if k.startswith("h5_")]
    low = min(keys, key=lambda k: d.r["holm"][k]["p_holm"])
    return low == "h5_hardening_application", f"smallest {low}"


def h4_hardening_flat(d):
    z = d.r["h4_trend"]["any_tier1_hardening"]["z"]
    return not d.holm("h4_any_tier1_hardening"), f"z {z:.2f} holm {d.holm('h4_any_tier1_hardening')}"


def h4_no_increase(d):
    z = d.r["h4_trend"]["any_tier1_hardening"]["z"]
    return not (z > 0 and d.holm("h4_any_tier1_hardening")), f"z {z:.2f} holm {d.holm('h4_any_tier1_hardening')}"


def h4_hardening_down(d):
    z = d.r["h4_trend"]["any_tier1_hardening"]["z"]
    return z < 0 and d.holm("h4_any_tier1_hardening"), f"z {z:.2f} holm {d.holm('h4_any_tier1_hardening')}"


def newer_not_safer(d):
    z = d.r["h4_trend"]["any_tier1_hardening"]["z"]
    by_line = d.n.get("protections_by_line_esp32")
    if not by_line:
        return None, "no protections per line in the report"
    lines = sorted(by_line, key=lambda x: tuple(int(p) for p in x.split(".")))
    ok = not (z > 0 and d.holm("h4_any_tier1_hardening")) and by_line[lines[0]] < by_line[lines[-1]]
    return ok, f"hardening z {z:.2f}, protections {lines[0]}: {by_line[lines[0]]}, {lines[-1]}: {by_line[lines[-1]]}"


def sticky(d):
    g = d.r["h3_default_changes"]["N8"]["generated_before_now_after"]
    return g["projects"] >= 10 and g["not_safe"] > g["projects"] / 2, f"{g['not_safe']} of {g['projects']}"


def foreign_mostly_linux_esp8266(d):
    total = linux_esp8266 = 0
    with open(os.path.join(d.adir, "esp_items.jsonl")) as f:
        for line in f:
            r = json.loads(line)
            if r.get("foreign"):
                total += 1
                linux_esp8266 += r.get("target") in ("linux", "esp8266") or r["foreign"] == "esp8266_symbol"
    return total > 0 and linux_esp8266 > total / 2, f"{linux_esp8266} of {total}"


def second_method(d):
    if d.second is None:
        return None, "second_method.json not written yet"
    if "projects_that_differ" not in d.second:
        return None, "second method output without the per project comparison"
    per = sum(d.second["projects_that_differ"].values())
    ok = d.second["differences"] == 0 and per == 0 and d.second["projects_read"] > 0
    return ok, f"{d.second['differences']} differences, {per} projects that differ, over {d.second['projects_read']} projects"


def coverage_outside(d):
    s = d.cov["queries"]["E1"].get("single_sizes_over_1000")
    if not s:
        return None, "no size breakdown"
    ok = s["file_coverage_outside"] >= 1.0 and s["file_coverage_inside"] < 1.0
    return ok, f"inside {s['file_coverage_inside']:.3f} outside {s['file_coverage_outside']:.3f}"


def sensitivity(d):
    bad = []
    main = d.r["items"]
    devs = {}
    for name, v in d.r["sensitivity"].items():
        for iid, e in v.items():
            if not e:
                continue
            devs.setdefault(iid, []).append(abs(e["share"] - main[iid]["safe"]["share"]))
            if iid in ("B1", "S1", "M1", "N4") and e["share"] >= SMALL:
                bad.append(f"{name}:{iid}")
            if iid == "B6" and e["share"] <= 1 - SMALL:
                bad.append(f"{name}:{iid}")
            if iid == "N2" and e["share"] >= 0.5:
                bad.append(f"{name}:{iid}")
    n2_largest = max(devs.get("N2", [0])) >= max(max(x) for i, x in devs.items() if i != "N2")
    return not bad and n2_largest, f"conclusions changed in {bad}, N2 has the largest change {n2_largest}"


def weakening_top_n1_n2(d):
    ranked = sorted(((v["departure_weakening"]["owners_with_event"], iid) for iid, v in d.r["items"].items()
                     if v["tier"] == 1 and v.get("departure_weakening")), reverse=True)
    top = [i for _, i in ranked[:2]]
    n1 = d.item("N1")["departure_weakening"]["owners_with_event"]
    n2 = d.item("N2")["departure_weakening"]["owners_with_event"]
    return top == ["N1", "N2"] and n2 >= 0.8 * n1, f"top {ranked[:3]}"


def s2_development(d):
    share = d.item("S2")["safe"]["share"]
    return share < 0.5, f"weighted share in release mode {share:.3f}, states {d.item('S2').get('states')}"


def commit_date_most(d):
    p = d.r["population"]
    other = p["by_stratum"].get("fragments", 0) + p["by_stratum"].get("none", 0)
    k = p["by_line_rule"].get("commit_date", 0)
    return other > 0 and k > other / 2, f"{k} of {other}"


def board_files(d):
    if d.board is None:
        return None, "explore_board_files.json not written yet"
    diffs = d.board["differences_by_item"]
    tot = {i: sum(v.values()) for i, v in diffs.items()}
    others = max((v for i, v in tot.items() if i not in ("N7b", "N8")), default=0)
    rel = d.board["release_of_board_file_where_N7b_or_N8_differs"].get("N8", {})
    ok = tot.get("N8", 0) > others and tot.get("N7b", 0) > others and rel.get("file_release_older", 0) > sum(rel.values()) / 2
    return ok, f"N8 {tot.get('N8')}, N7b {tot.get('N7b')}, largest other {others}, N8 older {rel}"


def zephyr_none_minority(d):
    s = d.n["zephyr"]["summary"]["no_rule_symbol_written_at_all"]["share"]
    return s < 0.5, f"share writing no symbol {s:.3f}"


def zephyr_logging(d):
    z = d.n["zephyr"]
    none = z["summary"]["no_rule_symbol_written_at_all"]["share"]
    log = max(z["rules"]["LOG"]["against"]["share"], z["rules"]["PRINTK"]["against"]["share"])
    return log > (1 - none) / 2, f"LOG or PRINTK at least {log:.3f}, writing anything {1 - none:.3f}"


def zephyr_trng(d):
    z = d.n["zephyr"]
    base = {s: v["against"]["share"] for s, v in z["rules"].items() if v["profile"] == "base" and v.get("against")}
    top = max(base, key=base.get)
    anyb = z["summary"]["any_base_rule_against"]["share"]
    return top == "TEST_RANDOM_GENERATOR" and base[top] > anyb / 2, f"top base rule {top} {base[top]:.3f}, any base against {anyb:.3f}"


def round_trip(d):
    rt = d.r["validation"]["round_trip"]
    if "items_defined_on_one_side_only" not in rt:
        return None, "round trip of the earlier stage 2 output"
    return rt["agreement"] >= 0.90 and not rt["fragments_reported_on_explicit_settings_only"], f"agreement {rt['agreement']:.4f}"


def flow_adds_up(d):
    """Table I as printed: projects found minus every printed exclusion row gives the analysed population."""
    s1 = d.n["flow"]
    rows = [s1["projects_esp_upstream_copy"], s1["projects_esp_duplicate"],
            s1.get("projects_esp_second_frame_only", 0) + s1.get("projects_esp_other_framework_queries_only", 0),
            s1.get("stage2_foreign_target_not_esp_idf", 0) + s1.get("stage2_foreign_esp8266_symbol", 0),
            s1.get("stage2_foreign_header_names_other_framework", 0) + s1.get("stage2_foreign_symbols_not_esp_idf", 0)
            + s1.get("stage2_resolver_errors", 0) + s1.get("stage2_foreign_no_line", 0)]
    analysed = d.r["population"]["projects"]
    ok = s1["projects_esp_found"] - sum(rows) == analysed
    return ok, f"found {s1['projects_esp_found']} minus {rows} gives {s1['projects_esp_found'] - sum(rows)}, analysed {analysed}"


def resolver_exact(d):
    return d.res["cases_with_difference"] == 0 and d.res["cases"] > 0, f"{d.res}"


def queries_six(d):
    q = d.cov["queries"]
    done = [k for k, v in q.items() if v.get("finished")]
    if len(q) < 6 or len(done) < 6:
        return None, f"queries finished {sorted(done)} of {sorted(q)}"
    # the second frame is a one in ten sample of size bins with the frozen seed (enumerate.SAMPLED, SAMPLE_SEED). The
    # state records the sample as a dictionary, which the first version of this test compared with the number 10.
    samples = {k: (q[k]["sample"] or {}) for k in ("E3", "Z3")}
    ok = (set(q) == {"E1", "E2", "Z1", "Z2", "E3", "Z3"}
          and all(s.get("rate") == 10 and s.get("seed") == "census-frame2-2026-11-29" for s in samples.values()))
    return ok, f"{sorted(q)}, samples {samples}"


def change_logs(d):
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "docs")
    with open(os.path.join(root, "method-collection.md")) as f:
        a = [x for x in re.findall(r"^- 1\.(\d+), ", f.read(), re.MULTILINE) if x != "0"]
    with open(os.path.join(root, "method-analysis.md")) as f:
        b = [x for x in re.findall(r"^- 1\.(\d+), ", f.read(), re.MULTILINE) if x != "0"]
    return len(a) == 4 and len(b) == 1, f"part A changes {a}, part B changes {b}"


def x(d):
    return d.r["exploratory"]


def h1_withconfig(d):
    e = x(d)["h1_by_stratum"]["with_configuration"]
    ok = e["median_share_at_default"] >= 0.95 and e["ci"][0] >= 0.90
    return ok, f"median {e['median_share_at_default']:.4f} interval {e['ci']}"


def departures_rare(d):
    h = d.r["h2_asymmetry"]
    ok = h["pooled_hardening_rate"] < 0.01 and h["pooled_weakening_rate"] < 0.01 and h["hardening_departures"] > 0 and h["weakening_departures"] > 0
    return ok, f"pooled hardening {h['pooled_hardening_rate']:.5f} weakening {h['pooled_weakening_rate']:.5f}"


def h2_preregistered_weakening_higher(d):
    h = d.r["h2_asymmetry"]
    ok = d.holm("h2") and h["owners_weakening_rate_higher"] > h["owners_hardening_rate_higher"]
    return ok, f"holm {d.holm('h2')}, owners {h['owners_weakening_rate_higher']} against {h['owners_hardening_rate_higher']}"


def h2_small(d):
    r = d.r["h2_asymmetry"]["rank_biserial"]
    return abs(r) < 0.2, f"rank biserial {r:.3f}"


def h2_without_residue_balanced(d):
    """Without the pairs of the two changed items in full files the pooled rates do not differ: the interval of their
    difference holds zero, the per owner test is not significant and the owner counts are close."""
    e = x(d)["h2_without_default_change_residue"]
    lo, hi = e["pooled_difference_ci"]
    w, h = e["owners_weakening_rate_higher"], e["owners_hardening_rate_higher"]
    ok = e["p"] > ALPHA and lo <= 0 <= hi and abs(w - h) <= 0.1 * max(w, h)
    return ok, f"p {e['p']:.3f}, difference interval [{lo:.5f}, {hi:.5f}], owners {w} against {h}"


def h2_pooled_no_difference(d):
    """The interval of the pooled weakening rate minus the pooled hardening rate holds zero (H2 as fixed in advance)."""
    lo, hi = d.r["h2_asymmetry"]["pooled_difference_ci"]
    return lo <= 0 <= hi, f"difference interval [{lo:.5f}, {hi:.5f}]"


def changed_items_account(d):
    """The test fixed in advance finds the small excess, and leaving out the pairs of the two changed items in full files
    removes it. This places the excess, it does not show where the values came from (review 2, N2)."""
    a, da = h2_preregistered_weakening_higher(d)
    b, db = h2_without_residue_balanced(d)
    c, dc = h2_small(d)
    return a and b and c, f"{da}. {db}. {dc}"


def stated_before_not_enough(d):
    """Leaving out only the pairs in files that state a first release before the change leaves a significant excess."""
    e = x(d)["h2_without_pairs_stated_before_change"]
    ok = e["p"] < ALPHA and e["owners_weakening_rate_higher"] > e["owners_hardening_rate_higher"]
    return ok, f"p {e['p']:.4f}, owners {e['owners_weakening_rate_higher']} against {e['owners_hardening_rate_higher']}"


def stated_after_rule(d):
    """The init version rule as read in the build file of 5.2.8 (paper/references.json, content check espidf), and a group
    of full files that state 6.0 or later as their first release to which it applies."""
    checks = load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "paper", "references.json"))["content_checks"]
    rule = any(c["key"] == "espidf" and "CONFIG_IDF_INIT_VERSION" in c["fact"] for c in checks)
    c = x(d)["h3_what_changes"]["N8"]["full_files_after_change_counts"]["stated_after_change"]
    return rule and c["projects"] > 0, f"rule recorded {rule}, {c['projects']} files state 6.0 or later"


def n8_rose(d):
    """The safe share of provisioning without security is higher on 6.0 than on 5.5, by the H3 test after Holm."""
    return flip(d, "N8", "5.5", "6.0")


def top_item(d, key):
    items = x(d)["departures_by_item_and_stratum"].get(key, {})
    total = sum(items.values())
    top = max(items, key=items.get) if items else None
    return top, (items[top] / total if total else 0.0)


def fragments_harden_more(d):
    e = x(d)["h2_by_stratum"]["fragments"]
    ok = e["owners_hardening_rate_higher"] > e["owners_weakening_rate_higher"] and e["pooled_hardening_rate"] > e["pooled_weakening_rate"]
    return ok, f"owners hardening higher {e['owners_hardening_rate_higher']}, weakening higher {e['owners_weakening_rate_higher']}"


def fragments_harden_more_m1(d):
    a, da = fragments_harden_more(d)
    top, share = top_item(d, "hardening_fragments")
    return a and top == "M1" and share > 0.5, f"{da}, top hardening item {top} with {share:.2f}"


def full_weaken_more_n1(d):
    """In full files: weakening more common, the two changed items together the largest part, then the insecure TLS unlock."""
    e = x(d)["h2_by_stratum"]["full"]
    items = x(d)["departures_by_item_and_stratum"].get("weakening_full", {})
    changed = items.get("N8", 0) + items.get("N7b", 0)
    others = {i: c for i, c in items.items() if i not in ("N8", "N7b")}
    top_other = max(others, key=others.get) if others else None
    ok = (e["owners_weakening_rate_higher"] > e["owners_hardening_rate_higher"] and e["pooled_weakening_rate"] > e["pooled_hardening_rate"]
          and changed > max(others.values(), default=0) and top_other == "N1")
    return ok, f"owners {e['owners_weakening_rate_higher']} against {e['owners_hardening_rate_higher']}, changed items {changed}, next {top_other}"


def both_flips(d):
    a, da = flip(d, "N8", "5.5", "6.0")
    b, db = flip(d, "N7b", "4.4", "5.0")
    return a and b, f"{da}. {db}"


def few_set_it(d):
    f = x(d)["h3_what_changes"]["N8"]["fragments_after"]
    ok = f["projects"] >= 100 and f["writing_the_item"] / f["projects"] < 0.05 and f["writing_it_unsafe"] / f["projects"] < 0.01
    return ok, f"{f['writing_the_item']} of {f['projects']} write it, {f['writing_it_unsafe']} unsafe"


def full_files_keep_old(d):
    c = x(d)["h3_what_changes"]["N8"]["full_files_after_change_counts"]
    b, a = c["stated_before_change"], c["stated_after_change"]
    ok = b["projects"] >= 10 and b["not_safe"] > b["projects"] / 2 and a["projects"] >= 10 and a["not_safe"] < a["projects"] / 2
    return ok, f"before {b['not_safe']} of {b['projects']}, after {a['not_safe']} of {a['projects']}"


def default_reaches_some(d):
    other = d.r["h3_default_changes"]["N8"]["other_strata"]["after"]["share"]
    a, da = full_files_keep_old(d)
    b, db = few_set_it(d)
    return a and b and other >= 0.95, f"other strata after {other:.3f}. {da}. {db}"


def n7b_no_old_full(d):
    c = x(d)["h3_what_changes"]["N7b"]["full_files_after_change_counts"]["stated_before_change"]
    return c["projects"] == 0, f"{c['projects']} files"


def h4_subsets_disagree(d):
    zs = [v["any_tier1_hardening"]["z"] for v in x(d)["h4_by_subset"].values() if "z" in v.get("any_tier1_hardening", {})]
    ok = any(z < -1.96 for z in zs) and any(z > 1.96 for z in zs)
    return ok, f"z of any hardening by subset {[round(z, 2) for z in zs]}"


def offer_grows(d):
    by_line = d.n.get("protections_by_line_esp32")
    if not by_line:
        return None, "no protections per line in the report"
    lines = sorted(by_line, key=lambda t: tuple(int(p) for p in t.split(".")))
    return by_line[lines[0]] < by_line[lines[-1]], f"{lines[0]}: {by_line[lines[0]]}, {lines[-1]}: {by_line[lines[-1]]}"


def holm(pvals):
    """Holm adjusted p values by hand (the step down rule)."""
    order = sorted(range(len(pvals)), key=lambda i: pvals[i])
    adj, running = [0.0] * len(pvals), 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (len(pvals) - rank) * pvals[i]))
        adj[i] = running
    return adj


def h5_versions_agree_holm(d):
    """The H5 models as frozen in 1.0 lead to the same Holm conclusions: their six p values replace those of the
    amended models in the family of eleven tests."""
    h5 = d.r["h5_correlates"]
    if "preregistered" not in h5:
        return None, "no preregistered version in the results"
    fam = {k: v["p"] for k, v in d.r["holm"].items()}
    for out in ("hardening", "weakening"):
        for term in ("organisation", "workflow", "application"):
            fam[f"h5_{out}_{term}"] = h5["preregistered"][out]["terms"][term]["p"]
    names = list(fam)
    adj = dict(zip(names, holm([fam[k] for k in names]), strict=True))
    diffs = [k for k in names if k.startswith("h5_") and (adj[k] < ALPHA) != d.holm(k)]
    return not diffs, f"terms whose Holm conclusion differs {diffs}"


def h5_without_residue_none(d):
    w = x(d)["h5_weakening_without_residue"].get("holm_over_the_three_tested_terms") or {}
    rej = [t for t, v in w.items() if v["reject_at_0.05"]]
    return bool(w) and not rej, f"rejected {rej}"


def holm_family_eleven(d):
    return d.r.get("holm_family_size") == 11 and len(d.r["holm"]) == 11, f"family {d.r.get('holm_family_size')}"


def oldtools_same(d):
    o = load(os.path.join(d.adir, "old_tools.json"))
    if o is None:
        return None, "old_tools.json not written yet"
    return o["cases"] > 0 and o["cases_with_difference"] == 0, f"{o['cases']} cases, {o['cases_with_difference']} with a difference"


def sens_h1_all(d):
    sh = {k: v for k, v in d.r["sensitivity_hypotheses"].items() if isinstance(v, dict)}
    bad = [k for k, v in sh.items() if not v["h1"].get("supported")]
    return bool(sh) and not bad, f"not supported in {bad}"


def sens_h2_one_per_owner(d):
    p = d.r["sensitivity_hypotheses"]["one_project_per_owner"]["h2"]["p"]
    return p > ALPHA, f"p {p:.3f}"


def sensitivity_n2(d):
    main = d.r["items"]
    devs = {}
    for _name, v in d.r["sensitivity"].items():
        for iid, e in v.items():
            if e:
                devs.setdefault(iid, []).append(abs(e["share"] - main[iid]["safe"]["share"]))
    n2_largest = max(devs.get("N2", [0])) >= max(max(v) for i, v in devs.items() if i != "N2")
    return n2_largest, f"N2 has the largest change {n2_largest}"


# (file, anchor, test). The anchor is plain text of the .tex file.
CLAIMS = [
    ("abstract", "Projects keep the framework default for almost every option", h1_supported),
    ("abstract", "Protections that are off in the default configuration are rarely switched on.", protections_stay_off),
    ("abstract", "Departures from defaults are rare in both directions.", departures_rare),
    ("abstract", "the safe share went from", n8_rose),
    ("abstract", "committed full configuration files written before the change still allowed it", full_files_keep_old),
    ("abstract", "Framework defaults are therefore, in effect, the security configuration of this firmware.", h1_supported),
    ("introduction", "First, projects keep the framework default for almost every option.", h1_supported),
    ("introduction", "In an exploratory analysis of the projects that commit their own configuration it is", h1_withconfig),
    ("introduction", "Second, protections that are off in the default configuration stay off almost everywhere.", protections_stay_off),
    ("introduction", "Third, a safer default reaches some projects and not others.", default_reaches_some),
    ("introduction", "and the safe share was", n8_rose),
    ("introduction", "takes the new default in a fresh build unless it sets the option itself, and few do.", few_set_it),
    ("introduction", "still allow provisioning without security. Fourth", full_files_keep_old),
    ("introduction", "Fourth, departures from defaults are rare and go both ways.", departures_rare),
    ("introduction", "Our test finds a small excess of weakening over hardening.", h2_preregistered_weakening_higher),
    ("introduction", "the excess lies in the values of the two items whose default changed in full files", changed_items_account),
    ("introduction", "where every departure is a setting the project wrote, hardening is more common than weakening", fragments_harden_more),
    ("method", "Part A changed four times", change_logs),
    ("method", "Code search (6 queries, size slicing)", queries_six),
    ("method", "differences. Both sides take the list of component files from our resolver", resolver_exact),
    ("method", "they gave the same values as our resolver in every case", oldtools_same),
    ("method", "the two methods must agree on every project", second_method),
    ("method", "corrects the family of", holm_family_eleven),
    ("results", "tier 1 protections are off by default on the ESP32: hardware secure boot", defaults_esp32),
    ("results", "The two that are on in addition to those of the ESP32 are memory protection", defaults_esp32c6),
    ("results", "only two items changed between a safe and an unsafe default on the ESP32", default_changes),
    ("results", "and the same two, and no other, changed on every other chip that both lines support", default_changes_all_chips),
    ("results", "Table~\\ref{tab:flow} shows how the population was formed.", flow_adds_up),
    ("results", "mostly host builds for Linux and projects of the older ESP8266 kit", foreign_mostly_linux_esp8266),
    ("results", "Protections that are off in the default configuration are almost never enabled.", protections_stay_off),
    ("results", "Weakening options that are off in the default configuration stay off almost everywhere.", weakenings_stay_off),
    ("results", "only \\pct{N2.safe} keep verification", n2_conditional),
    ("results", "Provisioning without security mixes two release groups with opposite defaults", n8_mixed),
    ("results", "is met. The lowest share belongs to skipping server certificate verification",
     lambda d: (h1_supported(d)[0] and h1_lowest_is_n2(d)[0], h1_lowest_is_n2(d)[1])),
    ("results", "Among the projects that commit a configuration file the median is", h1_withconfig),
    ("results", "\\emph{H2.} Departures are rare in both directions.", departures_rare),
    ("results", "The test fixed in advance finds this difference", h2_preregistered_weakening_higher),
    ("results", "but the effect is small (rank biserial correlation", h2_small),
    ("results", "and the two pooled rates do not differ (95\\% interval of the weakening rate minus the hardening rate", h2_pooled_no_difference),
    ("results", "Without the pairs of these two items in full files, the per owner comparison is balanced", h2_without_residue_balanced),
    ("results", "Leaving out only the first group does not remove the per owner difference", stated_before_not_enough),
    ("results", "so the data place the excess in the values of the two changed items in full files", changed_items_account),
    ("results", "so it can also hold values carried over from an older release", stated_after_rule),
    ("results", "hardening is more common than weakening, and most hardening departures there switch on the compiler stack protector",
     fragments_harden_more_m1),
    ("results", "In full files weakening is more common. The two items whose default changed account for the largest part of it",
     full_weaken_more_n1),
    ("results", "At both default changes, the safe share differs sharply", both_flips),
    ("results", "and few do. Of the", few_set_it),
    ("results", "full files that state a first release before 6.0 still allow provisioning without security, against", full_files_keep_old),
    ("results", "because no full file states a first release before 5.2, which is after that change", n7b_no_old_full),
    ("results", "shows an association with hardening or with weakening that survives the Holm correction", h5_none),
    ("results", "The smallest adjusted $p$ value belongs to the class term in the hardening model", h5_smallest_is_class_hardening),
    ("results", "Their tested terms lead to the same conclusions after Holm correction", h5_versions_agree_holm),
    ("results", "the weakening model has no tested term that passes a Holm correction either", h5_without_residue_none),
    ("results", "decreases from older to newer release cohorts", h4_stack_down),
    ("results", "while the share of projects with any tier 1 hardening shows no significant trend", h4_hardening_flat),
    ("results", "the trend of any tier 1 hardening goes down in one subset and up in another", h4_subsets_disagree),
    ("results", "What did change is the offer of the framework", offer_grows),
    ("results", "The line matching counts of the full stratum agreed with the pipeline on every project", second_method),
    ("results", "and over all other sizes together at least as many files as the search reported", coverage_outside),
    ("results", "repositories that the first frame missed hold full configuration files more often than the", gap_composition),
    ("results", "and more often applications", gap_composition),
    ("results", "The share of projects without any tier 1 departure from a default does not differ between the groups", gap_same_departures),
    ("results", "and neither do the shares of projects with any hardening or any weakening", gap_same_departures),
    ("threats", "the repositories that the first frame missed differ in their mix of configuration files and project classes", gap_composition),
    ("threats", "but not in how often their projects depart from defaults", gap_same_departures),
    ("results", "the missed projects keep provisioning without security (N8) more often", gap_n8),
    ("results", "These are the estimates fixed in advance. They overstate coverage", coverage_overstated),
    ("results", "and the first frame finds them more often as well", coverage_more_bins),
    ("results", "The design weighted coverage is", coverage_intervals),
    ("results", "Both intervals hold the listed number, while the plain sample would imply", coverage_calibration),
    ("results", "The search does not return every copy of a file that several repositories hold", coverage_copies_returned_less),
    ("results", "The missed repositories more often hold only project build files whose content ten or more collected repositories share", gap_copied),
    ("threats", "The estimate fixed in advance overstates coverage because the sample favours repositories with many configuration files", coverage_overstated),
    ("threats", "so about one in five indexed repositories with a Zephyr application is not in the population", coverage_zephyr_one_in_five),
    ("results", "disagreements on the unit the pipeline counted a directory that the reader did not", hand_unit_direction),
    ("results", "but for only", hand_target_inferred_low),
    ("results", "No catalogue item has a default that is safe on one chip and unsafe on another in the same release line", chip_defaults_agree),
    ("results", "disagreements of the inferred lines the pipeline's line was the newer one", hand_line_newer),
    ("threats", "disagreements follow from that", rater_adjudicated),
    ("threats", "so leaving them out does not change the results", rater_items_negligible),
    ("results", "The other six items differ by less than two points", gap_other_items),
    ("threats", "they keep provisioning without security more often", gap_n8),
    ("results", "would have reported the fragments stratum on explicit settings only if this agreement had been below", round_trip),
    ("results", "The exception is the conditional share for skipping server certificate verification", sensitivity_n2),
    ("results", "H1 holds in every subset", sens_h1_all),
    ("results", "The small difference of H2 is not significant when one project is drawn per owner", sens_h2_one_per_owner),
    ("discussion", "This holds for protections that are off in the default configuration, which projects rarely switch on", protections_stay_off),
    ("discussion", "and for weakening options that are off in the default configuration, which also stay off", weakenings_stay_off),
    ("discussion", "In an exploratory analysis it holds for the projects that commit their own configuration as much as", h1_withconfig),
    ("discussion", "and almost none of them set the option against it", few_set_it),
    ("discussion", "It does not reach most projects whose committed full configuration file predates the change.", full_files_keep_old),
    ("discussion", "Values of the two changed items in full files also account for the small excess of weakening over hardening in H2", changed_items_account),
    ("discussion", "still allow provisioning without security. A local full file", full_files_keep_old),
    ("discussion", "most of these hardening departures switch on the compiler stack protector", fragments_harden_more_m1),
    ("discussion", "keep the development mode, which is the default of that choice", s2_development),
    ("discussion", "The tier 1 weakening that the most owners make is to unlock the insecure TLS options, and nearly as many", weakening_top_n1_n2),
    ("discussion", "of Zephyr applications write no symbol of the hardening database", zephyr_none_minority),
    ("discussion", "Most of the others enable logging or console output", zephyr_logging),
    ("discussion", "The base profile is contradicted mainly by the test random number generator", zephyr_trng),
    ("threats", "for most of them the inference falls back to the newest line published before the last commit", commit_date_most),
    ("threats", "except for provisioning without security and HTTP digest authentication", board_files),
    ("conclusion", "Projects keep the framework default for almost every security option.", h1_supported),
    ("conclusion", "Protections that are off in the default configuration stay off in nearly all projects", protections_stay_off),
    ("conclusion", "departures from defaults are rare in both directions", departures_rare),
    ("conclusion", "the safe share was much higher on the new release line", n8_rose),
    ("conclusion", "the change reached the projects that build from defaults files in a fresh build but not most projects whose committed full",
     default_reaches_some),
]


def main():
    paper, report_dir, adir, results_name = sys.argv[1:5]
    partial = "--partial" in sys.argv[5:]
    d = Data(report_dir, adir, results_name)
    texts = {}
    for name in {c[0] for c in CLAIMS}:
        with open(os.path.join(paper, "sections", name + ".tex"), encoding="utf-8") as f:
            texts[name] = " ".join(f.read().split())
    fails = skips = 0
    for name, anchor, test in CLAIMS:
        if " ".join(anchor.split()) not in texts[name]:
            print(f"FAIL {name}: anchor not found, update the claim list: {anchor[:70]}")
            fails += 1
            continue
        try:
            ok, detail = test(d)
        except (KeyError, TypeError, AttributeError, ValueError, ZeroDivisionError) as e:
            ok, detail = None, f"data missing: {e!r}"
        if ok is None:
            if partial:
                print(f"SKIP {name}: {anchor[:60]} ({detail})")
                skips += 1
                continue
            ok = False
        print(f"{'PASS' if ok else 'FAIL'} {name}: {anchor[:60]} ({detail})")
        fails += not ok
    print(f"{'FAIL' if fails else 'PASS'} claims: {len(CLAIMS) - fails - skips} hold, {fails} fail, {skips} skipped")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
