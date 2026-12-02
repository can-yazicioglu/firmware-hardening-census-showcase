#!/usr/bin/env python3
"""Acronym check for the manuscript.

usage: check_acronyms.py <paper_dir>

IEEE Access asks that every acronym is defined at its first use in the article,
even when the abstract already defines it, and its template asks for an abstract
without abbreviations. This script follows the \\input order of main.tex, removes
comments, math, citations, references, number macros and code, and then:

1. lists every acronym in the abstract that is not a product or algorithm name
   from the allowlist below, and
2. checks that the first use of every acronym in the body is a definition, that
   is "long form (ACR)" or "ACR (long form)".

The allowlist holds names that are not abbreviations in the sense of the rule
(product, chip, architecture and person names) and the labels the paper defines
in a list (research questions, hypotheses, catalogue item identifiers). Exit
status 1 when anything is found.
"""
import os
import re
import sys

NAMES = {
    "ESP-IDF", "ESP32", "ESP32-C3", "ESP32-C6", "ESP32-S2", "ESP32-S3", "ESP32-H2", "ESP8266", "RISC-V", "MCUboot",
    "GitHub", "CMake", "Kconfig", "IEEE", "ACM", "USENIX", "PhD", "CodeQL", "SciPy", "PlatformIO",
    "FreeRTOS", "RIOT",      # names of two operating systems (a prior study that the paper cites since 2026-12-02 covers them)
}
LABEL = re.compile(r"^(RQ[1-4]|H[1-5]|[BSMNHITZ]\d+[a-z]?)$")
ACRONYM = re.compile(r"(?<![\w-])([A-Z][A-Za-z0-9]*[A-Z][A-Za-z0-9]*(?:-[A-Z0-9]+)*|[A-Z]{2,}\d*s?|[A-Z]+-\d+|MD5|IoT)(?![\w-])")


def clean(text):
    lines = []
    for line in text.splitlines():
        lines.append(re.split(r"(?<!\\)%", line, maxsplit=1)[0])
    t = "\n".join(lines)
    t = re.sub(r"\$[^$]*\$", " ", t)
    t = re.sub(r"``[^']*''", " ", t)          # quoted labels from the menus, such as NOT SECURE
    for macro in ("cite", "ref", "label", "N", "pct", "ci", "sym", "texttt", "url", "href", "includegraphics", "input", "bibliography",
                  "bibliographystyle", "begin", "end", "documentclass", "usepackage"):
        t = re.sub(r"\\" + macro + r"(\[[^\]]*\])?\{[^}]*\}", " ", t)
    t = re.sub(r"\\[A-Za-z]+\*?", " ", t)
    return t


def main():
    paper = sys.argv[1]
    with open(os.path.join(paper, "main.tex"), encoding="utf-8") as f:
        main_tex = f.read()
    order = re.findall(r"\\input\{(sections/[^}]+)\}", main_tex)
    abstract, body = "", ""
    for name in order:
        with open(os.path.join(paper, name + ".tex"), encoding="utf-8") as f:
            text = f.read()
        if name.endswith("abstract"):
            m = re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", text, re.DOTALL)
            abstract = clean(m.group(1)) if m else ""
            k = re.search(r"\\begin\{IEEEkeywords\}.*?\\end\{IEEEkeywords\}", text, re.DOTALL)
            rest = text[k.end():] if k else ""
            body += clean(rest) + "\n"
        else:
            body += clean(text) + "\n"
    problems = []
    for m in ACRONYM.finditer(abstract):
        a = m.group(1)
        if a not in NAMES and not LABEL.match(a):
            problems.append(f"abstract uses the abbreviation {a}")
    seen = set()
    for m in ACRONYM.finditer(body):
        a = m.group(1)
        base = a[:-1] if a.endswith("s") and a[:-1].isupper() and len(a) > 2 else a
        if base in seen or base in NAMES or LABEL.match(base):
            continue
        seen.add(base)
        before = body[max(0, m.start() - 1):m.start()]
        after = body[m.end():m.end() + 2]
        if before == "(" and after.startswith(")"):
            continue                      # long form (ACR)
        if after.startswith(" ("):
            continue                      # ACR (long form)
        ctx = body[max(0, m.start() - 50):m.end() + 30].replace("\n", " ")
        problems.append(f"{base}: first use is not a definition: ...{ctx}...")
    for p in problems:
        print(p)
    print(f"{'FAIL' if problems else 'PASS'} acronyms: {len(problems)} problem(s), {len(seen)} acronyms checked in the body")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
