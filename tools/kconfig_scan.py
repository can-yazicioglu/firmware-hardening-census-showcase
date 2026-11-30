"""Scan every Kconfig file of a framework tree and list its symbols.

usage: kconfig_scan.py <tree_dir> <out_jsonl>

For each symbol the scan records name, kind, type, prompt, help text, the raw
default lines, the raw depends lines and the file. It is a text scan. It does
not evaluate dependencies. It is used to build the candidate list for the
option catalogue and to check that a symbol exists in a pinned release.
"""
import json
import os
import re
import sys

START = re.compile(r"^(\s*)(config|menuconfig|choice)\s+([A-Za-z0-9_]+)\s*$")
END = re.compile(r"^\s*(config|menuconfig|choice|endchoice|menu|endmenu|if|endif|source|rsource|osource|orsource|comment|mainmenu)\b")
TYPED = re.compile(r'^\s*(bool|tristate|string|int|hex)\b\s*(?:"((?:[^"\\]|\\.)*)")?')
PROMPT = re.compile(r'^\s*prompt\s+"((?:[^"\\]|\\.)*)"')
DEFAULT = re.compile(r"^\s*default\s+(.*)$")
DEPENDS = re.compile(r"^\s*depends on\s+(.*)$")
SELECT = re.compile(r"^\s*(select|imply)\s+(\S+)")
HELP = re.compile(r"^(\s*)(help|---help---)\s*$")


def scan_file(path, rel):
    out, cur = [], None
    with open(path, encoding="utf-8", errors="replace") as f:
        lines = f.read().splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        m = START.match(line)
        if m:
            cur = {"name": m.group(3), "kind": m.group(2), "type": None, "prompt": None, "help": "", "defaults": [], "depends": [], "selects": [], "file": rel}
            out.append(cur)
            i += 1
            continue
        if cur is not None:
            h = HELP.match(line)
            if h:
                # the help text is the following block with deeper indentation
                i += 1
                text, base = [], None
                while i < len(lines):
                    ln = lines[i]
                    if ln.strip() == "":
                        text.append("")
                        i += 1
                        continue
                    ind = len(ln) - len(ln.lstrip())
                    if base is None:
                        base = ind
                    if ind < base:
                        break
                    text.append(ln.strip())
                    i += 1
                cur["help"] = " ".join(t for t in text if t).strip()
                continue
            t = TYPED.match(line)
            if t and cur["type"] is None:
                cur["type"] = t.group(1)
                if t.group(2) is not None:
                    cur["prompt"] = t.group(2)
            p = PROMPT.match(line)
            if p:
                cur["prompt"] = p.group(1)
            d = DEFAULT.match(line)
            if d:
                cur["defaults"].append(d.group(1).strip())
            dp = DEPENDS.match(line)
            if dp:
                cur["depends"].append(dp.group(1).strip())
            s = SELECT.match(line)
            if s:
                cur["selects"].append(s.group(2))
            if END.match(line) and not START.match(line):
                cur = None
        i += 1
    return out


def main():
    tree, outp = sys.argv[1], sys.argv[2]
    n = 0
    with open(outp, "w") as out:
        for root, dirs, files in os.walk(tree):
            dirs[:] = [d for d in dirs if d not in (".git", "docs", "examples", "samples", "tests", "test_apps", "doc")]
            for fn in files:
                if fn == "Kconfig" or fn.startswith("Kconfig."):
                    full = os.path.join(root, fn)
                    for sym in scan_file(full, os.path.relpath(full, tree)):
                        out.write(json.dumps(sym) + "\n")
                        n += 1
    print(f"symbols written: {n}")


if __name__ == "__main__":
    main()
