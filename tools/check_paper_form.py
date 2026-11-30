#!/usr/bin/env python3
"""Form checks of the built manuscript that the venue asks for.

usage: check_paper_form.py <paper_dir>

1. The abstract of the built PDF has 150 to 250 words (IEEE Access template).
2. There are 3 to 10 index terms, in alphabetical order (IEEE Access submission
   guidelines and template).
3. The LaTeX log has no undefined reference or citation, no missing number and
   no overfull line wider than one point.
4. Every author has a biography below the references (IEEE Access submission
   checklist, item 6).
Exit status 1 when any check fails.
"""
import os
import re
import subprocess
import sys


def main():
    paper = sys.argv[1]
    problems = []
    text = subprocess.run(["pdftotext", "-f", "1", "-l", "1", os.path.join(paper, "main.pdf"), "-"],
                          capture_output=True, text=True, check=True).stdout
    m = re.search(r"Abstract(.*?)Index Terms", text, re.DOTALL | re.IGNORECASE)
    words = len(re.sub(r"-\n", "", m.group(1)).split()) if m else 0
    if not 150 <= words <= 250:
        problems.append(f"abstract has {words} words, the template asks for 150 to 250")
    with open(os.path.join(paper, "sections", "abstract.tex"), encoding="utf-8") as f:
        src = f.read()
    k = re.search(r"\\begin\{IEEEkeywords\}(.*?)\\end\{IEEEkeywords\}", src, re.DOTALL)
    terms = [t.strip().rstrip(".") for t in k.group(1).split(",")] if k else []
    if not 3 <= len(terms) <= 10:
        problems.append(f"{len(terms)} index terms, the journal asks for 3 to 10")
    if [t.lower() for t in terms] != sorted(t.lower() for t in terms):
        problems.append(f"index terms are not in alphabetical order: {terms}")
    with open(os.path.join(paper, "main.log"), encoding="utf-8", errors="replace") as f:
        log = f.read()
    for pat, what in ((r"(Reference|Citation) `[^']+' on page \d+ undefined", "undefined reference or citation"),
                      (r"Missing number", "missing number macro")):
        if re.search(pat, log):
            problems.append(what)
    with open(os.path.join(paper, "main.tex"), encoding="utf-8") as f:
        main_tex = f.read()
    boxes = re.findall(r"Overfull \\hbox \(([\d.]+)pt too wide\) (has occurred while \\output is active|in paragraph at lines (\d+)--(\d+))", log)
    # The class of the IEEE Access template itself produces overfull boxes in its title block and page layout: its
    # own example (access.log of the package) has them with the same widths. They are not lines of our text, so
    # they are left out, and only when that example log shows the same width.
    template_log = os.path.join(paper, "template", "ACCESS_latex_template_20260513", "access.log")
    class_widths = set()
    if "{ieeeaccess}" in main_tex and os.path.exists(template_log):
        with open(template_log, encoding="utf-8", errors="replace") as f:
            pattern = r"Overfull \\hbox \(([\d.]+)pt too wide\) (?:has occurred while \\output is active|in paragraph at lines \d+--\d+)"
            class_widths = set(re.findall(pattern, f.read()))
    maketitle_lines = {str(n) for n, line in enumerate(main_tex.splitlines(), 1) if line.strip().startswith("\\maketitle")}
    wide = [float(w) for w, where, a, _b in boxes
            if not (w in class_widths and (where.startswith("has occurred") or a in maketitle_lines))]
    if any(x > 1.0 for x in wide):
        problems.append(f"overfull lines wider than 1pt: {sorted(wide, reverse=True)[:5]}")
    # authors: the names in one author block (both classes list the same authors), without notes and marks
    blocks = [re.sub(r"\\(thanks|authorrefmark|IEEEmembership)\{(?:[^{}]|\{[^{}]*\})*\}|%[^\n]*", "", b)
              for b in re.findall(r"\\author\{((?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*\})*)\}", main_tex)]
    authors = max((re.split(r"\\and|,\s*|\s+AND\s+", b.strip()) for b in blocks), key=len, default=[])
    authors = [a for a in authors if a.strip()]
    bios = re.findall(r"\\begin\{IEEEbiography(?:nophoto)?\}(?:\[[^\]]*\])?\{([^}]*)\}", main_tex)
    if len(bios) < max(1, len(authors)):
        problems.append(f"{len(bios)} biographies for {max(1, len(authors))} authors")
    # placeholders the author fills before submission (AI declaration, biography, hand check, repository address)
    placeholders = []
    for name in ["main.tex", *[f"sections/{x}" for x in sorted(os.listdir(os.path.join(paper, "sections")))]]:
        with open(os.path.join(paper, name), encoding="utf-8") as f:
            for line in f:
                if not line.lstrip().startswith("%") and ("[Placeholder" in line or "to be added before submission]" in line):
                    placeholders.append(name)
    if placeholders:
        print(f"note: placeholders for the author remain in {sorted(set(placeholders))} (not a failure of this check, the author fills them)")
    for p in problems:
        print(p)
    print(f"{'FAIL' if problems else 'PASS'} form: abstract {words} words, {len(terms)} index terms, {len(bios)} biographies, "
          f"{len(wide)} overfull lines (largest {max(wide, default=0):.1f}pt)")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
