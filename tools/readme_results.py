#!/usr/bin/env python3
"""Headline results table of the README, written from the paper's numbers (paper/numbers.tex).

Every value in the table is a number the paper prints, taken from the file that tools/paper_numbers.py
generates from the analysis output, so the README traces to the same verification log entry as the paper
(rule 5.4). The table sits between two markers in README.md.

usage: readme_results.py write README.md paper/numbers.tex
       readme_results.py check README.md paper/numbers.tex   (exit 1 if the README differs)
"""
import re
import sys

START, END = "<!-- results:start -->", "<!-- results:end -->"
# (label, template). {key} is a value of numbers.tex, {key%} the same value followed by a percent sign.
ROWS = [
    ("Repositories collected (public GitHub, non-fork)", "{flow.repositoriesrecorded}"),
    ("ESP-IDF projects evaluated", "{pop.projects} in {pop.repositories} repositories of {pop.owners} owners"),
    ("Catalogue of ESP-IDF security options", "{cat.catalogueitems} items from the official text of {cat.releases} release lines"),
    ("Median share of projects at the framework default (H1)", "{h1.median2%} (95% interval {h1.lo2} to {h1.hi2}) across {h1.items} tier 1 options"),
    ("Hardware secure boot enabled", "{B1.safe2%} (95% interval {B1.safe2.lo} to {B1.safe2.hi})"),
    ("Flash encryption enabled", "{S1.safe2%} (95% interval {S1.safe2.lo} to {S1.safe2.hi})"),
    ("Compiler stack protector enabled", "{M1.safe%} (95% interval {M1.safe.lo} to {M1.safe.hi})"),
    ("Provisioning without security off, last line with the old default and first line with the new one (H3)",
     "{h3.N8.allstrata.before%} and {h3.N8.allstrata.after%}"),
    ("Zephyr applications compared with Zephyr's hardening database", "{z.applications} in {z.repositories} repositories"),
    ("Coverage of the first frame, design weighted (ESP-IDF, Zephyr)", "{cov.dw.esp.share%} and {cov.dw.zephyr.share%}"),
]


def load(numbers_path):
    """Values of numbers.tex as plain text: thousands separators and minus signs written for Markdown."""
    out = {}
    with open(numbers_path, encoding="utf-8") as f:
        for line in f:
            m = re.match(r"\\expandafter\\def\\csname num@(.+?)\\endcsname\{(.*)\}\s*$", line)
            if m:
                out[m.group(1)] = m.group(2).replace("{,}", ",").replace("$-$", "-")
    return out


def table(nums):
    def fill(template):
        def sub(m):
            key, pct = m.group(1), m.group(2) == "%"
            if key not in nums:
                sys.exit(f"readme_results: {key} is not in numbers.tex")
            return nums[key] + ("%" if pct else "")
        return re.sub(r"\{([A-Za-z0-9.]+?)(%?)\}", sub, template)
    lines = ["| Measure | Value |", "| --- | --- |"]
    lines += [f"| {label} | {fill(t)} |" for label, t in ROWS]
    lines.append("")
    # the weights as the paper defines them (second revision round, 2026-12-01): "counts once" was a shorthand
    lines.append("Shares weight each project by one over the number of included projects of its repository, so every repository has a "
                 "total weight of one in the population and of at most one among the projects to which an item applies. Intervals are 95% "
                 "bootstrap intervals over owners, and a share whose event fewer than five owners have or lack carries no interval "
                 "(`results/numbers.json` keeps the exact interval of the share of owners there, see below). Every value is generated "
                 "from the analysis output, and the paper gives the method, the tests and the limits.")
    return "\n".join(lines)


def main():
    mode, readme, numbers = sys.argv[1:4]
    with open(readme, encoding="utf-8") as f:
        text = f.read()
    if text.count(START) != 1 or text.count(END) != 1:
        sys.exit("readme_results: the README needs exactly one pair of result markers")
    head, rest = text.split(START, 1)
    _old, tail = rest.split(END, 1)
    new = head + START + "\n" + table(load(numbers)) + "\n" + END + tail
    if mode == "write":
        with open(readme, "w", encoding="utf-8") as f:
            f.write(new)
        print("README results table written")
    elif mode == "check":
        if new != text:
            print("README results table differs from paper/numbers.tex. Run: tools/readme_results.py write README.md paper/numbers.tex")
            sys.exit(1)
        print("README results table matches paper/numbers.tex")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
