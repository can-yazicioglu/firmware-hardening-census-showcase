"""List the configuration symbols whose official text may state a security consequence.

usage: kconfig_candidates.py <symbols_dir> <prefix> <out.tsv> [--skip-path REGEX]

Reads the per release symbol scans written by kconfig_scan.py and keeps every
symbol whose name, prompt or help text matches the keyword pattern below in at
least one release. The output is the candidate list that is then classified by
hand (see catalogue/README.md). The pattern is deliberately wide. It decides
only what a person has to read, never what is included.
"""
import glob
import json
import os
import re
import sys

KEYWORDS = re.compile(
    r"secur|attack|vulnerab|exploit|malicious|untrusted|tamper|harden|mitigat|"
    r"encrypt|decrypt|authentic|signature|signed app|signed image|unsigned|verif|certificate|"
    r"rollback|downgrade|privilege|isolat|permission violation|memory protection|"
    r"stack smash|stack protect|canar|overflow|guard|watchpoint|"
    r"side.channel|fault injection|glitch|power analysis|constant.time|"
    r"not recommended|not be used in production|production|testing purposes|test only|only test|"
    r"only for testing|for testing only|weak|legacy|obsolete|broken|"
    r"password|passkey|credential|secret|entropy|random number|"
    r"jtag|download mode|rom console|gdbstub|gdb stub|core ?dump|"
    r"read protect|write protect|efuse|integrity|confidential|sanitiz|"
    r"plain ?text|unencrypted|http(?!s)|bounds check|fortify",
    re.IGNORECASE,
)


def version_key(tag):
    return [int(x) for x in re.findall(r"\d+", tag)]


def main():
    sym_dir, prefix, out_path = sys.argv[1:4]
    skip = re.compile(sys.argv[5]) if len(sys.argv) > 5 and sys.argv[4] == "--skip-path" else None
    rows = {}
    n_all = set()
    for p in sorted(glob.glob(os.path.join(sym_dir, f"{prefix}-v*.symbols.jsonl")), key=lambda x: version_key(os.path.basename(x))):
        tag = os.path.basename(p)[len(prefix) + 1: -len(".symbols.jsonl")]
        with open(p) as f:
            for line in f:
                s = json.loads(line)
                if skip and skip.search(s["file"]):
                    continue
                n_all.add(s["name"])
                text = f"{s['name']} {s['prompt'] or ''} {s['help']}"
                m = KEYWORDS.search(text)
                if not m:
                    continue
                r = rows.setdefault(s["name"], {"first": tag, "last": tag, "kind": s["kind"], "type": s["type"], "prompt": "", "help": "", "kw": set()})
                r["last"] = tag
                r["kw"].add(m.group(0).lower())
                r["prompt"] = s["prompt"] or r["prompt"]
                r["help"] = s["help"] or r["help"]
    with open(out_path, "w") as f:
        f.write("symbol\tfirst\tlast\tkind\ttype\tkeyword\tprompt\thelp\n")
        for name in sorted(rows):
            r = rows[name]
            clean = [re.sub(r"\s+", " ", r[k]).strip() for k in ("prompt", "help")]
            f.write(f"{name}\t{r['first']}\t{r['last']}\t{r['kind']}\t{r['type']}\t{','.join(sorted(r['kw']))}\t{clean[0]}\t{clean[1][:400]}\n")
    print(f"distinct symbols {len(n_all)}, candidates {len(rows)}, written to {out_path}")


if __name__ == "__main__":
    main()
