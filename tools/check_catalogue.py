"""Check the option catalogue against the scanned framework releases.

usage: check_catalogue.py <catalogue.json> <symbols_dir> <prefix> <out_resolved.json> [renames.json]

For every catalogue item the check proves, from the Kconfig scans of the
official releases, that
  * every symbol exists in at least one release (rule: check before use)
  * the quoted evidence text really is in the prompt or help text of the
    named symbol in at least one release
With a rename table it also proves that the official renames agree with the
catalogue: an old name whose new name belongs to an item becomes a derived
alias of that item, and a rename that links two different items, or leads out
of the catalogue, must be listed in the catalogue under rename_exceptions.
It writes a resolved copy that adds, per symbol, the first and last release
line where it exists and the raw default lines of each release. Exit code 1
on any failure.
"""
import glob
import json
import os
import re
import sys


def version_key(tag):
    return [int(x) for x in re.findall(r"\d+", tag)]


def norm(text):
    return re.sub(r"\s+", " ", text).strip()


def main():
    cat_path, sym_dir, prefix, out_path = sys.argv[1:5]
    with open(cat_path) as f:
        cat = json.load(f)
    tables = {}
    for p in glob.glob(os.path.join(sym_dir, f"{prefix}-v*.symbols.jsonl")):
        tag = os.path.basename(p)[len(prefix) + 1: -len(".symbols.jsonl")]
        t = {}
        with open(p) as f:
            for line in f:
                s = json.loads(line)
                t.setdefault(s["name"], []).append(s)
        tables[tag] = t
    order = sorted(tables, key=version_key)
    bad = 0
    for it in cat["items"]:
        syms = list(it.get("symbols", []))
        for members in it.get("levels", {}).values():
            syms.extend(members)
        syms.extend(it.get("bool_alias", {}))
        if not set(it.get("rule", "").split(",")) <= {"A", "B", "C", "T2"} or not it.get("rule"):
            print(f"FAIL {it['id']}: unknown rule {it.get('rule')!r}")
            bad += 1
        if (it["tier"] == 2) != (it.get("rule") == "T2") or (it["tier"] == 2 and not it.get("mirrors")):
            print(f"FAIL {it['id']}: tier and rule do not agree, or a tier 2 item names no mirrored entry")
            bad += 1
        if it["kind"] == "choice" and not set(it["secure_levels"]) < set(it["levels"]):
            print(f"FAIL {it['id']}: secure levels must be a proper subset of the levels")
            bad += 1
        ranges = {}
        for s in syms:
            present = [t for t in order if s in tables[t]]
            if not present:
                print(f"FAIL {it['id']}: symbol {s} not found in any release")
                bad += 1
                continue
            ranges[s] = {"first": present[0], "last": present[-1], "n_releases": len(present),
                         "defaults": {t: sorted({d for e in tables[t][s] for d in e["defaults"]})[:6] for t in present}}
        for parent in it.get("choice", []):
            if not any(parent in tables[t] and any(e["kind"] == "choice" for e in tables[t][parent]) for t in order):
                print(f"FAIL {it['id']}: {parent} is not a choice in any release")
                bad += 1
        ev = it["evidence"]
        found = [t for t in order if ev["symbol"] in tables[t]
                 and any(norm(ev["text"]) in norm((e["prompt"] or "") + " " + e["help"]) for e in tables[t][ev["symbol"]])]
        if not found:
            print(f"FAIL {it['id']}: evidence text not found for {ev['symbol']}: {ev['text'][:60]!r}")
            bad += 1
        else:
            it["evidence"]["releases"] = [found[0], found[-1]]
        it["symbol_ranges"] = ranges
    ids = [it["id"] for it in cat["items"]]
    if len(ids) != len(set(ids)):
        print("FAIL duplicate item ids")
        bad += 1
    owner = {}
    for it in cat["items"]:
        for s in it["symbol_ranges"]:
            if s in owner:
                print(f"FAIL symbol {s} is used by both {owner[s]} and {it['id']}")
                bad += 1
            owner[s] = it["id"]
    if len(sys.argv) > 5:
        with open(sys.argv[5]) as f:
            renames = json.load(f)
        allowed = {(a, b) for a, b, _why in cat.get("rename_exceptions", [])}
        derived = {}
        for old, targets in sorted(renames.items()):
            for new, inverted, _first, _last in targets:
                a, b = owner.get(old), owner.get(new)
                if a is None and b is not None:
                    if inverted:
                        print(f"FAIL inverted rename {old} to {new} touches item {b} and needs explicit handling")
                        bad += 1
                    if old in derived and derived[old][0] != b and (old, new) not in allowed:
                        print(f"FAIL old name {old} is renamed into two items, {derived[old][0]} and {b}")
                        bad += 1
                    derived.setdefault(old, [b, []])[1].append(new)
                elif a is not None and a != b and (old, new) not in allowed:
                    print(f"FAIL rename {old} to {new} links item {a} with {b or 'no item'} and is not listed as an exception")
                    bad += 1
        cat["derived_aliases"] = derived
        print(f"derived aliases from rename tables {len(derived)}")
    cat["releases_scanned"] = order
    with open(out_path, "w") as f:
        json.dump(cat, f, indent=1)
    n_sym = sum(len(it["symbol_ranges"]) for it in cat["items"])
    print(f"catalogue items {len(cat['items'])}, symbols {n_sym}, releases scanned {len(order)}, failures {bad}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
