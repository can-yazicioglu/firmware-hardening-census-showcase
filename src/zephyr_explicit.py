"""Zephyr part of the analysis: explicit settings of applications (method part B, section 8).

usage: zephyr_explicit.py <census_dir> <analysis_dir> <zephyr_reference.json>

For every included Zephyr application the script reads the application's own
configuration fragments and compares them with the rules of the project's
hardening database. Effective values are not computed for Zephyr, so every
number here is a statement about explicit choices only. Writes
<analysis_dir>/zephyr_results.json and <analysis_dir>/zephyr_apps.jsonl.

The files are selected as Zephyr's build selects them (select_files, a correction
of 2026-12-01 in the change log of method part B): the files that CONF_FILE names
replace prj.conf. The rule frozen before the analysis read prj.conf in every case
(select_files_frozen). Its results are kept under "frozen_rule" for comparison.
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
    A later file overrides an earlier one.
    Returns the files and whether the selection is unresolved: CONF_FILE holds a variable, a path outside
    the application directory or a name that the repository does not hold, so the stored files cannot show
    what the build reads."""
    if "CONF_FILE" in sets:
        parts = parts_of(sets["CONF_FILE"])
        used = [n for n in names_in(sets["CONF_FILE"]) if n in conf]
        unresolved = not parts or len(used) != len(parts)
    else:
        used = ["prj.conf"] if "prj.conf" in conf else []
        unresolved = False
    for var in ("EXTRA_CONF_FILE", "OVERLAY_CONFIG"):
        used += [n for n in names_in(sets.get(var, "")) if n in conf and n not in used]
    return used, unresolved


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
            for name, value in facts.get(other.get("CMakeLists.txt", ""), {}).get("sets", []):
                sets.setdefault(name, value)
            used, unresolved = select_files(conf, sets)
            used_frozen = select_files_frozen(conf, sets)
            values = read_values(census, conf, used)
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
            "applications_whose_verdicts_change": sum(1 for a in apps if a["rules"] != a["rules_frozen"] or a["markers_on"] != a["markers_on_frozen"])}
        res["frozen_rule"] = {"summary": summary(frame, apps, "rules_frozen", "markers_on_frozen"),
                              "markers": {m: frame.share((a, True, m in a["markers_on_frozen"]) for a in apps) for m in markers}}
        if resolved:
            # weights recomputed within the subset, so that every repository again counts once
            per = collections.Counter(a["repo"] for a in resolved)
            sub = [{**a, "w": 1.0 / per[a["repo"]]} for a in resolved]
            fr = Frame(sub)
            res["without_unresolved_selection"] = {"applications": len(sub), "summary": summary(fr, sub),
                                                   "markers": {m: fr.share((a, True, m in a["markers_on"]) for a in sub) for m in markers}}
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
