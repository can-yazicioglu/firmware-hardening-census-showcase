#!/usr/bin/env python3
"""Exploratory check, not part of the frozen method: how often projects write the options that the second rater of
the catalogue included and that, on adjudication, the catalogue should have included under rule A.

The two options are Bluetooth bonding options whose help text names an attack by an unauthenticated peer. The
catalogue was frozen before the data was analysed and is not changed. This check bounds what leaving them out can
change: it counts the collected repositories whose stored configuration files (full files and fragments) write each
option, and those that write a value other than the default that the help text states.

usage: explore_rater_items.py <census_dir> <out.json>
Refuses to run as root.
"""
import glob
import json
import os
import re
import sys

if os.geteuid() == 0:
    sys.exit("refusing to run as root. Use scripts/as_census.sh")

# symbol: default as the official help text of release 6.1.1 states it
OPTIONS = {
    "BT_BLE_SMP_REMOVE_BOND_ON_PAIR_FAIL_AS_CENTRAL": "y",   # "Enabled: historical Central behaviour and the default"
    "BT_NIMBLE_SMP_UNBOND_ON_KEY_MISSING": "n",              # "Default is disabled"
}
LINE = re.compile(rb"^(?:# )?CONFIG_(" + b"|".join(re.escape(s.encode()) for s in OPTIONS) + rb")(?:=(\w+)| is not set)", re.MULTILINE)


def main():
    census, out_path = sys.argv[1:3]
    values = {}       # blob -> [(symbol, value)]
    for path in glob.glob(os.path.join(census, "blobs", "*", "*")):
        if path.endswith(".tmp"):
            continue
        with open(path, "rb") as f:
            data = f.read()
        hits = [(m.group(1).decode(), (m.group(2) or b"n").decode()) for m in LINE.finditer(data)]
        if hits:
            values[os.path.basename(path)] = hits
    writing = {s: set() for s in OPTIONS}
    departing = {s: set() for s in OPTIONS}
    for path in sorted(glob.glob(os.path.join(census, "repos", "*.jsonl"))):
        with open(path) as f:
            for line in f:
                rec = json.loads(line)
                if not rec.get("ok"):
                    continue
                for _p, sha, _kind in rec.get("files", []):
                    for sym, val in values.get(sha, []):
                        writing[sym].add(rec["repo"])
                        if val != OPTIONS[sym]:
                            departing[sym].add(rec["repo"])
    out = {"note": "Exploratory, added 2026-11-30 after the second rater's sheet was compared. Not part of the frozen method.",
           "options": {s: {"default": OPTIONS[s], "repositories_writing": len(writing[s]), "repositories_departing": len(departing[s])} for s in OPTIONS},
           "repositories_writing_either": len(set().union(*writing.values())),
           "repositories_departing_either": len(set().union(*departing.values()))}
    with open(out_path, "w") as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out))


if __name__ == "__main__":
    main()
