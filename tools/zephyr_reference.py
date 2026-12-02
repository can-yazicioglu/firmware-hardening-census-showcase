"""Build the Zephyr reference list from the project's own hardening database.

usage: zephyr_reference.py <history_dir> <yaml_dir> <symbols_dir> <out.json>

Nothing in the output is chosen by hand. The rules are the entries of the
hardening database of the newest scanned release (the hardening.yaml files).
For each rule the tool adds the releases in which the symbol exists and the
releases in which the older database (scripts/kconfig/hardened.csv) listed it.
It also lists the symbols that select the NOT_SECURE marker, and the lines of
the older database that its own reader skipped because they hold no comma.

The rationale texts stay in the Zephyr tree. Only names, values, profiles,
source files and reference identifiers are copied.
"""
import csv
import glob
import json
import os
import re
import sys

import yaml


def version_key(tag):
    return [int(x) for x in re.findall(r"\d+", tag)]


def main():
    hist, yaml_dir, sym_dir, out_path = sys.argv[1:5]
    tags = sorted((os.path.basename(p) for p in glob.glob(os.path.join(hist, "v*")) if os.path.isdir(p)), key=version_key)

    # symbol presence and NOT_SECURE markers per release, from the Kconfig scans
    present, markers = {}, {}
    for t in tags:
        with open(os.path.join(sym_dir, f"zephyr-{t}.symbols.jsonl")) as f:
            for line in f:
                s = json.loads(line)
                present.setdefault(s["name"], []).append(t)
                if "NOT_SECURE" in s.get("selects", []):
                    markers.setdefault(s["name"], []).append(t)

    # the older database, release by release
    csv_seen, skipped = {}, {}
    csv_tags = []
    for t in tags:
        p = os.path.join(hist, t, "scripts", "kconfig", "hardened.csv")
        if not os.path.exists(p):
            continue
        csv_tags.append(t)
        with open(p, newline="") as f:
            for row in csv.reader(f):
                if len(row) > 1:
                    csv_seen.setdefault(row[0].strip(), {})[t] = row[1].strip()
                elif row and row[0].strip() and not row[0].lstrip().startswith("#"):
                    skipped.setdefault(row[0].strip(), []).append(t)

    # the current database
    yaml_tag = max((os.path.basename(p) for p in glob.glob(os.path.join(yaml_dir, "v*")) if os.path.isdir(p)), key=version_key)
    base = os.path.join(yaml_dir, yaml_tag)
    with open(os.path.join(base, ".done")) as f:
        commit = f.read().strip()
    profiles, rules = {}, []
    for path in sorted(glob.glob(os.path.join(base, "**", "hardening.yaml"), recursive=True)):
        rel = os.path.relpath(path, base)
        with open(path) as f:
            doc = yaml.safe_load(f) or {}
        for name, p in (doc.get("profiles") or {}).items():
            profiles[name] = {"extends": p.get("extends"), "source": rel}
        for name, r in (doc.get("rules") or {}).items():
            rec = {"min": r["min"]} if "min" in r else str(r["value"])
            in_csv = csv_seen.get(name, {})
            rules.append({
                "symbol": name,
                "recommended": rec,
                "profile": "strict" if "strict" in (r.get("profiles") or []) else "base",
                "source": rel,
                "references": r.get("references") or [],
                "symbol_first": present.get(name, [None])[0],
                "symbol_last": present.get(name, [None])[-1],
                "csv_first": min(in_csv, key=version_key) if in_csv else None,
                "csv_last": max(in_csv, key=version_key) if in_csv else None,
                "csv_values": sorted(set(in_csv.values())),
            })
    names = {r["symbol"] for r in rules}
    if len(names) != len(rules):
        sys.exit("duplicate rule in the hardening database")
    missing = sorted(n for n in names if n not in present)
    out = {
        "framework": "zephyr",
        "database_release": yaml_tag,
        "database_commit": commit,
        "releases_scanned": tags,
        "csv_releases": csv_tags,
        "profiles": profiles,
        "rules": sorted(rules, key=lambda r: (r["profile"], r["symbol"])),
        "not_secure_markers": [{"symbol": s, "first": v[0], "last": v[-1]} for s, v in sorted(markers.items())],
        "csv_only_entries": [{"symbol": s, "first": min(v, key=version_key), "last": max(v, key=version_key), "values": sorted(set(v.values()))}
                             for s, v in sorted(csv_seen.items()) if s not in names],
        "csv_lines_skipped_by_reader": [{"line": s, "first": v[0], "last": v[-1]} for s, v in sorted(skipped.items())],
        "rules_without_symbol_in_scans": missing,
    }
    with open(out_path, "w") as f:
        json.dump(out, f, indent=1)
    n_base = sum(1 for r in rules if r["profile"] == "base")
    print(f"database {yaml_tag}: rules {len(rules)} (base {n_base}, strict only {len(rules) - n_base}), markers {len(markers)}, "
          f"entries only in the older database {len(out['csv_only_entries'])}, skipped lines {len(skipped)}, rules without symbol {missing}")


if __name__ == "__main__":
    main()
