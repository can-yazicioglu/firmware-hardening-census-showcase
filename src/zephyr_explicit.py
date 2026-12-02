"""Zephyr part of the analysis: explicit settings of applications (method part B, section 8).

usage: zephyr_explicit.py <census_dir> <analysis_dir> <zephyr_reference.json>

For every included Zephyr application the script reads the application's own
configuration fragments and compares them with the rules of the project's
hardening database. Effective values are not computed for Zephyr, so every
number here is a statement about explicit choices only. Writes
<analysis_dir>/zephyr_results.json and <analysis_dir>/zephyr_apps.jsonl.

The files are selected by a static reading of the build variables that the stored
build file sets, following Zephyr's selection rule (select_files, a correction of
2026-12-01 in the change log of method part B): the files that CONF_FILE names
replace prj.conf. The rule frozen before the analysis read prj.conf in every case
(select_files_frozen). Its results are kept under "frozen_rule" for comparison.
A static reading cannot see files passed on the command line, list appends or the
conditions around an assignment. selection_unresolved (second revision round of
2026-12-01) marks the applications whose stored files cannot show the selection,
and the results without them are kept under "without_any_unresolved_selection".
A file that the lists name twice takes effect at its last place, as in Zephyr's merge (merge_order, a
correction of 2026-12-02 after a fourth pre-submission review). Until then it kept its first place. The
number of applications that name a file twice and the number whose values this changes are kept under
"selection".
"""
import collections
import json
import os
import re
import sys

if os.geteuid() == 0:
    sys.exit("refusing to run as root. Use scripts/as_census.sh")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # our own src dir
import kcfg
from estimate import Frame

SB_MCUBOOT = re.compile(r"(?m)^\s*SB_CONFIG_BOOTLOADER_MCUBOOT\s*=\s*y\s*$")
CONTEXT = {"mcuboot": ("BOOTLOADER_MCUBOOT",), "tfm": ("BUILD_WITH_TFM",), "user_mode": ("USERSPACE",),
           "stack_canaries": ("STACK_CANARIES", "STACK_CANARIES_STRONG", "STACK_CANARIES_ALL", "STACK_CANARIES_EXPLICIT")}
BUILD_VARS = ("CONF_FILE", "EXTRA_CONF_FILE", "OVERLAY_CONFIG")
DIR_VARIABLE = re.compile(r"^\$\{(?:CMAKE_CURRENT_LIST_DIR|CMAKE_CURRENT_SOURCE_DIR|CMAKE_SOURCE_DIR|APPLICATION_SOURCE_DIR|PROJECT_SOURCE_DIR)\}/")


def read_blob(census, sha):
    p = os.path.join(census, "blobs", sha[:2], sha)
    if not os.path.exists(p):
        return None
    with open(p, encoding="utf-8", errors="replace") as f:
        return f.read()


def parts_of(value):
    """The file names of a CMake list value, with the application directory variables removed."""
    out = []
    for part in re.split(r"[;\s]+", value.replace('"', " ")):
        name = DIR_VARIABLE.sub("", part.strip()).removeprefix("./")
        if name:
            out.append(name)
    return out


def names_in(value):
    """The names of a CMake list value that a stored build file resolves: no variable, no path outside the application."""
    return [n for n in parts_of(value) if "$" not in n and not n.startswith(("/", ".."))]


def select_files_frozen(conf, sets):
    """The rule frozen before the analysis: prj.conf, then the files that the three build variables name."""
    used = ["prj.conf"] if "prj.conf" in conf else []
    for var in BUILD_VARS:
        used += [n for n in names_in(sets.get(var, "")) if n in conf and n not in used]
    return used


def select_files(conf, sets):
    """The application's own configuration files in merge order, as Zephyr's build reads them.

    A set CONF_FILE replaces prj.conf: the files it names are the application configuration, and prj.conf
    is read only when CONF_FILE names it. Without CONF_FILE the application configuration is prj.conf.
    The files that EXTRA_CONF_FILE and OVERLAY_CONFIG name are merged after it. Checked in the pinned
    Zephyr 4.5.0: cmake/modules/configuration_files.cmake looks for prj.conf only if CONF_FILE is not
    defined and merges OVERLAY_CONFIG into EXTRA_CONF_FILE, and cmake/modules/kconfig.cmake merges
    CONF_FILE before EXTRA_CONF_FILE. Between the two extra variables the frozen rule's order is kept.
    A later file overrides an earlier one, and a file that is named twice takes effect at its last place
    (merge_order).
    Returns the files and whether the selection is unresolved: CONF_FILE holds a variable, a path outside
    the application directory or a name that the repository does not hold, so the stored files cannot show
    what the build reads."""
    listed, unresolved = listed_files(conf, sets)
    return merge_order(listed), unresolved


def listed_files(conf, sets):
    """Every file name of the merge list in the order of the build, a repeated name included, and whether CONF_FILE
    is unresolved (see select_files)."""
    if "CONF_FILE" in sets:
        parts = parts_of(sets["CONF_FILE"])
        listed = [n for n in names_in(sets["CONF_FILE"]) if n in conf]
        unresolved = not parts or len(listed) != len(parts)
    else:
        listed = ["prj.conf"] if "prj.conf" in conf else []
        unresolved = False
    for var in ("EXTRA_CONF_FILE", "OVERLAY_CONFIG"):
        listed += [n for n in names_in(sets.get(var, "")) if n in conf]
    return listed, unresolved


def merge_order(listed):
    """The files that decide the merged values, each at its last place in the list.

    Zephyr's build hands its list to the merge in order, and the merge reads the files one after another, so a later
    file overrides an earlier one and a file that the list names again overrides what was read between its two
    places. Checked in the pinned Zephyr 4.5.0: cmake/modules/kconfig.cmake builds merge_config_files from the
    CONF_FILE list and then the EXTRA_CONF_FILE list without removing a name that both hold, scripts/kconfig/kconfig.py
    loads the listed files in sequence, and zephyr_get(... MERGE REVERSE) in cmake/modules/extensions.cmake keeps the
    last place of a name that EXTRA_CONF_FILE and OVERLAY_CONFIG repeat. Keeping only the last place of each name
    gives the same merged values as reading the whole list. Until 2026-12-02 a repeated name kept its first place
    (first_place_order), which differs when another file between the two places sets the same symbol."""
    kept = []
    for n in reversed(listed):
        if n not in kept:
            kept.append(n)
    kept.reverse()
    return kept


def first_place_order(listed):
    """The order used until 2026-12-02: a repeated name keeps its first place. Kept to count what the correction changes."""
    kept = []
    for n in listed:
        if n not in kept:
            kept.append(n)
    return kept


def selection_unresolved(conf, sets, assignments):
    """The broader check of whether the stored files can show what the build reads (added 2026-12-01 in the second
    revision round, method part B change log). select_files marks a selection as unresolved from CONF_FILE alone,
    and that flag is kept for comparison. This check also marks the two supplemental variables and repeated
    assignments, which select_files resolves silently:
      supplemental: EXTRA_CONF_FILE or OVERLAY_CONFIG holds a variable, a path outside the application directory,
        a word that is not a file name (for example a CMake cache option) or a name that the repository does not hold.
      repeated: one of the three variables is set more than once with different values, so the selection depends
        on a condition or on the order of the statements, while select_files reads the first value.
    assignments are the stored (name, value) pairs of the build file in their order. Returns the two flags."""
    supplemental = False
    for var in ("EXTRA_CONF_FILE", "OVERLAY_CONFIG"):
        if var in sets:
            parts = parts_of(sets[var])
            supplemental |= len([n for n in names_in(sets[var]) if n in conf]) != len(parts)
    values = collections.defaultdict(set)
    for name, value in assignments:
        if name in BUILD_VARS:
            values[name].add(value)
    repeated = any(len(v) > 1 for v in values.values())
    return supplemental, repeated


def read_values(census, conf, names):
    """The values the named files set, merged in order (a later file overrides an earlier one)."""
    values = {}
    for name in names:
        t = read_blob(census, conf[name])
        if t is not None:
            values.update(kcfg.parse_text(t)[0])
    return values


def verdict(rule, value):
    """in_line, against or not_set for one rule and the value an application wrote (or None)."""
    if value is None:
        return "not_set"
    rec = rule["recommended"]
    if isinstance(rec, dict):
        try:
            return "in_line" if int(value, 0) >= int(rec["min"]) else "against"
        except ValueError:
            return "against"
    return "in_line" if value == rec else "against"


def main():
    census, adir, ref_path = sys.argv[1:4]
    with open(ref_path) as f:
        ref = json.load(f)
    rules = {r["symbol"]: r for r in ref["rules"]}
    markers = [m["symbol"] for m in ref["not_secure_markers"]]
    facts = {}
    with open(os.path.join(census, "facts.jsonl")) as f:
        for line in f:
            try:
                d = json.loads(line)
            except ValueError:
                continue
            if d.get("k") == "cmake" and d.get("sets"):
                facts[d["sha"]] = d
    apps = []
    with open(os.path.join(adir, "projects.jsonl")) as f:
        for raw in f:
            p = json.loads(raw)
            if p["framework"] != "zephyr" or p["status"] != "included":
                continue
            d = p["dir"]
            prefix = d + "/" if d else ""
            conf = {path[len(prefix):]: sha for path, sha, kind in p["config_files"] if kind == "conf"}
            other = {path[len(prefix):]: sha for path, sha, kind in p["other_files"] if "/" not in path[len(prefix):]}
            sets = {}
            assignments = facts.get(other.get("CMakeLists.txt", ""), {}).get("sets", [])
            for name, value in assignments:
                sets.setdefault(name, value)
            listed, unresolved = listed_files(conf, sets)
            used = merge_order(listed)
            supplemental, repeated = selection_unresolved(conf, sets, assignments)
            used_frozen = select_files_frozen(conf, sets)
            values = read_values(census, conf, used)
            # correction of 2026-12-02: a file named twice takes effect at its last place. What that changes is counted.
            named_twice = len(listed) != len(used)
            order_changes_values = named_twice and read_values(census, conf, first_place_order(listed)) != values
            values_frozen = values if used_frozen == used else read_values(census, conf, used_frozen)
            sysbuild_mcuboot = False
            if "sysbuild.conf" in conf:
                t = read_blob(census, conf["sysbuild.conf"])
                sysbuild_mcuboot = bool(t and SB_MCUBOOT.search(t))
            board_values = {}
            for name, sha in sorted(conf.items()):
                if name.startswith("boards/") and name.count("/") == 1:
                    t = read_blob(census, sha)
                    if t is not None:
                        board_values.update(kcfg.parse_text(t)[0])
            app = {"repo": p["repo"], "owner": p["owner"], "dir": d, "class": p["class"], "n_fragments": len(used), "n_board_files": sum(
                       1 for n in conf if n.startswith("boards/") and n.count("/") == 1),
                   "conf_file_set": "CONF_FILE" in sets, "conf_file_unresolved": unresolved, "files_differ_from_frozen_rule": used != used_frozen,
                   "supplemental_unresolved": supplemental, "repeated_assignment": repeated,
                   "selection_unresolved": unresolved or supplemental or repeated,
                   "file_named_twice": named_twice, "merge_order_changes_values": order_changes_values,
                   "rules": {s: verdict(r, values.get(s)) for s, r in rules.items() if s in values},
                   "rules_frozen": {s: verdict(r, values_frozen.get(s)) for s, r in rules.items() if s in values_frozen},
                   "board_rules": {s: verdict(r, board_values.get(s)) for s, r in rules.items() if s in board_values},
                   "markers_on": sorted(m for m in markers if values.get(m) == "y"),
                   "markers_on_frozen": sorted(m for m in markers if values_frozen.get(m) == "y"),
                   "context": {k: any(values.get(s) == "y" for s in syms) for k, syms in CONTEXT.items()}}
            app["context"]["mcuboot"] = app["context"]["mcuboot"] or sysbuild_mcuboot
            apps.append(app)
    per_repo = collections.Counter(a["repo"] for a in apps)
    for a in apps:
        a["w"] = 1.0 / per_repo[a["repo"]]
    with open(os.path.join(adir, "zephyr_apps.jsonl"), "w") as f:
        f.writelines(json.dumps(a) + "\n" for a in apps)
    res = {"database_release": ref["database_release"], "population": {
        "applications": len(apps), "repositories": len(per_repo), "owners": len({a["owner"] for a in apps}),
        "by_class": dict(collections.Counter(a["class"] for a in apps)), "with_a_configuration_fragment": sum(1 for a in apps if a["n_fragments"]),
        "with_board_files": sum(1 for a in apps if a["n_board_files"])}}
    if apps:
        frame = Frame(apps)
        base = {s for s, r in rules.items() if r["profile"] == "base"}
        res["rules"] = {}
        for s, r in sorted(rules.items()):
            entry = {"profile": r["profile"], "recommended": r["recommended"]}
            for v in ("in_line", "against"):
                entry[v] = frame.share((a, True, a["rules"].get(s) == v) for a in apps)
                entry["board_file_" + v] = sum(1 for a in apps if a["board_rules"].get(s) == v)
            res["rules"][s] = entry

        def summary(fr, group, key="rules", mkey="markers_on"):
            return {
                "any_base_rule_against": fr.share((a, True, any(v == "against" and s in base for s, v in a[key].items())) for a in group),
                "any_base_rule_in_line": fr.share((a, True, any(v == "in_line" and s in base for s, v in a[key].items())) for a in group),
                "any_strict_only_rule_against": fr.share((a, True, any(v == "against" and s not in base for s, v in a[key].items())) for a in group),
                "any_strict_only_rule_in_line": fr.share((a, True, any(v == "in_line" and s not in base for s, v in a[key].items())) for a in group),
                "any_not_secure_marker_on": fr.share((a, True, bool(a[mkey])) for a in group),
                "no_rule_symbol_written_at_all": fr.share((a, True, not a[key]) for a in group)}
        res["summary"] = summary(frame, apps)
        res["markers"] = {m: frame.share((a, True, m in a["markers_on"]) for a in apps) for m in markers}
        # the correction of 2026-12-01 (method part B change log): which applications it touches, what the frozen
        # rule gave, and the results without the applications whose selection the stored files cannot show
        resolved = [a for a in apps if not a["conf_file_unresolved"]]
        res["selection"] = {
            "applications_setting_conf_file": sum(1 for a in apps if a["conf_file_set"]),
            "applications_conf_file_unresolved": len(apps) - len(resolved),
            "applications_whose_files_change": sum(1 for a in apps if a["files_differ_from_frozen_rule"]),
            "applications_whose_files_change_resolved": sum(1 for a in resolved if a["files_differ_from_frozen_rule"]),
            "applications_whose_verdicts_change": sum(1 for a in apps if a["rules"] != a["rules_frozen"] or a["markers_on"] != a["markers_on_frozen"]),
            # the broader check of the second revision round (selection_unresolved): the counts of each kind and of all
            # applications that any kind marks, so the comparison with the CONF_FILE flag above stays possible
            "applications_supplemental_unresolved": sum(1 for a in apps if a["supplemental_unresolved"]),
            "applications_repeated_assignment": sum(1 for a in apps if a["repeated_assignment"]),
            "applications_selection_unresolved": sum(1 for a in apps if a["selection_unresolved"]),
            "applications_selection_unresolved_beyond_conf_file": sum(1 for a in apps if a["selection_unresolved"] and not a["conf_file_unresolved"]),
            "applications_selection_unresolved_with_a_rule_symbol": sum(1 for a in apps if a["selection_unresolved"] and a["rules"]),
            # the correction of 2026-12-02 (merge_order): applications whose lists name a file twice, and those among them
            # whose merged values differ between the last place and the first place of the repeated file
            "applications_naming_a_file_twice": sum(1 for a in apps if a["file_named_twice"]),
            "applications_whose_values_change_with_the_merge_order": sum(1 for a in apps if a["merge_order_changes_values"])}
        res["frozen_rule"] = {"summary": summary(frame, apps, "rules_frozen", "markers_on_frozen"),
                              "markers": {m: frame.share((a, True, m in a["markers_on_frozen"]) for a in apps) for m in markers}}

        def without(group):
            # weights recomputed within the subset, so that every repository again has a total weight of one
            per = collections.Counter(a["repo"] for a in group)
            sub = [{**a, "w": 1.0 / per[a["repo"]]} for a in group]
            fr = Frame(sub)
            return {"applications": len(sub), "summary": summary(fr, sub),
                    "markers": {m: fr.share((a, True, m in a["markers_on"]) for a in sub) for m in markers}}
        if resolved:
            res["without_unresolved_selection"] = without(resolved)
        broadly_resolved = [a for a in apps if not a["selection_unresolved"]]
        if broadly_resolved:
            res["without_any_unresolved_selection"] = without(broadly_resolved)
        res["context"] = {k: frame.share((a, True, a["context"][k]) for a in apps) for k in CONTEXT}
        applications = [a for a in apps if a["class"] == "application"]
        if applications:
            fr = Frame(applications)
            res["summary_application_class"] = {
                "applications": len(applications),
                "any_base_rule_against": fr.share((a, True, any(v == "against" and s in base for s, v in a["rules"].items())) for a in applications),
                "any_base_rule_in_line": fr.share((a, True, any(v == "in_line" and s in base for s, v in a["rules"].items())) for a in applications)}
    with open(os.path.join(adir, "zephyr_results.json"), "w") as f:
        json.dump(res, f, indent=1)
    print(json.dumps(res["population"]))


if __name__ == "__main__":
    main()
