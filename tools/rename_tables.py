"""Collect the official symbol rename tables of every scanned ESP-IDF release.

usage: rename_tables.py <history_dir> <out.json>

ESP-IDF keeps files named sdkconfig.rename. Each line maps an old symbol name
to its new name. A new name that starts with an exclamation mark means the
value is inverted. The output maps each old name to a list of
[new name, inverted, first release, last release].
"""
import glob
import json
import os
import re
import sys

LINE = re.compile(r"^CONFIG_([A-Za-z0-9_]+)\s+(!?)CONFIG_([A-Za-z0-9_]+)")


def version_key(tag):
    return [int(x) for x in re.findall(r"\d+", tag)]


def main():
    hist, out_path = sys.argv[1:3]
    seen = {}
    n_files = 0
    for tag_dir in sorted(glob.glob(os.path.join(hist, "v*")), key=lambda p: version_key(os.path.basename(p))):
        if not os.path.isdir(tag_dir):
            continue
        tag = os.path.basename(tag_dir)
        for f in glob.glob(os.path.join(tag_dir, "**", "sdkconfig.rename*"), recursive=True):
            n_files += 1
            with open(f, encoding="utf-8", errors="replace") as fh:
                for raw in fh:
                    m = LINE.match(raw.split("#")[0].strip())
                    if m:
                        key = (m.group(1), m.group(3), bool(m.group(2)))
                        first = seen.get(key, (tag, tag))[0]
                        seen[key] = (first, tag)
    table = {}
    for (old, new, inv), (first, last) in sorted(seen.items()):
        table.setdefault(old, []).append([new, inv, first, last])
    with open(out_path, "w") as f:
        json.dump(table, f, indent=1, sort_keys=True)
    print(f"rename files {n_files}, old names {len(table)}, pairs {len(seen)}, written to {out_path}")


if __name__ == "__main__":
    main()
