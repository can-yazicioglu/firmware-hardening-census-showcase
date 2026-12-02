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
import math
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
        self.xval = load(os.path.join(adir, "explore_validation.json"))
        self.xsel = load(os.path.join(adir, "explore_selection.json"))
        self.adir = adir
        self.strata = None   # the counts of strata_counts, filled on first use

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
    n2_largest = max(devs.get("N2", [0])) >= max(max(v) for i, v in devs.items() if i not in ("N2", "N8", "N7b"))
    return n2_largest, f"N2 has the largest change of the items whose default does not depend on the release line {n2_largest}"


def clone_all(d):
    """Every collected repository could be cloned ("we were able to clone all of them")."""
    f = d.n["flow"]
    return f["repositories_failed"] == 0 and f["repositories_recorded"] > 0, f"{f['repositories_failed']} of {f['repositories_recorded']} failed"


def hand_spot_all(d):
    """The author confirmed every answer of the rows he checked ("found all ... answers to be correct")."""
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
    s = load(os.path.join(root, "out", "hand_check", "spot.json"))
    if s is None:
        return None, "spot.json not written yet"
    return s["answers_checked"] > 0 and s["answers_confirmed"] == s["answers_checked"], f"{s}"


def fp_within_one_all(d):
    """The fingerprint is off by at most one release line on every full file that states its line ("in all full files")."""
    fp = d.n["validation"]["fingerprint"]
    return fp["files_with_stated_version"] > 0 and fp["within_one_line"] == fp["files_with_stated_version"], f"{fp}"


def applications_most(d):
    """Most projects are of class application (more than half)."""
    c = d.r["population"]["by_class"]
    return c["application"] > d.r["population"]["projects"] / 2, f"{c}"


def platform_none_almost_all(d):
    """Almost all projects (at least 95 percent) enable none of the five platform protections."""
    co = d.n["co_occurrence"]
    total = sum(co.values())
    return total > 0 and co.get("none of them", 0) / total >= 1 - SMALL, f"{co.get('none of them', 0)} of {total}"


def h1_withconfig_same(d):
    """The median of the projects that commit a configuration file prints the same as the median of all projects ("also")."""
    a = d.r["h1_default_following"]["median_share_at_default"]
    b = x(d)["h1_by_stratum"]["with_configuration"]["median_share_at_default"]
    ok = f"{100 * a:.1f}" == f"{100 * b:.1f}" and h1_withconfig(d)[0]
    return ok, f"all {100 * a:.1f}, with a configuration file {100 * b:.1f}"


def catalogue_items():
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
    with open(os.path.join(root, "catalogue", "esp-idf.json")) as f:
        return {it["id"]: it for it in json.load(f)["items"]}


def sensitivity_changes(d):
    main = d.r["items"]
    devs = {}
    for _name, v in d.r["sensitivity"].items():
        for iid, e in v.items():
            if e:
                devs.setdefault(iid, []).append(abs(e["share"] - main[iid]["safe"]["share"]))
    return devs


def sens_others_small(d):
    """The headline items whose default does not depend on the release line move by at most one percentage point."""
    devs = sensitivity_changes(d)
    worst = max(max(devs[i]) for i in ("B1", "S1", "M1", "B6", "N4"))
    return worst <= 0.01, f"largest change {100 * worst:.2f} points"


def sens_flips_depend(d):
    """N8, whose default depends on the release line, moves by at least five percentage points in some subset."""
    devs = sensitivity_changes(d)
    return max(devs["N8"]) >= 0.05 and "N7b" in devs, f"largest change of N8 {100 * max(devs['N8']):.1f} points"


def h1_value_is_state(d):
    """No H1 item shows two observed values of the same safety where its default can have that safety, so keeping
    the default state is keeping the default value. The stack protector has three safe levels, but its default is
    unsafe for every project."""
    cat = catalogue_items()
    bad = []
    for iid in d.r["h1_default_following"]["item_ids"]:
        it = cat[iid]
        if it["kind"] != "choice":
            continue
        states = d.item(iid).get("states") or {}
        secure = set(it.get("secure_levels", []))
        dsafe = d.item(iid)["default_safe"]["share"]
        if (len([s for s in states if s in secure]) > 1 and dsafe > 0) or (len([s for s in states if s not in secure]) > 1 and dsafe < 1):
            bad.append(iid)
    return not bad, f"items where a value change could keep the state: {bad}"


def h3_p_at_floor(d):
    h3 = d.r["h3_default_changes"]
    ok = all(h3[i]["all_strata"]["p"] == h3[i]["all_strata"]["p_floor"] for i in ("N8", "N7b"))
    return ok, f"raw p {[h3[i]['all_strata']['p'] for i in ('N8', 'N7b')]}"


def h3_cohort_sizes(d):
    h3 = d.r["h3_default_changes"]
    n8 = min(h3["N8"]["all_strata"][k]["projects"] for k in ("before", "after"))
    n7 = max(h3["N7b"]["all_strata"][k]["projects"] for k in ("before", "after"))
    return n8 >= 1000 and n7 < 300, f"smallest N8 cohort {n8}, largest N7b cohort {n7}"


def bootstrap_floor(d):
    floor = d.r["h3_default_changes"]["N8"]["all_strata"]["p_floor"]
    return d.r["bootstrap_resamples"] == 2000 and floor == 1 / 2000, f"resamples {d.r['bootstrap_resamples']}, floor {floor}"


def rt_rare_lower(d):
    """Fragments miss positive full files of rare protections far more often than they disagree overall."""
    x = d.xval["round_trip_by_item"]
    overall = 1 - d.r["validation"]["round_trip"]["agreement"]
    rates = {i: x[i]["full_safe_fragments_unsafe"] / x[i]["full_file_safe"] for i in ("B1", "M1")}
    return all(r > 10 * overall for r in rates.values()), f"missed shares {rates}, overall disagreement {overall:.4f}"


def rt_missed_means_unsafe(d):
    """Fourth revision round (2026-12-02): a full file that is safe while its fragments hold another safe level of the
    same choice is not a missed protection. No tier 1 item has such a pair, so the counts of full files whose fragments
    do not enable a protection are counts of fragments in the unsafe state. Read again from the items of stage 2 for
    the stack protector: every counted pair has the fragments at the level none."""
    directions = d.xval["round_trip_directions"]
    missed = levels = 0
    with open(os.path.join(d.adir, "esp_items.jsonl")) as f:
        for line in f:
            if '"round_trip_differ"' not in line:
                continue
            r = json.loads(line)
            pair = (r.get("round_trip_differ") or {}).get("M1")
            if pair and r["items"]["M1"][1]:
                missed += pair[0] == "none"
                levels += pair[0] != "none"
    x = d.xval["round_trip_by_item"]["M1"]
    ok = directions["tier1"]["same_safe_state_levels_differ"] == 0 and levels == 0 and missed == x["full_safe_fragments_unsafe"]
    return ok, f"stack protector: fragments at none in {missed} of {x['full_file_safe']} safe full files, another safe level in {levels}"


def h3_fragments_stated_evidence(d):
    """Fourth revision round: the count of projects with a defaults file on release line 6.0 or later holds only projects
    with stated release evidence. Counted again from the items of stage 2."""
    n = wrote = 0
    with open(os.path.join(d.adir, "esp_items.jsonl")) as f:
        for line in f:
            if '"stratum": "fragments"' not in line:
                continue
            r = json.loads(line)
            if (r.get("foreign") or r.get("error") or "items" not in r or r["line_rule"] not in ("lock_file", "workflow_file")
                    or tuple(int(x) for x in r["line"].split(".")) < (6, 0) or r["items"]["N8"][1] is None):
                continue
            n += 1
            wrote += "N8" in (r.get("explicit") or [])
    e = d.r["exploratory"]["h3_what_changes"]["N8"]["fragments_after"]
    return (n, wrote) == (e["projects"], e["writing_the_item"]), f"counted again: {wrote} of {n} projects, results {e['writing_the_item']} of {e['projects']}"


def table_items_denominators(d):
    """Fourth revision round: in the table of selected items the default safe share and the departures have denominators
    of their own. At least one row differs from the projects column, and no departure has more projects than the state."""
    rows = ("B1", "B2", "B4", "B6", "S1", "S4", "M1", "M2", "N1", "N4", "N5c", "N8", "N9")
    differ = [i for i in rows if d.item(i)["default_safe"]["projects"] != d.item(i)["safe"]["projects"]]
    fewer = all(d.item(i)["departure_hardening"]["projects"] <= d.item(i)["safe"]["projects"] for i in rows)
    return bool(differ) and fewer, f"default safe has another denominator in {len(differ)} of {len(rows)} rows"


def target_file_rule_corrected(d):
    """Fourth revision round: the corrected rule for the defaults file of a chip target against the frozen rule
    (tools/explore_selection.py). The projects that move are those between the strata of the two rules, the strata of
    the corrected rule are those of the results, the largest change of a safe share is below the stated limit, H1 is
    the same, and no project is exposed to the other order of target files in the releases 4.1 to 4.4."""
    tf = d.xsel["target_files_without_base"]
    frozen, corrected = tf["strata_frozen_rule"], tf["strata_corrected_rule"]
    moved = tf["projects_moved_from_fragments_to_none"]
    limit = math.ceil(100 * tf["largest_safe_share_change_points"]) / 100
    ok = (moved == corrected["none"] - frozen["none"] == frozen["fragments"] - corrected["fragments"] and frozen["full"] == corrected["full"]
          and corrected == d.r["population"]["by_stratum"] and list(tf["projects_moved_between_strata"]) == ["fragments_to_none"]
          and tf["largest_safe_share_change_points"] <= limit <= 0.01
          and abs(tf["h1_median_frozen_rule"] - tf["h1_median_corrected_rule"]) < 5e-5
          and tf["projects_on_lines_4_1_to_4_4_where_the_order_of_target_files_differs"] == 0
          and moved + tf["projects_with_a_full_file"] == tf["projects_holding_a_target_file_without_its_base_file"])
    return ok, (f"{moved} projects moved, largest change {tf['largest_safe_share_change_points']:.4f} points "
                f"({tf['largest_safe_share_change_item']}), H1 {tf['h1_median_frozen_rule']:.5f} and {tf['h1_median_corrected_rule']:.5f}")


def rt_own_kconfig_same(d):
    a = d.xval["round_trip_by_own_kconfig"]
    diff = abs(a["with_own_kconfig"]["agreement"] - a["without_own_kconfig"]["agreement"])
    return diff < 0.005, f"difference {100 * diff:.2f} points"


def file_tree_mostly_omitted(d):
    ft = d.xval["file_and_tree"]
    kinds = ("file_omits_item_tree_applies", "file_value_tree_does_not_apply", "both_apply_values_differ")
    share = ft["file_omits_item_tree_applies"]["pairs"] / sum(ft[k]["pairs"] for k in kinds)
    return share >= 0.95, f"share of omitted items {share:.3f}"


def file_tree_no_tier1_value_difference(d):
    return d.xval["file_and_tree"]["both_apply_values_differ"]["tier1_pairs"] == 0, "no tier 1 pair with two applicable values"


def file_tree_concentrated(d):
    """Third revision round (2026-12-01): most pairs whose item the release does not apply belong to one catalogue item,
    which the text names as H3a with the counts of explore_validation.json. Its pairs of the file and tree diagnostic are
    exactly the pairs that its departures leave out, so its prevalence count minus them is its departure count."""
    tna = d.xval["file_and_tree"]["file_value_tree_does_not_apply"]
    top = tna["top_item"]
    by_item = d.xval["departure_exclusions_by_item"].get(top, {})
    ok = (top == "H3a" and tna["top_item_pairs"] > tna["pairs"] / 2 and by_item.get("excluded_pairs") == tna["top_item_pairs"]
          and by_item.get("prevalence_projects", 0) - by_item.get("excluded_pairs", 0) == by_item.get("departure_projects"))
    return ok, f"{top}: {tna['top_item_pairs']} of {tna['pairs']} pairs, {by_item}"


def file_tree_tier1_subset(d):
    """Third revision round (2026-12-01): the tier 1 pairs that the departures leave out are all among the pairs whose
    full file holds a value for an item that the release does not apply, so the text can give them as "of them tier 1".
    Read again from the items of stage 2, with the tiers of the catalogue."""
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "catalogue", "esp-idf.json")) as f:
        tier = {it["id"]: it["tier"] for it in json.load(f)["items"]}
    tna_tier1 = excluded = excluded_outside = 0
    with open(os.path.join(d.adir, "esp_items.jsonl")) as f:
        for line in f:
            r = json.loads(line)
            if r.get("foreign") or r.get("error") or "items" not in r:
                continue
            ftd = r.get("file_and_tree_differ") or {}
            for i, (_st, safe, _dst, _dsafe, dep) in r["items"].items():
                tna = ftd.get(i) in ("not_applicable", "absent") and safe is not None
                tna_tier1 += tna and tier.get(i) == 1
                if safe is not None and dep is None and tier.get(i) == 1:
                    excluded += 1
                    excluded_outside += not tna
    ex = d.xval["departure_exclusions"]["tier1_pairs_with_state_without_departure"]
    tna_all = d.xval["file_and_tree"]["file_value_tree_does_not_apply"]["pairs"]
    ok = excluded_outside == 0 and excluded == tna_tier1 == ex <= tna_all
    return ok, f"left out {excluded} (outside the diagnostic {excluded_outside}), tier 1 of the diagnostic {tna_tier1}, of {tna_all}"


def catalogue_bound(d):
    """Two more items move a median of item shares by at most one rank, and only one repository departs."""
    b = d.xval["catalogue_bound"]
    med = d.r["h1_default_following"]["median_share_at_default"]
    ok = (b["repositories_departing"] <= 1 and b["h1_median_one_rank_down"] <= med <= b["h1_median_one_rank_up"]
          and abs(b["h1_median_recomputed"] - med) < 1e-12 and b["h1_items"] == d.r["h1_default_following"]["items"])
    return ok, f"median {med:.5f} within [{b['h1_median_one_rank_down']:.5f}, {b['h1_median_one_rank_up']:.5f}]"


# Tests added in the second revision round of 2026-12-01.
def h1_most_items_near_default(d):
    """'For most options, almost every project keeps the default': at least two thirds of the H1 items have at least
    98 percent of projects at the default state, and H1 holds."""
    sp = d.xval["h1_item_spread"]
    ok = h1_supported(d)[0] and sp["at_least"]["0.98"] >= 2 * sp["items"] / 3 and sp["items"] == d.r["h1_default_following"]["items"]
    return ok, f"{sp['at_least']['0.98']} of {sp['items']} items at 98 percent or more"


def h1_exceptions_conditional(d):
    """The items under 98 percent are exactly N2, S2 and B3a, each applies only after another option is switched on (it
    does not apply under the framework defaults), and N2 is the lowest."""
    below = d.xval["h1_item_spread"]["below_0.98"]
    default_items = applies_by_default(d)
    ok = set(below) == {"N2", "S2", "B3a"} and not (set(below) & default_items) and min(below, key=below.get) == "N2" and h1_lowest_is_n2(d)[0]
    return ok, f"below 98 percent: {below}"


def zephyr_broad_consistent(d):
    """The broader Zephyr check marks every application that the CONF_FILE flag marks, and the counts add up."""
    z = d.n["zephyr"]
    sel, marked = z["selection"], z["selection"]["applications_selection_unresolved"]
    ok = (marked == sel["applications_conf_file_unresolved"] + sel["applications_selection_unresolved_beyond_conf_file"]
          and marked >= max(sel["applications_supplemental_unresolved"], sel["applications_repeated_assignment"])
          and z["without_any_unresolved_selection"]["applications"] == z["population"]["applications"] - marked)
    return ok, f"{sel['applications_selection_unresolved']} marked, {sel['applications_selection_unresolved_beyond_conf_file']} beyond CONF_FILE"


def catalogue_bound_upper(d):
    """'less than 0.004 percentage points': the rounded up bound is above the exact one, for the whole population."""
    b = d.xval["catalogue_bound"]
    exact = 100 * b["weighted_share_max_change"]
    ok = exact < b["weighted_share_max_change_points_rounded_up"] and b["population_repositories"] == d.r["population"]["repositories"]
    return ok and catalogue_bound(d)[0], f"exact {exact:.5f} below {b['weighted_share_max_change_points_rounded_up']}"


def selection_esp_small(d):
    """Excluding the ESP-IDF projects without a full file whose defaults files cannot be resolved moves the headline
    items B1, S1, M1, B6 and N4 by at most the sensitivity statement's limit, and H1 still holds (exploratory)."""
    x = d.xsel
    worst = max(abs(x["headline_shares"][i]["all"] - x["headline_shares"][i]["without_marked"]) for i in ("B1", "S1", "M1", "B6", "N4"))
    ok = worst <= 0.01 and x["h1_supported_without_marked"] and x["h1_items_without_marked"] == d.r["h1_default_following"]["items"]
    return ok, f"largest change {100 * worst:.2f} points, H1 median {x['h1_median_without_marked']:.5f}"



def zephyr_figure_top14(d):
    """Fig. 6 draws the 14 base profile items that the most applications set (src/report.py), which needs at least 14
    items with a nonzero share, and its shares are of all analysed applications."""
    rules = d.n["zephyr"]["rules"]
    set_items = [s for s, v in rules.items()
                 if v["profile"] == "base" and ((v["in_line"] or {}).get("share", 0) > 0 or (v["against"] or {}).get("share", 0) > 0)]
    any_rule = next(iter(rules.values()))["in_line"]
    ok = len(set_items) >= 14 and any_rule["projects"] == d.n["zephyr"]["population"]["applications"]
    return ok, f"{len(set_items)} base items set, denominator {any_rule['projects']}"


def strata_counts(d):
    """Fifth revision round (2026-12-02): the paper describes the three strata by the files that stage 2 reads, not by
    whether a project holds any configuration file. One pass over the items of stage 2 counts what the claims below
    need, and the counts are kept on the data object so that the file is read once."""
    if getattr(d, "strata", None) is None:
        s = {"full": 0, "fragments": 0, "none": 0, "fragments_without_a_read_fragment": 0, "none_with_a_read_fragment": 0,
             "none_away_from_a_default": 0, "none_with_unused_files": 0}
        with open(os.path.join(d.adir, "esp_items.jsonl")) as f:
            for line in f:
                r = json.loads(line)
                if r.get("foreign") or r.get("error") or "items" not in r:
                    continue
                s[r["stratum"]] += 1
                if r["stratum"] == "fragments":
                    s["fragments_without_a_read_fragment"] += r["n_fragments"] == 0
                elif r["stratum"] == "none":
                    s["none_with_a_read_fragment"] += r["n_fragments"] > 0
                    s["none_with_unused_files"] += r["n_sdkconfig_files_not_used"] > 0
                    # an item is away from its default when it has a departure, or when state and default state differ
                    s["none_away_from_a_default"] += any(dep in ("hardening", "weakening") or (safe is not None and dsafe is not None and safe != dsafe)
                                                         for _st, safe, _dst, dsafe, dep in r["items"].values())
        d.strata = s
    return d.strata


def strata_follow_read_files(d):
    """A project of the fragments stratum has at least one defaults file that stage 2 read (a selected file with a
    configuration line), a project of the none stratum has none, and the three strata are the whole population."""
    s, by = strata_counts(d), d.r["population"]["by_stratum"]
    ok = (s["fragments_without_a_read_fragment"] == 0 and s["none_with_a_read_fragment"] == 0
          and all(s[k] == by[k] for k in ("full", "fragments", "none")) and sum(by.values()) == d.r["population"]["projects"])
    return ok, (f"full {s['full']}, fragments {s['fragments']} ({s['fragments_without_a_read_fragment']} without a read fragment), "
                f"none {s['none']} ({s['none_with_a_read_fragment']} with one)")


def full_file_rule(d):
    """The rule for a full file that the definition states is the one of stage 2: the header that the framework writes,
    or at least 400 configuration lines. Read from the source of src/effective.py."""
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "effective.py"), encoding="utf-8") as f:
        src = f.read()
    lines = re.search(r"^FULL_MIN_LINES = (\d+)$", src, re.MULTILINE)
    header = re.search(r'^HEADER_FULL = re\.compile\(r"([^"]+)"\)$', src, re.MULTILINE)
    used = "if HEADER_FULL.search(header) or len(values) >= FULL_MIN_LINES:" in src
    ok = bool(lines) and int(lines.group(1)) == 400 and bool(header) and "Automatically generated file" in header.group(1) and used
    return ok, f"src/effective.py: FULL_MIN_LINES = {lines.group(1) if lines else None}, header pattern {header.group(1) if header else None!r}"


def none_can_hold_unread_files(d):
    """Projects of the none stratum can hold files whose name starts with sdkconfig and that the default build does
    not use (counted by stage 2), so the stratum does not mean that a project holds no configuration file at all."""
    s = strata_counts(d)
    ok = s["none"] > 0 and s["none_with_unused_files"] > 0
    return ok, f"{s['none_with_unused_files']} of {s['none']} projects of the none stratum hold such files"


def none_keeps_every_default(d):
    """'by construction': no project of the none stratum has an item away from its default, in the items of stage 2."""
    s = strata_counts(d)
    ok = s["none"] > 0 and s["none_away_from_a_default"] == 0
    return ok, f"{s['none_away_from_a_default']} of {s['none']} projects of the none stratum have an item away from its default"


def with_configuration_is_two_strata(d):
    """The numbers 'in the full and fragments strata' are those of the projects of exactly these two strata."""
    by = d.r["population"]["by_stratum"]
    e = x(d)["any_departure_by_stratum"]["with_configuration"]
    ok = e["hardening"]["projects"] == e["weakening"]["projects"] == by["full"] + by["fragments"]
    return ok, f"{e['hardening']['projects']} projects, full {by['full']} plus fragments {by['fragments']}"


def h5_population_is_two_strata(d):
    """The models of Table 5 are fitted on the projects of the full and fragments strata."""
    by = d.r["population"]["by_stratum"]
    n = d.r["h5_correlates"]["amended_with_configuration_only"]["projects"]
    return n == by["full"] + by["fragments"], f"{n} projects in the models, full {by['full']} plus fragments {by['fragments']}"


def explicit_population_is_fragments(d):
    """The explicit choices of ESP-IDF projects are computed for the fragments stratum."""
    e = d.r["explicit_choices_esp"]
    by = d.r["population"]["by_stratum"]
    ok = e["projects"] == e["any_tier1_item_set_to_safe"]["projects"] == by["fragments"]
    return ok, f"{e['projects']} projects, fragments stratum {by['fragments']}"


def equal_rates_are_all_zero(d):
    """Last round before submission (2026-12-02): every owner whose two rates are equal neither hardens nor weakens."""
    h = d.r["h2_asymmetry"]
    ok = h["owners_equal"] == h["owners_both_rates_zero"] > 0
    return ok, f"owners with equal rates {h['owners_equal']}, with both rates zero {h['owners_both_rates_zero']}"


def zephyr_tool_skips_core_dump_line(d):
    """Last round before submission (2026-12-02): the Zephyr reference list, which gate 1 reproduces from the pinned
    Zephyr sources, records exactly one line of the older hardening table that the table's own reader skips, the core
    dump line with an equals sign, from release 3.4.0 to 4.4.2. The table ends with 4.4.2, and the database of 4.5
    holds a rule for the option. That the defect was reported and confirmed rests on the owner's correspondence,
    which no test can read."""
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "catalogue", "zephyr.json")) as f:
        z = json.load(f)
    skipped = z["csv_lines_skipped_by_reader"]
    rules = [r for r in z["rules"] if r["symbol"] == "DEBUG_COREDUMP"]
    ok = (skipped == [{"line": "DEBUG_COREDUMP=n", "first": "v3.4.0", "last": "v4.4.2"}]
          and z["csv_releases"][-1] == "v4.4.2" and z["database_release"] == "v4.5.0"
          and len(rules) == 1 and rules[0]["recommended"] == "n")
    return ok, (f"skipped lines {skipped}, last release with the table {z['csv_releases'][-1]}, "
                f"database {z['database_release']} with {len(rules)} rule for DEBUG_COREDUMP")


# (file, anchor, test). The anchor is plain text of the .tex file.
# Re-anchored on 1 December 2026 to the owner's rewrite of the text. Each test is unchanged, and a claim is left out
# only where the rewrite no longer makes it (the abstract no longer says that departures are rare in both directions,
# and the hand check no longer says "but for only"). Claims that the rewrite added have tests of their own.
CLAIMS = [
    ("abstract", "For most options, almost every project keeps the default", h1_most_items_near_default),
    ("abstract", "Security features that are disabled by default are seldom enabled", protections_stay_off),
    ("abstract", "the percentage of projects with stated release evidence in the safe state was", n8_rose),
    ("abstract", "full configuration files first written before this change still allow insecure provisioning on the new release", full_files_keep_old),
    ("abstract", "the default values provided by ESP-IDF largely determine the security configurations that public projects "
     "built with this framework commit",
     h1_supported),
    ("introduction", "Overall, we find that the median percentage of projects that keep ESP-IDF's default state is", h1_supported),
    ("results", "when we restrict the analysis to the other two strata, the median (exploratory) share of projects that "
     "keep the item's default is still", h1_withconfig_same),
    ("introduction", "Security features that are disabled by default are rarely enabled by projects", protections_stay_off),
    ("introduction", "If ESP-IDF changes its default configuration to a more secure one, only some projects inherit this change", default_reaches_some),
    ("introduction", "the percentage of projects in the safe state was", n8_rose),
    ("introduction", "unless they specifically configure the respective option, which only a few projects do", few_set_it),
    ("introduction", "still allow provisioning without security (RQ2)", full_files_keep_old),
    ("introduction", "While deviations from defaults are rare overall", departures_rare),
    ("introduction", "we observe a slight predominance of weakening over hardening", h2_preregistered_weakening_higher),
    ("results", "In defaults files, in which every deviation from the defaults is a setting that the project wrote, hardening is more "
     "common than weakening", fragments_harden_more),
    ("method", "There were four changes to Part A:", change_logs),
    ("method", "Code search (6 queries, size slicing)", queries_six),
    ("method", "resolved configuration option values match", resolver_exact),
    ("method", "match those resolved by our configuration resolver", oldtools_same),
    ("method", "Both approaches need to agree on a per-project basis.", second_method),
    ("method", "the three tested terms of each H5 model) using Holm's procedure", holm_family_eleven),
    ("method", "with 2,000 resamples the smallest value it can take is 1/2,000", bootstrap_floor),
    ("results", "tier 1 protections that have an unsafe default configuration on the ESP32: hardware secure boot", defaults_esp32),
    ("results", "two more than on the ESP32: memory protection", defaults_esp32c6),
    ("results", "only two change their default state from safe to unsafe or vice versa on the ESP32", default_changes),
    ("results", "these are the only options that change their default state", default_changes_all_chips),
    ("results", "Table~\\ref{tab:flow} shows how we obtained our dataset of ESP-IDF projects.", flow_adds_up),
    ("results", "We were able to clone all", clone_all),
    ("results", "thus excluding projects that, for example, only target Linux (host builds) or the chip of the previous "
     "development kit ESP8266",
     foreign_mostly_linux_esp8266),
    ("results", "Most projects (\\pct{pop.class.application.pct}) belong to the application class.", applications_most),
    ("results", "Most protections that are disabled by default are almost never enabled by ESP-IDF developers.", protections_stay_off),
    ("results", "Almost all ESP-IDF projects (\\N{co.none}, or \\pct{co.none.pct}) do not enable any of the following five "
     "platform protections",
     platform_none_almost_all),
    ("results", "most options that weaken security and are disabled by default are almost never enabled by ESP-IDF developers", weakenings_stay_off),
    ("results", "only \\pct{N2.safe} verify server certificates", n2_conditional),
    ("results", "Provisioning without security mixes release lines with either default", n8_mixed),
    ("results", "Projects keep the defaults almost completely.", h1_supported),
    ("results", "This satisfies our criterion (decided in advance)", h1_supported),
    ("results", "items, at least 98\\% of projects keep the default state. The three exceptions apply only once another option is "
     "switched on: skipping server certificate verification",
     h1_exceptions_conditional),
    ("results", "items, at least 98\\% of projects keep the default state.", h1_most_items_near_default),
    ("results", "when we restrict the analysis to the other two strata, the median (exploratory) share of projects that "
     "keep the item's default is still",
     h1_withconfig),
    ("results", "\\emph{H2.} Projects rarely deviate from the defaults, in either direction.", departures_rare),
    ("results", "Although this difference is statistically significant", h2_preregistered_weakening_higher),
    ("results", "the effect size is small (rank-biserial correlation", h2_small),
    ("results", "the difference between the two pooled rates is not statistically distinguishable from zero", h2_pooled_no_difference),
    ("results", "In our data, no project changes the value of one of these items without changing its state", h1_value_is_state),
    ("results", "so both raw $p$-values are reported at the floor of 1/2,000, and the adjusted values follow from that floor",
     h3_p_at_floor),
    ("results", "with a defaults file and stated release evidence on release line 6.0 or later", h3_fragments_stated_evidence),
    ("results", "the fragments of \\N{xval.rt.B1.missed} do not enable it", rt_missed_means_unsafe),
    ("results", "These three shares have denominators of their own", table_items_denominators),
    ("method", "Our frozen rule also read a variant whose base file is absent", target_file_rule_corrected),
    ("results", "The cohorts are large for provisioning", h3_cohort_sizes),
    ("results", "Agreement is lower for rare protections (exploratory)", rt_rare_lower),
    ("results", "so for projects that commit only fragments, our shares of such protections may be too low", rt_rare_lower),
    ("results", "Overall agreement, which common states dominate, is about the same with", rt_own_kconfig_same),
    ("results", "Almost all such pairs are items that the file omits but its release defines", file_tree_mostly_omitted),
    ("results", "none of them tier 1, both apply with different values", file_tree_no_tier1_value_difference),
    ("results", "Most of them belong to catalog item", file_tree_concentrated),
    ("results", "of them tier 1, \\pct{xval.excl.share} of the tier 1 pairs) the file holds a value", file_tree_tier1_subset),
    ("results", "Excluding these two items for full configuration files balances out the per-owner comparison", h2_without_residue_balanced),
    ("results", "Excluding only the former does not remove the per-owner difference", stated_before_not_enough),
    ("results", "our data suggest that the per-owner difference can be explained by the values of the two items that changed "
     "their default in full configuration files",
     changed_items_account),
    ("results", "so they may also contain values copied over from an older release line", stated_after_rule),
    ("results", "hardening is more common than weakening, and most hardening deviations there enable the stack protector of the compiler",
     fragments_harden_more_m1),
    ("results", "In full configuration files, weakening is more common, and the two items that changed their default account for the largest part of it",
     full_weaken_more_n1),
    ("results", "are much more likely to be in the safe state for that item than projects on the last release line with the old default", both_flips),
    ("results", "which few do (exploratory: of the", few_set_it),
    ("results", "that state a first release prior to 6.0 still allow provisioning without security, compared to", full_files_keep_old),
    ("results", "since no full configuration file states a first release prior to 5.2, which is after the release line in which "
     "this item changed its default",
     n7b_no_old_full),
    ("results", "show an association with hardening or weakening that stands up to Holm correction", h5_none),
    ("results", "The term closest to significance is the class term in the model for hardening", h5_smallest_is_class_hardening),
    ("results", "Their tested terms lead to the same conclusions as Table~\\ref{tab:h5} once Holm correction is applied", h5_versions_agree_holm),
    ("results", "Again, none of its tested terms stand up to Holm correction.", h5_without_residue_none),
    ("results", "The percentage of projects with the compiler stack protector enabled decreases over release cohorts", h4_stack_down),
    ("results", "but we see no significant trend in the percentage of projects with any tier 1 hardening enabled", h4_hardening_flat),
    ("results", "the trend for any tier 1 hardening decreases in one subset and increases in another", h4_subsets_disagree),
    ("results", "What does change is the range of protections offered by the framework", offer_grows),
    ("results", "agree with our pipeline on every project of the full stratum for every headline item", second_method),
    ("results", "and over all other file sizes together at least as many files as the search reported", coverage_outside),
    ("results", "are more likely to include a full configuration file", gap_composition),
    ("results", "and to be applications", gap_composition),
    ("results", "We did not detect a clear difference in how often they have no tier 1 deviations from ESP-IDF's defaults", gap_same_departures),
    ("results", "at least one security-relevant configuration that hardens the default configuration, or at least one that weakens it",
     gap_same_departures),
    ("threats", "For ESP-IDF, repositories missed by our first sampling frame differ in the types of configuration files and project "
     "classes they contain", gap_composition),
    ("threats", "but we did not detect a clear difference in how often their projects deviate from defaults", gap_same_departures),
    ("results", "which uncaptured projects are more likely to allow", gap_n8),
    ("results", "These are the estimates fixed in advance. They overstate coverage", coverage_overstated),
    ("results", "and the first frame captures such repositories with greater frequency", coverage_more_bins),
    ("results", "Using these weights, we estimate that the first frame captured", coverage_intervals),
    ("results", "Both intervals hold the listed number, while the estimate without weighting would be", coverage_calibration),
    ("results", "GitHub's code search may not enumerate all repositories with a given file, however, if many repositories "
     "contain identical copies of that file",
     coverage_copies_returned_less),
    ("results", "Their repositories are more likely, however, to only contain project build files whose content ten or more "
     "collected repositories share",
     gap_copied),
    ("threats", "Our pre-specified coverage estimate is biased toward overestimating coverage, as our sampling design "
     "oversamples repositories with many configuration files",
     coverage_overstated),
    ("threats", "approximately one in five indexed GitHub repositories containing a Zephyr application is missing from our "
     "population",
     coverage_zephyr_one_in_five),
    ("results", "disagreements on unit are cases where our pipeline counts a directory as a project, but the AI agent does not", hand_unit_direction),
    ("results", "found all \\N{hand.spot.confirmed} answers to be correct", hand_spot_all),
    ("results", "ESP-IDF's build system uses the default chip unless the developer overrides it", hand_target_inferred_low),
    ("results", "there are no catalog items that are safe by default on one chip and unsafe by default on another chip within "
     "the same ESP-IDF release line",
     chip_defaults_agree),
    ("results", "disagreements on inferred release lines, our pipeline infers a newer release line than the AI agent", hand_line_newer),
    ("results", "is off by at most one release line in all full files", fp_within_one_all),
    ("threats", "can be explained by this", rater_adjudicated),
    ("threats", "keep its default value. Thus, adding them could move the H1 median by at most one rank", rater_items_negligible),
    ("threats", "Thus, adding them could move the H1 median by at most one rank", catalogue_bound),
    ("results", "the only one that differs substantively between captured and uncaptured projects", gap_other_items),
    ("results", "would have reported the fragments stratum on explicit settings only if this number had been below", round_trip),
    ("results", "or for N2, skipping server certificate verification, which is based on few projects", sensitivity_n2),
    ("results", "None of these choices substantively affected the percentage of projects in the safe state for the headline items B1, S1, M1, B6, and N4",
     sens_others_small),
    ("results", "The two items whose default depends on the release line do depend on these choices", sens_flips_depend),
    ("results", "H1 held in all subsets we examined", sens_h1_all),
    ("results", "The small difference we observe for H2 was not statistically significant when we limited attention to at most "
     "one project per repository owner",
     sens_h2_one_per_owner),
    ("discussion", "items of H1, at least 98\\% of projects keep ESP-IDF's default state, and the three exceptions apply only once "
     "another option is switched on", h1_exceptions_conditional),
    ("discussion", "items of H1, at least 98\\% of projects keep ESP-IDF's default state", h1_most_items_near_default),
    ("discussion", "That is also true for security options that are not enabled by default (and rarely enabled by projects)", protections_stay_off),
    ("discussion", "and for weakening options that are not enabled by default (and almost never enabled)", weakenings_stay_off),
    ("discussion", "In our exploratory analysis this holds both in the full and fragments strata and in the no configuration stratum",
     h1_withconfig),
    ("discussion", "Default states thus dominate the configurations we reconstruct", h1_supported),
    ("discussion", "almost none of these projects explicitly configure this option against the new default", few_set_it),
    ("discussion", "still allow provisioning without security. To overcome this issue", full_files_keep_old),
    ("discussion", "Deviations from ESP-IDF's defaults are rare, and they go both ways", departures_rare),
    ("discussion", "of them use the development mode (which is the default for this option", s2_development),
    ("discussion", "the tier 1 weakening configuration that the most owners make is enabling the option that unlocks insecure TLS "
     "configurations",
     weakening_top_n1_n2),
    ("discussion", "of analyzed Zephyr applications do not explicitly set any of the hardening database symbols", zephyr_none_minority),
    ("discussion", "Most of the remaining analyzed applications enable logging or console output", zephyr_logging),
    ("discussion", "analyzed applications most frequently contradict recommendations from Zephyr's base profile by enabling a test "
     "random number generator",
     zephyr_trng),
    ("threats", "For most of them, this inference falls back to the most recent release line that predates the project's last commit", commit_date_most),
    ("threats", "except for the configuration items about provisioning without security and HTTP digest authentication", board_files),
    ("conclusion", "developers of ESP-IDF projects rarely override security-relevant configuration options", h1_supported),
    ("conclusion", "developers of ESP-IDF projects rarely override security-relevant configuration options", departures_rare),
    ("conclusion", "leaving the vast majority of security protections disabled where they are disabled by default", protections_stay_off),
    ("conclusion", "this protection is much more common among projects configuring newer versions of ESP-IDF", n8_rose),
    ("conclusion", "the change reaches projects using defaults files in a fresh build but does not extend to the majority of "
     "projects that checked in full configuration files",
     default_reaches_some),
    ("conclusion", "framework defaults effectively determine the committed security configuration of the open-source ESP-IDF projects we analyzed",
     h1_supported),
    ("threats", "verified that it yields identical results for all projects", second_method),
    # claims added in the second revision round of 2026-12-01
    ("results", "A broader check also marks", zephyr_broad_consistent),
    ("results", "Weighted shares of all analyzed Zephyr applications that set a base profile item", zephyr_figure_top14),
    ("results", "(the 14 items set most often)", zephyr_figure_top14),
    ("threats", "the weight of that one repository among", catalogue_bound_upper),
    ("threats", "This bound covers only these two omissions", catalogue_bound_upper),
    ("results", "projects without one whose build file names unresolved defaults files). None of these choices substantively affected",
     selection_esp_small),
    # Fifth revision round (2026-12-02): the strata are described by the files that stage 2 reads. The three anchors above that
    # held the earlier short forms ("projects that commit a configuration file") moved to the new wording with their tests.
    ("method", "when its \\sym{sdkconfig} is a full configuration file (it carries ESP-IDF's generated header or at least 400 "
     "configuration lines)", full_file_rule),
    ("method", "when it has no full file but at least one selected defaults file (see below) holds a configuration line, and the no "
     "configuration stratum (none) otherwise", strata_follow_read_files),
    ("method", "A project of the none stratum can thus hold configuration files that we do not read", none_can_hold_unread_files),
    ("results", "Projects of the no configuration stratum keep every default by construction", none_keeps_every_default),
    ("results", "In the full and fragments strata, these numbers are", with_configuration_is_two_strata),
    ("results", "using the projects of the full and fragments strata", h5_population_is_two_strata),
    ("results", "Of ESP-IDF projects in the fragments stratum", explicit_population_is_fragments),
    ("results", "the two rates are equal, in every case because the owner neither hardens nor weakens any tier 1 item",
     equal_rates_are_all_zero),
    ("ethics", "in Zephyr releases 3.4.0 to 4.4.2 (not in 4.5), the hardening tool never checks the core dump option, whose "
     "line in its list holds an equals sign instead of a comma", zephyr_tool_skips_core_dump_line),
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
