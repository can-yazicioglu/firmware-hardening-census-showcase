#!/usr/bin/env python3
"""A second rater for the ESP-IDF catalogue: draw a blind sample, and later compare it.

usage: catalogue_second_rater.py draw <candidates.tsv> <symbols_dir> <out_dir>
       catalogue_second_rater.py compare <out_dir> <candidates.tsv>

draw: a seeded random sample (seed 20261129) of 40 candidates that the catalogue
includes and 40 that it rejected as having no security effect, in random order.
It writes
  sheet.csv  what the second rater sees: symbol, the release lines where it
             exists, its prompt and help text from the newest release that
             defines it, and an empty column "decision". The first decision is
             not shown.
  key.csv    the catalogue's decision for the same rows.
compare: reads the filled sheet and the key and prints the agreement per first
decision, the agreement weighted to all candidates (the sample takes the same
number from each decision, so its plain agreement over-represents the included
candidates), and Cohen's kappa of the sample.

How to fill the sheet: read the prompt and help text (and, where needed, the
official security guide of the release) and write
  include  the official text states a security effect (rule A), marks the
           setting as insecure, test only or not for production, or files it
           under a menu of potentially insecure options (rule B), or the
           official security guide names it as the switch, mode, lock or bypass
           of a platform security feature (rule C)
  exclude  none of the three rules holds
Hidden symbols and parameters are not in the sample, because their decision
follows from the type of the symbol. Blank cells are not counted.
"""
import collections
import csv
import glob
import json
import os
import random
import sys

SEED = 20261129
N_EACH = 40


def newest_text(symbols_dir):
    """symbol -> (prompt, help) from the newest release that defines it."""
    files = sorted(glob.glob(os.path.join(symbols_dir, "esp-idf-v*.symbols.jsonl")),
                   key=lambda p: [int(x) for x in os.path.basename(p)[len("esp-idf-v"):-len(".symbols.jsonl")].split(".")])
    out = {}
    for path in files:
        with open(path) as f:
            for line in f:
                s = json.loads(line)
                if s.get("prompt") or s.get("help"):
                    out[s["name"]] = (s.get("prompt") or "", " ".join((s.get("help") or "").split()))
    return out


def draw(cand_path, symbols_dir, out_dir):
    with open(cand_path, newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    text = newest_text(symbols_dir)
    rng = random.Random(SEED)
    inc = sorted((r for r in rows if r["decision"] == "included"), key=lambda r: r["symbol"])
    exc = sorted((r for r in rows if r["decision"] == "no_security_effect"), key=lambda r: r["symbol"])
    sample = rng.sample(inc, min(N_EACH, len(inc))) + rng.sample(exc, min(N_EACH, len(exc)))
    rng.shuffle(sample)
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "sheet.csv"), "w", newline="") as fs, open(os.path.join(out_dir, "key.csv"), "w", newline="") as fk:
        ws, wk = csv.writer(fs), csv.writer(fk)
        ws.writerow(["row", "symbol", "first_release", "last_release", "prompt", "help", "decision"])
        wk.writerow(["row", "decision"])
        for i, r in enumerate(sample, 1):
            prompt, helptext = text.get(r["symbol"], (r.get("prompt", ""), ""))
            ws.writerow([i, r["symbol"], r["first"], r["last"], prompt, helptext, ""])
            wk.writerow([i, "include" if r["decision"] == "included" else "exclude"])
    print(f"second rater sheet: {len(sample)} candidates in {out_dir}/sheet.csv")


def kappa(pairs):
    n = len(pairs)
    if not n:
        return None
    po = sum(a == b for a, b in pairs) / n
    cats = {"include", "exclude"}
    pe = sum((sum(a == c for a, _ in pairs) / n) * (sum(b == c for _, b in pairs) / n) for c in cats)
    return (po - pe) / (1 - pe) if pe < 1 else None


def compare(out_dir, cand_path):
    with open(cand_path, newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    population = {"include": sum(r["decision"] == "included" for r in rows), "exclude": sum(r["decision"] == "no_security_effect" for r in rows)}
    with open(os.path.join(out_dir, "sheet.csv"), newline="") as f:
        sheet = {r["row"]: r["decision"].strip().lower() for r in csv.DictReader(f)}
    with open(os.path.join(out_dir, "key.csv"), newline="") as f:
        key = {r["row"]: r["decision"] for r in csv.DictReader(f)}
    pairs = [(sheet[k], key[k]) for k in key if sheet.get(k) in ("include", "exclude")]
    res = {"rated": len(pairs), "agree": sum(a == b for a, b in pairs), "kappa": kappa(pairs)}
    res["agreement"] = res["agree"] / len(pairs) if pairs else None
    for first in ("include", "exclude"):
        sub = [(a, b) for a, b in pairs if b == first]
        res[f"first_{first}"] = {"rated": len(sub), "agree": sum(a == b for a, b in sub), "candidates": population[first]}
    # each decision weighted by its number of candidates, not by its share of the sample
    if all(res[f"first_{c}"]["rated"] for c in population):
        res["weighted_agreement"] = sum(population[c] * res[f"first_{c}"]["agree"] / res[f"first_{c}"]["rated"] for c in population) / sum(population.values())
    # adjudication of the disagreements (catalogue/second-rater-adjudication.tsv), written after the comparison.
    # It must name exactly the symbols on which the rater and the catalogue disagree, with the same two decisions.
    adj_path = os.path.join(os.path.dirname(os.path.abspath(cand_path)), "second-rater-adjudication.tsv")
    if os.path.exists(adj_path):
        with open(os.path.join(out_dir, "sheet.csv"), newline="") as f:
            symbol = {r["row"]: r["symbol"] for r in csv.DictReader(f)}
        actual = {(symbol[k], key[k], sheet[k]) for k in key if sheet.get(k) in ("include", "exclude") and sheet[k] != key[k]}
        with open(adj_path, newline="") as f:
            adj = list(csv.DictReader(f, delimiter="\t"))
        listed = {(a["symbol"], a["catalogue"], a["second_rater"]) for a in adj}
        if listed != actual:
            sys.exit(f"adjudication does not match the disagreements: missing {sorted(actual - listed)}, extra {sorted(listed - actual)}")
        classes = collections.Counter(a["class"] for a in adj)
        res["adjudication"] = {"disagreements": len(adj), **classes}
    with open(os.path.join(out_dir, "agreement.json"), "w") as f:
        json.dump(res, f, indent=1)
    print(json.dumps(res))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "draw":
        draw(*sys.argv[2:5])
    elif len(sys.argv) > 1 and sys.argv[1] == "compare":
        compare(*sys.argv[2:4])
    else:
        sys.exit(__doc__)
