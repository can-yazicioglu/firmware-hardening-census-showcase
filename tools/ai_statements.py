#!/usr/bin/env python3
"""List every place where the use of AI or who did what is written, for the owner (rule 9.7 and 7.3).

usage: ai_statements.py SHOWCASE_CLONE OUT.txt

Run from the private repository after scripts/check_paper.sh (it reads paper/main.pdf, paper/main.aux and
paper/numbers.tex). SHOWCASE_CLONE is a checkout of the public showcase repository. The list has four
parts: the paper's passages as they read in the PDF, every matching line of the private repository, the
public showcase (files identical to the private copy are named once), and the commit messages of both
repositories that mention AI use.
"""
import importlib.util
import json
import os
import re
import subprocess
import sys
from datetime import UTC, datetime

PRIV = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SECTIONS = ["introduction", "background", "related", "method", "results", "discussion", "threats", "ethics", "conclusion"]
PAT = re.compile(r"\bclaude\b|\bcodex\b|chatgpt|openai|anthropic|paperpal|\bAI\b|artificial intelligence|language model|\bLLM\b|\bassistant\b|"
                 r"\b(AI|Claude|separate|independent|an|one) agents?\b|agent tools|authorship|co-author|author and committer|git identity|"
                 r"(made|make|makes) (most|all|the) (of the )?commits|commits carry|"
                 r"\b(owner|author|I)\b[^.|]{0,60}\b(wrote|rewrote|rewrites|ran|chose|checked|classified|reviewed|edited|revised|drafted|"
                 r"filled|approved|confirmed|rated)\b", re.IGNORECASE)
SKIP = re.compile(r"^(third_party|reference|out|catalogue/sources|paper/rewrite|paper/template|results)/|\.(pdf|png|csv|json|bib|gz)$|"
                  r"^paper/numbers\.tex$|^docs/verification-log\.md$|^LICENSE$|^NOTICE$|^paper/sections/|^paper/main\.tex$|^tools/ai_statements\.py$")


def load_converter():
    spec = importlib.util.spec_from_file_location("rewrite_chunks", os.path.join(PRIV, "tools", "rewrite_chunks.py"))
    rc = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rc)
    nums, flags = rc.load_numbers(os.path.join(PRIV, "paper", "numbers.tex"))
    labels, bib = rc.load_aux(os.path.join(PRIV, "paper", "main.aux"))
    return rc.Converter(nums, labels, bib, flags)


def git(repo, *args):
    return subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, check=True).stdout.strip()


def lines(path):
    with open(path, encoding="utf-8") as f:
        return f.read().split("\n")


class Report:
    def __init__(self):
        self.out = []

    def w(self, s=""):
        self.out.append(s)

    def head(self, s):
        self.w()
        self.w("=" * 78)
        self.w(s)
        self.w("=" * 78)

    def sub(self, s):
        self.w()
        self.w(s)
        self.w("-" * len(s))


def plain(cv, latex):
    text, _tokens, cites, _macros = cv.unit("ai-statements", latex)
    for c in sorted(cites, key=lambda c: c["offset"], reverse=True):
        mark = "[" + "], [".join(str(n) for n in c["numbers"]) + "]"
        text = text[:c["offset"]].rstrip() + " " + mark + text[c["offset"]:]
    return text


def paper_part(r, cv):
    r.head("PART 1. THE PAPER")
    main = lines(os.path.join(PRIV, "paper", "main.tex"))
    i = main.index("\\section*{Acknowledgment}")
    j = next(k for k in range(i + 1, len(main)) if main[k].startswith("\\bibliographystyle"))
    body = [(k, line) for k, line in enumerate(main[i + 1:j], i + 2) if line.strip() and not line.lstrip().startswith("%")]
    r.sub(f"1.1 Acknowledgment (paper/main.tex line {body[0][0]})")
    r.w(plain(cv, " ".join(line for _, line in body)))
    # Every numbered section ends with one of two lines: \aitext, or \aitextrev in the sections that the fourth,
    # the fifth or the sixth revision round changed, which also cites the system of those rounds (since 2026-12-02).
    r.sub("1.2 The line at the end of every numbered section (macros \\aitext and \\aitextrev of paper/main.tex)")
    for name in ("aitext", "aitextrev"):
        found = [(k, line) for k, line in enumerate(main, 1) if line.startswith("\\newcommand{\\" + name + "}")]
        if not found:
            continue
        n, macro = found[0]
        r.w(f"\\{name} (paper/main.tex line {n}):")
        r.w(plain(cv, re.search(r"\\itshape (.*?)\}\\par\}$", macro).group(1)))
        r.w("It is printed at the end of these sections:")
        for s in SECTIONS:
            cur = None
            for k, line in enumerate(lines(os.path.join(PRIV, "paper", "sections", f"{s}.tex")), 1):
                m = re.match(r"\\section\{([^}]*)\}", line)
                if m:
                    cur = m.group(1)
                if line.strip() == "\\" + name:
                    r.w(f"  - Section {cur} (paper/sections/{s}.tex line {k})")
    passages = [("method", r"^\\subsection\{Software\}", 1, "1.3 Software note, Section IV-H"),
                ("threats", r"^\\emph\{Reliability\.\}", 0, "1.4 Reliability paragraph, Section VII"),
                ("threats", r"^We only performed a single rating process", 0, "1.5 Catalog rating, Section VII"),
                ("threats", r"^For all candidates for which we disagreed", 0, "1.6 Catalog disagreements, Section VII"),
                ("results", r"^\\ifhandcheck An AI agent", 0, "1.7 Hand check, Section V")]
    for s, pat, offset, label in passages:
        src = lines(os.path.join(PRIV, "paper", "sections", f"{s}.tex"))
        k = next(k for k, line in enumerate(src) if re.search(pat, line)) + offset
        r.sub(f"{label} (paper/sections/{s}.tex line {k + 1})")
        r.w(plain(cv, src[k]))
    # The entries come from the source of the references, and the PDF gives each its number. The style prints a rule
    # in place of the author's name when two references of one author follow each other, so the number is found by the title.
    r.sub("1.8 The references of the AI systems (paper/references.json, made into paper/references.bib)")
    pdf = subprocess.run(["pdftotext", os.path.join(PRIV, "paper", "main.pdf"), "-"], capture_output=True, text=True, check=True).stdout
    with open(os.path.join(PRIV, "paper", "references.json"), encoding="utf-8") as fh:
        refs = {e["key"]: e for e in json.load(fh)["entries"]}
    for key in ("claude", "claudefable"):
        e = refs.get(key)
        if e is None:
            continue
        m = re.search(r"\[(\d+)\] [^\[\]]{0,40}" + re.escape(e["title"]), pdf)
        number = m.group(1) if m else "not cited in the PDF"
        r.w(f"[{number}] {e['authors'][0].strip('{}')}, \"{e['title']},\" {e['year']}, {e['note']}. Accessed {e['accessed']}. Available: {e['url']}")
    r.sub("1.9 Comments in the LaTeX source (not printed)")
    for k, line in enumerate(main, 1):
        if line.lstrip().startswith("%") and re.search(r"\bAI\b|Claude|author", line):
            r.w(f"  paper/main.tex line {k}: {line.strip()}")


def scan(repo, files):
    found = {}
    for f in files:
        if SKIP.search(f):
            continue
        try:
            text = lines(os.path.join(repo, f))
        except (UnicodeDecodeError, FileNotFoundError, IsADirectoryError):
            continue
        hits = [(k, line.strip()) for k, line in enumerate(text, 1) if line.strip() and PAT.search(line)]
        if hits:
            found[f] = hits
    return found


def repo_part(r):
    r.head("PART 2. PRIVATE REPOSITORY (every line that mentions the AI system, an agent, the assistant, commits or who did what)")
    found = scan(PRIV, git(PRIV, "ls-files").split("\n"))
    order = ["README.md", "docs/faq.md", "docs/environment.md", "docs/primer.md", "docs/rules-mapping.md", "docs/plan.md", "docs/devlog.md"]
    for f in order + sorted(k for k in found if k not in order):
        if f in found:
            r.sub(f)
            for k, line in found[f]:
                r.w(f"  line {k}: {line}")
    r.sub("docs/verification-log.md (append only, never edited)")
    for k, line in enumerate(lines(os.path.join(PRIV, "docs", "verification-log.md")), 1):
        if re.search(r"wording of the owner's rewrite|rewrite_overlap|AI use", line):
            r.w(f"  line {k}: {line.strip()}")
    r.w("  Every other entry records checks (commands and outputs), not who did what.")
    r.sub("paper/rewrite/ (records of the rewrite, kept as they were)")
    r.w("  rewrite-chunks.txt, chunks/ and originals/ hold Claude's draft as sent for the rewrite, accepted-text.txt the accepted")
    r.w("  rewrite, grammar-pass.md and length-cuts.md the later edits. They are not in the public showcase.")


def showcase_part(r, show):
    r.head("PART 3. PUBLIC SHOWCASE")
    for f, hits in sorted(scan(show, git(show, "ls-files").split("\n")).items()):
        mine = os.path.join(PRIV, f)
        if os.path.exists(mine) and lines(mine) == lines(os.path.join(show, f)):
            r.w(f"  {f}: identical to the private repository's file (Part 2)")
        else:
            r.sub(f + " (differs from the private copy, its lines follow)")
            for k, line in hits:
                r.w(f"  line {k}: {line}")
    r.w("  Not in the showcase: the paper, the plan, the development log, the rule mapping, the venue record, the reference checks,")
    r.w("  and the scripts for the showcase, the backups and the restore.")


def commits_part(r, show):
    r.head("PART 4. COMMIT MESSAGES (unchanged, a change would need a history rewrite)")
    for name, repo in [("Private repository", PRIV), ("Public showcase", show)]:
        r.sub(name)
        log = git(repo, "log", "--format=%h%x09%ad%x09%an%x09%s%x09%b%x1e", "--date=format:%d %b %H:%M")
        for rec in filter(None, (x.strip() for x in log.split("\x1e"))):
            hsh, date, author, subj, body = (rec.split("\t") + [""] * 5)[:5]
            if re.search(r"\bAI\b|claude|codex|paperpal|agent|authorship|owner's (rewrite|account)|declar", subj + " " + body, re.IGNORECASE):
                r.w(f"  {hsh} {date} ({author}): {subj}")
                for line in body.split("\n"):
                    if re.search(r"codex|claude|\bAI\b|authorship|paperpal", line, re.IGNORECASE):
                        r.w(f"      body: {line.strip()}")


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    show, out = sys.argv[1], sys.argv[2]
    r = Report()
    r.w("AI USE AND WHO DID WHAT: EVERY PLACE IT IS WRITTEN")
    r.w(f"Made {datetime.now(UTC).strftime('%d %B %Y, %H:%M')} UTC")
    r.w(f"Private repository  can-yazicioglu/firmware-hardening-census, commit {git(PRIV, 'rev-parse', '--short', 'HEAD')}")
    r.w(f"Public showcase     can-yazicioglu/firmware-hardening-census-showcase, commit {git(show, 'rev-parse', '--short', 'HEAD')}")
    r.w("Line numbers are those of the files at these commits. Paper passages are shown as they read in the PDF.")
    paper_part(r, load_converter())
    repo_part(r)
    showcase_part(r, show)
    commits_part(r, show)
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(r.out) + "\n")
    print(f"{out}: {len(r.out)} lines")


if __name__ == "__main__":
    main()
