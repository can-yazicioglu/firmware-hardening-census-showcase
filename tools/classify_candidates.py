"""Record the decision for every keyword candidate of the option catalogue.

usage: classify_candidates.py <candidates.tsv> <resolved_catalogue.json> <out.tsv> <summary.json>

Decisions
  included            the symbol belongs to a catalogue item
  hidden              no prompt in any release, so a project cannot set it directly
  parameter           integer, hex or string value (size, level, identifier, path)
  no_security_effect  a visible switch or choice that was read and does not meet
                      rule A, B or C of catalogue/README.md
The first three decisions are automatic. The last one is the manual decision.
"""
import csv
import json
import sys


def main():
    cand_path, cat_path, out_path, summary_path = sys.argv[1:5]
    with open(cat_path) as f:
        cat = json.load(f)
    owner = {}
    for it in cat["items"]:
        for s in list(it["symbol_ranges"]) + it.get("choice", []) + [it["evidence"]["symbol"]]:
            owner[s] = it["id"]
    counts = {"included": 0, "hidden": 0, "parameter": 0, "no_security_effect": 0}
    with open(cand_path, newline="") as f, open(out_path, "w", newline="") as g:
        w = csv.writer(g, delimiter="\t", lineterminator="\n")
        w.writerow(["symbol", "first", "last", "kind", "type", "decision", "item", "prompt"])
        seen = set()
        for r in csv.DictReader(f, delimiter="\t"):
            seen.add(r["symbol"])
            if r["symbol"] in owner:
                decision = "included"
            elif not r["prompt"]:
                decision = "hidden"
            elif r["type"] in ("int", "hex", "string"):
                decision = "parameter"
            else:
                decision = "no_security_effect"
            counts[decision] += 1
            w.writerow([r["symbol"], r["first"], r["last"], r["kind"], r["type"], decision, owner.get(r["symbol"], ""), r["prompt"]])
    outside = sorted(s for s in owner if s not in seen)
    summary = {
        "candidates": sum(counts.values()),
        "decisions": counts,
        "catalogue_items": len(cat["items"]),
        "catalogue_items_tier1": sum(1 for it in cat["items"] if it["tier"] == 1),
        "catalogue_items_tier2": sum(1 for it in cat["items"] if it["tier"] == 2),
        "catalogue_symbols": sum(len(it["symbol_ranges"]) for it in cat["items"]),
        "derived_aliases": len(cat.get("derived_aliases", {})),
        "catalogue_symbols_not_found_by_keywords": outside,
        "releases_scanned": cat["releases_scanned"],
    }
    with open(summary_path, "w") as f:
        json.dump(summary, f, indent=1)
    print(json.dumps({k: v for k, v in summary.items() if k != "releases_scanned"}))


if __name__ == "__main__":
    main()
