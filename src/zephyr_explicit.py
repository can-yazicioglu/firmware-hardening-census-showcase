"""Zephyr part of the analysis: explicit settings of applications (method part B, section 8).

usage: zephyr_explicit.py <census_dir> <analysis_dir> <zephyr_reference.json>

For every included Zephyr application the script reads the application's own
configuration fragments and compares them with the rules of the project's
hardening database. Effective values are not computed for Zephyr, so every
number here is a statement about explicit choices only. Writes
<analysis_dir>/zephyr_results.json and <analysis_dir>/zephyr_apps.jsonl.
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


def names_in(value):
    out = []
    for part in re.split(r"[;\s]+", value.replace('"', " ")):
        name = DIR_VARIABLE.sub("", part.strip())
        name = name.removeprefix("./")
        if name and "$" not in name and not name.startswith(("/", "..")):
            out.append(name)
    return out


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
            used = ["prj.conf"] if "prj.conf" in conf else []
            for var in BUILD_VARS:
                used += [n for n in names_in(sets.get(var, "")) if n in conf and n not in used]
            values, sysbuild_mcuboot = {}, False
            for name in used:
                t = read_blob(census, conf[name])
                if t is not None:
                    values.update(kcfg.parse_text(t)[0])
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
                   "rules": {s: verdict(r, values.get(s)) for s, r in rules.items() if s in values},
                   "board_rules": {s: verdict(r, board_values.get(s)) for s, r in rules.items() if s in board_values},
                   "markers_on": sorted(m for m in markers if values.get(m) == "y"),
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
        res["summary"] = {
            "any_base_rule_against": frame.share((a, True, any(v == "against" and s in base for s, v in a["rules"].items())) for a in apps),
            "any_base_rule_in_line": frame.share((a, True, any(v == "in_line" and s in base for s, v in a["rules"].items())) for a in apps),
            "any_strict_only_rule_against": frame.share((a, True, any(v == "against" and s not in base for s, v in a["rules"].items())) for a in apps),
            "any_strict_only_rule_in_line": frame.share((a, True, any(v == "in_line" and s not in base for s, v in a["rules"].items())) for a in apps),
            "any_not_secure_marker_on": frame.share((a, True, bool(a["markers_on"])) for a in apps),
            "no_rule_symbol_written_at_all": frame.share((a, True, not a["rules"]) for a in apps)}
        res["markers"] = {m: frame.share((a, True, m in a["markers_on"]) for a in apps) for m in markers}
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
