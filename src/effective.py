"""Stage 2 of the analysis: the effective configuration of every included ESP-IDF project.

usage: effective.py <census_dir> <analysis_dir> <history_dir> <baselines_dir> <resolved_catalogue.json> <renames.json>

Implements method part B, sections 4 and 5. For each included project it decides
the stratum, the chip target and the release line, builds the effective
configuration, and evaluates every catalogue item: state, default state and
departure. Writes <analysis_dir>/esp_items.jsonl (one line per project) and
<analysis_dir>/stage2.json (counts). Run with the interpreter of the virtual
environment that holds esp-idf-kconfig, as the unprivileged user.
"""
import collections
import hashlib
import json
import multiprocessing
import os
import re
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # our own src dir
import catalogue
import idfconf
import kcfg

HEADER_FULL = re.compile(r"Automatically generated file|Project Configuration")
HEADER_VERSION = re.compile(r"\(ESP-IDF\)\s+v?(\d+)\.(\d+)")
HEADER_FRAMEWORK = re.compile(r"#\s*(.*?)\s+(?:v?\d+\.\d+\S*\s+)?Project Configuration")
VERSION = re.compile(r"v?(\d+)\.(\d+)(?:\.\d+)?")
LOCK_VERSION = re.compile(r"\s*version:\s*['\"]?(\d+)\.(\d+)")


def lock_idf_version(text):
    """The framework version in a dependencies.lock file: the version line inside the block of the idf entry, and only
    there. Until 2026-11-30 a pattern could run past an idf entry without a version into the next dependency."""
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if line.strip() == "idf:":
            indent = len(line) - len(line.lstrip())
            for inner in lines[i + 1:]:
                if inner.strip() and len(inner) - len(inner.lstrip()) <= indent:
                    break                       # the block of the idf entry ends here
                m = LOCK_VERSION.match(inner)
                if m:
                    return int(m.group(1)), int(m.group(2))
    return None
TARGET_NAME = re.compile(r"[a-z][a-z0-9_]*")
FULL_MIN_LINES = 400
FOREIGN_SHARE = 0.5


def line_key(line):
    return [int(x) for x in line.split(".")]


class Releases:
    """The scanned release lines, their targets, first release dates and defined symbols."""

    def __init__(self, history_dir, baselines_dir, dates_path, renames_path):
        self.history = history_dir
        with open(os.path.join(baselines_dir, "summary.json")) as f:
            summary = json.load(f)
        self.tag = {".".join(t.lstrip("v").split(".")[:2]): t for t in summary}
        self.lines = sorted(self.tag, key=line_key)
        self.targets = {line: sorted(summary[self.tag[line]]["targets"]) for line in self.lines}
        self.all_targets = sorted({t for ts in self.targets.values() for t in ts})
        with open(dates_path) as f:
            self.first_release = {k: v["first_release"] for k, v in json.load(f).items()}
        self.defined = {}
        for line in self.lines:
            for target in self.targets[line]:
                with open(os.path.join(baselines_dir, self.tag[line], target + ".json")) as f:
                    self.defined[(line, target)] = set(json.load(f))
        with open(renames_path) as f:
            ren = json.load(f)
        self.old_names = collections.defaultdict(set)      # line -> old names that the line still accepts
        self.renamed_from = collections.defaultdict(set)   # new name -> old names, over all lines
        self.renamed_to = collections.defaultdict(set)     # old name -> new names, over all lines
        for old, targets in ren.items():
            for new, _inv, first, last in targets:
                self.renamed_from[new].add(old)
                self.renamed_to[old].add(new)
                for line in self.lines:
                    if line_key(".".join(first.lstrip("v").split(".")[:2])) <= line_key(line) <= line_key(".".join(last.lstrip("v").split(".")[:2])):
                        self.old_names[line].add(old)

    def nearest_line(self, major, minor):
        """The scanned line of a version, or the nearest older scanned line."""
        want = [major, minor]
        older = [ln for ln in self.lines if line_key(ln) <= want]
        return older[-1] if older else self.lines[0]

    def line_for_target(self, line, target):
        """The line itself when it supports the target, else the oldest line that does."""
        if target in self.targets[line]:
            return line
        ok = [ln for ln in self.lines if target in self.targets[ln]]
        newer = [ln for ln in ok if line_key(ln) >= line_key(line)]
        return (newer or ok)[0] if ok else None

    def by_date(self, iso_date):
        older = [ln for ln in self.lines if self.first_release[ln][:10] <= iso_date[:10]]
        return older[-1] if older else self.lines[0]

    def fingerprint(self, symbols, target):
        """Share of the symbols that each line defines for the target. Returns (best line, best share, all shares)."""
        if not symbols:
            return None, 0.0, {}
        shares = {}
        for line in self.lines:
            if target in self.targets[line]:
                known = self.defined[(line, target)] | self.old_names[line]
                shares[line] = sum(1 for s in symbols if s in known) / len(symbols)
        if not shares:
            return None, 0.0, {}
        best = max(shares.values())
        line = max((ln for ln, v in shares.items() if v == best), key=line_key)   # ties go to the newest line
        return line, best, shares


def read_blob(census, sha):
    p = os.path.join(census, "blobs", sha[:2], sha)
    if not os.path.exists(p):
        return None
    with open(p, encoding="utf-8", errors="replace") as f:
        return f.read()


def fragment_names(value):
    """File names in a SDKCONFIG_DEFAULTS value of a build file, with the usual directory variables removed."""
    out = []
    for part in re.split(r"[;\s]+", value.replace('"', " ")):
        name = re.sub(r"^\$\{(?:CMAKE_CURRENT_LIST_DIR|CMAKE_CURRENT_SOURCE_DIR|CMAKE_SOURCE_DIR|PROJECT_DIR|PROJECT_SOURCE_DIR)\}/", "", part.strip())
        name = name.removeprefix("./")
        if name and "$" not in name and not name.startswith(("/", "..")):
            out.append(name)
    return out


def clean_target(value):
    """The chip name at the start of a target value, or None when the value is not a literal name.
    A build file may add cache arguments after the name, or take the name from a variable."""
    m = TARGET_NAME.match((value or "").strip().strip('"').strip().lower())
    return m.group(0) if m else None


def item_symbols(cat, item, releases):
    """Every symbol name whose line must be removed to see the default of an item, old names included."""
    names = set(item.get("symbols", [])) | {m for ms in item.get("levels", {}).values() for m in ms} | set(item.get("bool_alias", {}))
    names |= {old for old, (iid, _new) in cat.get("derived_aliases", {}).items() if iid == item["id"]}
    grown = True
    while grown:
        more = {old for n in names for old in releases.renamed_from.get(n, ())} - names
        grown = bool(more)
        names |= more
    return names


def strip_symbols(text, names):
    keep = []
    for line in text.splitlines():
        m = kcfg.SET_RE.match(line) or kcfg.UNSET_RE.match(line)
        if m and m.group(1)[7:] in names:
            continue
        keep.append(line)
    return "\n".join(keep) + "\n"


def drop_mirrors(values, releases):
    """A full file written by a newer release repeats old symbol names after the current settings, in a section
    for backward compatibility. Such an old name is the same setting as its new name, not a second one. It is
    dropped when one of its new names (by the official rename tables) is also in the file."""
    return {k: v for k, v in values.items() if not (releases.renamed_to.get(k, set()) & values.keys())}


def departure(safe, default_safe):
    if safe is None or default_safe is None:
        return None
    if safe and not default_safe:
        return "hardening"
    if default_safe and not safe:
        return "weakening"
    return "none"


def evaluate_project(cat, tree, texts, full_values, item_names, all_names):
    """States, default states and departures of all items for one project configuration."""
    wanted = sorted(all_names)
    tree.load(texts)
    first = tree.get([*wanted, "BT_ENABLED"])
    loaded = catalogue.evaluate_all(cat, first)
    if full_values is not None:
        state = catalogue.evaluate_all(cat, catalogue.from_full_file({k: v for k, v in full_values.items() if k in all_names}))
        # The framework leaves a switch out of the file when its prompt is not visible. Such an item
        # exists in the release (the tree knows it), so it is not applicable, not absent.
        # A switch without a prompt is also left out while it is off. Its state is the one the tree computes.
        derived = {it["id"] for it in cat["items"] if it.get("derived_switch")}
        for i, st in state.items():
            if st == ("absent", None) and loaded[i][0] != "absent":
                state[i] = loaded[i] if i in derived else ("not_applicable", None)
    else:
        state = loaded
    tree.load([strip_symbols(t, all_names) for t in texts])
    bare = catalogue.evaluate_all(cat, tree.get(wanted))
    default = dict(bare)
    if any(loaded[i] != bare[i] for i in loaded):
        # at least one item is away from the default, so each applicable item gets its own exact default
        for it in cat["items"]:
            iid = it["id"]
            if loaded[iid][1] is None and bare[iid][1] is None:
                continue
            tree.load([strip_symbols(t, item_names[iid]) for t in texts])
            default[iid] = catalogue.evaluate_all(cat, tree.get(wanted))[iid]
    items = {}
    for iid in loaded:
        st, safe = state[iid]
        dst, dsafe = default[iid]
        items[iid] = [st, safe, dst, dsafe, departure(safe, dsafe) if loaded[iid] == state[iid] else None]
    differ = {i: loaded[i][0] for i in loaded if loaded[i] != state[i]}
    return items, differ, first.get("BT_ENABLED", ("n", False))[0] == "y"


def decide(p, census, releases, repos):
    """Stratum, target and release line of one project (part B, section 4). Returns the record and the blobs to load."""
    d = p["dir"]
    prefix = d + "/" if d else ""
    cfg = {path[len(prefix):]: sha for path, sha, _kind in p["config_files"]}
    other = {path[len(prefix):]: (sha, kind) for path, sha, kind in p["other_files"] if "/" not in path[len(prefix):]}
    rec = {"repo": p["repo"], "owner": p["owner"], "dir": d, "class": p["class"], "copies": p["copies"], "n_kconfig_files": p["n_kconfig_files"]}

    full_sha, full_values, header = None, None, ""
    if "sdkconfig" in cfg:
        text = read_blob(census, cfg["sdkconfig"])
        if text is not None:
            values, header = kcfg.parse_text(text)
            if HEADER_FULL.search(header) or len(values) >= FULL_MIN_LINES:
                full_sha, full_values = cfg["sdkconfig"], values

    sets = {}
    if "CMakeLists.txt" in other:
        for name, value in FACTS.get(other["CMakeLists.txt"][0], {}).get("sets", []):
            sets.setdefault(name, value)
    named = fragment_names(sets["SDKCONFIG_DEFAULTS"]) if "SDKCONFIG_DEFAULTS" in sets else ["sdkconfig.defaults"]
    frag_values = {}
    for name in named:
        t = read_blob(census, cfg[name]) if name in cfg else None
        if t is not None:
            frag_values.update(kcfg.parse_text(t)[0])

    target, target_rule = None, None
    for rule, value in (("full_file", (full_values or {}).get("IDF_TARGET")), ("fragment", frag_values.get("IDF_TARGET")),
                        ("build_file", sets.get("IDF_TARGET"))):
        name = clean_target(value)
        if name:
            target, target_rule = name, rule
            break
    if target is None:
        specific = sorted({n.rsplit(".", 1)[1] for n in cfg if n.startswith("sdkconfig.defaults.") and n.rsplit(".", 1)[1] in releases.all_targets})
        target, target_rule = (specific[0], "target_fragment") if len(specific) == 1 else ("esp32", "framework_default")

    # Like the framework's build, each named file that exists is followed by <name>.<target> when that file exists.
    # The build lists a defaults file only if it exists and looks for a target file only next to a listed file
    # (tools/cmake/project.cmake and tools/cmake/kconfig.cmake, read in eleven releases from v3.3.6 to v6.1.1), so a
    # target file whose base file is missing is not read. The rule frozen before the analysis read it. Corrected on
    # 2026-12-02 (method part B change log). EFFECTIVE_FROZEN_TARGET_FILES=1 runs the frozen rule again. A named file
    # exists when the repository holds its path, also when it holds no configuration line and so has no stored content.
    frozen_target_files = os.environ.get("EFFECTIVE_FROZEN_TARGET_FILES") == "1"
    read_names = [c for name in named if frozen_target_files or name in cfg for c in (name, f"{name}.{target}")]
    frag_shas = [cfg[c] for c in read_names if c in cfg and read_blob(census, cfg[c]) is not None]
    without_base = sorted(f"{name}.{target}" for name in named if name not in cfg and f"{name}.{target}" in cfg
                          and read_blob(census, cfg[f"{name}.{target}"]) is not None)
    # part B section 5: a setting is explicit when a fragment writes it, also a fragment for the chip target
    # (until 2026-11-30 only the named files were read here, found by the independent review)
    written = set()
    for sha in frag_shas:
        written |= set(kcfg.parse_text(read_blob(census, sha))[0])
    stratum = "full" if full_sha else "fragments" if frag_shas else "none"
    used = {"sdkconfig", *named, *read_names}
    rec.update({"stratum": stratum, "target": target, "target_rule": target_rule, "n_fragments": len(frag_shas),
                "n_sdkconfig_files_not_used": sum(1 for n in cfg if "/" not in n and n.startswith("sdkconfig") and n not in used),
                "sdkconfig_files_not_used": sorted(n for n in cfg if "/" not in n and n.startswith("sdkconfig") and n not in used),
                "has_both": bool(full_sha) and bool(frag_shas)})
    if without_base:
        rec["target_files_without_base"] = without_base   # held by the project, read by the frozen rule only

    foreign = None
    if target not in releases.all_targets:
        foreign = "target_not_esp_idf"
    elif full_sha and "Project Configuration" in header and "ESP-IDF" not in header:
        foreign = "header_names_other_framework"
    elif any(k.startswith("ESP8266") for k in [*(full_values or {}), *frag_values]):
        foreign = "esp8266_symbol"

    line, line_rule = None, None
    if not foreign:
        # stated evidence of the release a project builds with: a lock file, else a workflow file. Used for the line of
        # projects without a full file, and kept for full files to validate the fingerprint on old files (part B 9).
        lock = read_blob(census, other["dependencies.lock"][0]) if "dependencies.lock" in other else None
        m_lock = lock_idf_version(lock) if lock else None
        named_versions = [VERSION.search(i.split(":", 1)[1]) for i in repos[p["repo"]].get("ci_images", []) if "idf" in i.lower() and ":" in i]
        named_versions = [(int(v.group(1)), int(v.group(2))) for v in named_versions if v]
        if m_lock:
            rec["stated_line"], rec["stated_rule"] = releases.nearest_line(*m_lock), "lock_file"
        elif named_versions:
            rec["stated_line"], rec["stated_rule"] = releases.nearest_line(*max(named_versions)), "workflow_file"   # several named: the newest
        if stratum == "full":
            m = HEADER_VERSION.search(header)
            fp_line, share, _shares = releases.fingerprint(set(full_values), target)
            rec["fingerprint_line"], rec["fingerprint_share"] = fp_line, round(share, 4)
            line, line_rule = (releases.nearest_line(int(m.group(1)), int(m.group(2))), "header") if m else (fp_line, "fingerprint")
            if share < FOREIGN_SHARE:
                foreign = "symbols_not_esp_idf"
            iv = VERSION.match(full_values.get("IDF_INIT_VERSION", ""))
            rec["first_line"] = releases.nearest_line(int(iv.group(1)), int(iv.group(2))) if iv else None
        elif rec.get("stated_line"):
            line, line_rule = rec["stated_line"], rec["stated_rule"]
        else:
            line, line_rule = releases.by_date(repos[p["repo"]]["commit_date"]), "commit_date"
    shift = int(os.environ.get("EFFECTIVE_LINE_SHIFT", "0"))
    if not foreign and line is not None and shift and stratum != "full":
        # sensitivity analysis (part B, section 10): one release line older for the strata without a full file
        i = releases.lines.index(line)
        line = releases.lines[max(0, i - shift)]
    if not foreign and line is not None:
        usable = releases.line_for_target(line, target)
        if usable != line:
            rec["line_moved_for_target"] = line
            line = usable
    rec.update({"foreign": foreign, "line": line, "line_rule": line_rule})
    return rec, {"full": full_sha, "fragments": frag_shas, "explicit": sorted(written)}


def main():
    if os.geteuid() == 0:
        sys.exit("refusing to run as root. Use scripts/as_census.sh")
    census, adir, history, baselines, cat_path, renames_path = sys.argv[1:7]
    releases = Releases(history, baselines, os.path.join(adir, "release_dates.json"), renames_path)
    repos = {}
    with open(os.path.join(adir, "repos.jsonl")) as f:
        for line in f:
            r = json.loads(line)
            repos[r["repo"]] = r
    counts = collections.Counter()
    for k in ("foreign_target_not_esp_idf", "foreign_esp8266_symbol", "foreign_header_names_other_framework", "foreign_symbols_not_esp_idf",
              "resolver_errors", "evaluated_full", "evaluated_fragments", "evaluated_none"):
        counts[k] += 0
    limit = int(os.environ.get("EFFECTIVE_LIMIT", "0"))
    plans = []
    with open(os.path.join(adir, "projects.jsonl")) as f:
        for raw in f:
            p = json.loads(raw)
            if p["framework"] != "esp" or p["status"] != "included":
                continue
            if limit and len(plans) >= limit:
                break
            plans.append(decide(p, census, releases, repos))
    counts["projects"] = len(plans)
    # Projects are evaluated grouped by release line, one worker process per line. A worker holds one
    # Kconfig tree at a time and ends when its line is done, which keeps memory bounded.
    groups = collections.defaultdict(list)
    for rec, plan in plans:
        groups[rec["line"] or ""].append((rec, plan))
    del plans
    jobs = [(line, sorted(g, key=lambda rp: (rp[0]["target"], rp[0]["repo"], rp[0]["dir"])), census, adir, history, cat_path, renames_path, baselines)
            for line, g in sorted(groups.items())]
    workers = int(os.environ.get("EFFECTIVE_WORKERS", "2"))
    with multiprocessing.get_context("fork").Pool(processes=workers, maxtasksperchild=1) as pool:
        results = pool.map(evaluate_line, jobs, chunksize=1)
    suffix = os.environ.get("EFFECTIVE_SUFFIX", "")
    with open(os.path.join(adir, f"esp_items{suffix}.jsonl"), "w") as out:
        for part, part_counts in results:
            counts.update(part_counts)
            with open(part) as f:
                shutil.copyfileobj(f, out)
            os.remove(part)
    summary = dict(sorted(counts.items()))
    # what this run read and which code produced it, so that stage 3 can refuse outputs of different runs (review 2, C2)
    summary["inputs"] = {"code_sha256": sha256_of(*(os.path.join(os.path.dirname(os.path.abspath(__file__)), n)
                                                    for n in ("effective.py", "idfconf.py"))),
                         "projects_sha256": sha256_of(os.path.join(adir, "projects.jsonl")),
                         "repos_sha256": sha256_of(os.path.join(adir, "repos.jsonl"))}
    with open(os.path.join(adir, f"stage2{suffix}.json"), "w") as f:
        json.dump(summary, f, indent=1)
    print(json.dumps(summary))


def sha256_of(*paths):
    h = hashlib.sha256()
    for path in paths:
        with open(path, "rb") as f:
            for block in iter(lambda f=f: f.read(1 << 20), b""):
                h.update(block)
    return h.hexdigest()


def evaluate_line(job):
    """Worker: evaluate all projects of one release line. Returns the part file and its counts."""
    line, plans, census, adir, history, cat_path, renames_path, baselines = job
    cat = catalogue.load(cat_path)
    releases = Releases(history, baselines, os.path.join(adir, "release_dates.json"), renames_path)
    item_names = {it["id"]: item_symbols(cat, it, releases) for it in cat["items"]}
    all_names = set().union(*item_names.values())
    counts = collections.Counter()
    part = os.path.join(adir, f"esp_items{os.environ.get('EFFECTIVE_SUFFIX', '')}.part-{line or 'none'}.jsonl")
    tree, tree_key = None, None
    with open(part, "w") as out:
        for rec, plan in plans:
            if rec["foreign"] or rec["line"] is None:
                counts["foreign_" + (rec["foreign"] or "no_line")] += 1
                out.write(json.dumps(rec) + "\n")
                continue
            key = (rec["line"], rec["target"])
            try:
                if key != tree_key:
                    if tree is not None:
                        tree.close()
                    tree, tree_key = idfconf.Tree(os.path.join(history, releases.tag[key[0]]), key[1], idfconf.version_of(releases.tag[key[0]])), key
                full_text = read_blob(census, plan["full"]) if plan["full"] else None
                fragments = [read_blob(census, s) for s in plan["fragments"]]
                texts = [full_text] if full_text is not None else fragments
                full_values = drop_mirrors(kcfg.parse_text(full_text)[0], releases) if full_text is not None else None
                items, differ, bt = evaluate_project(cat, tree, texts, full_values, item_names, all_names)
                rec.update({"items": items, "bt_enabled": bt})
                if differ:
                    rec["file_and_tree_differ"] = differ
                if rec["stratum"] == "fragments":
                    written = set(plan["explicit"])
                    rec["explicit"] = sorted(iid for iid, names in item_names.items() if names & written)
                if rec["has_both"]:
                    # round trip check: what the fragments alone resolve to, next to the committed full file
                    tree.load(fragments)
                    from_fragments = catalogue.evaluate_all(cat, tree.get(sorted(all_names)))
                    # part B section 9: agreement on applicable items, so an item counts only when it applies on both sides.
                    # An item that only one side defines (mostly a symbol that the release which wrote the full file did not
                    # have yet) is counted apart and not compared.
                    compared = [i for i in items if items[i][1] is not None and from_fragments[i][1] is not None]
                    rec["round_trip_one_sided"] = sum(1 for i in items if (items[i][1] is None) != (from_fragments[i][1] is None))
                    rec["round_trip_compared"] = len(compared)
                    rec["round_trip_differ"] = {i: [from_fragments[i][0], items[i][0]] for i in compared if from_fragments[i][0] != items[i][0]}
            except Exception as e:  # noqa: BLE001  a project that the library cannot load is recorded with the reason
                rec["error"] = f"{type(e).__name__}: {str(e)[:160]}"
                counts["resolver_errors"] += 1
                tree_key = None
                out.write(json.dumps(rec) + "\n")
                continue
            counts["evaluated_" + rec["stratum"]] += 1
            counts["line_rule_" + rec["line_rule"]] += 1
            out.write(json.dumps(rec) + "\n")
    if tree is not None:
        tree.close()
    print(f"line {line or 'none'}: {len(plans)} projects done", flush=True)
    return part, dict(counts)


FACTS = {}


def load_facts(census):
    with open(os.path.join(census, "facts.jsonl")) as f:
        for line in f:
            try:
                d = json.loads(line)
            except ValueError:
                continue
            if d.get("k") == "cmake" and d.get("sets"):
                FACTS[d["sha"]] = d


if __name__ == "__main__":
    load_facts(sys.argv[1])
    main()
