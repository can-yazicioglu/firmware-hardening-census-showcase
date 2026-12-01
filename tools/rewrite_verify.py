#!/usr/bin/env python3
"""Independent checks of the plain text chunks that tools/rewrite_chunks.py wrote.

usage: rewrite_verify.py <paper_dir> <rewrite_dir> <pdf_text>

<pdf_text> is the text of the built paper (pdftotext -enc UTF-8 main.pdf). The checks do not reuse the
converter. They compare its output with what LaTeX itself printed and with a separate inventory of
the sources:

1. rewrite-chunks.txt holds exactly the units of the chunk files, in order, each chunk at most 1000 words,
   and no LaTeX, citation bracket, em dash, en dash or semicolon.
2. Inventory: every in-scope paragraph, list item, caption and the abstract of the sources is a unit,
   once, in paper order, counted here by a separate line based reading of the section files.
3. PDF: every word of every unit lies in a run of five consecutive words that the built PDF prints
   (after removing citation brackets, page furniture and everything but letters and digits). A wrong
   number, symbol or reference breaks every run that holds it.
4. Citations: each \\cite of the in-scope LaTeX is recorded once, with its keys and final numbers.
5. Number macros: the values of the number macros of each unit appear in its plain text in order.
Exit status 1 on any failure.
"""
import glob
import json
import os
import re
import sys
import unicodedata

MAX_WORDS = 1000
RUNNING_HEAD = r"Yaz\S*: Secure by Default\? A Census of Security Hardening Configuration in Open-Source Firmware"
WINDOW = 5


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def norm(s):
    return re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFKC", s).lower())


def main():
    paper, rw, pdf_text = sys.argv[1], sys.argv[2], sys.argv[3]
    fails = []
    chunks = [json.loads(read(f)) for f in sorted(glob.glob(os.path.join(rw, "chunks", "chunk-*.json")))]
    units = [u for c in chunks for u in c["units"]]

    # 1. the file for the owner
    text = read(os.path.join(rw, "rewrite-chunks.txt"))
    blocks = re.split(r"\n{6,}", text.strip("\n"))
    if len(blocks) != len(chunks):
        fails.append(f"rewrite-chunks.txt has {len(blocks)} chunks, the chunk files {len(chunks)}")
    for n, (block, c) in enumerate(zip(blocks, chunks, strict=False), 1):
        head, _, body = block.partition("\n")
        paras = [p for p in re.split(r"\n\s*\n", body.strip("\n")) if p.strip()]
        if head != f"Chunk {n}":
            fails.append(f"chunk {n} starts with {head!r}")
        if paras != [u["text"] for u in c["units"]]:
            fails.append(f"chunk {n}: paragraphs of rewrite-chunks.txt differ from the units")
        words = sum(len(p.split()) for p in paras)
        if words != c["words"] or words > MAX_WORDS:
            fails.append(f"chunk {n}: {words} words (file states {c['words']}, limit {MAX_WORDS})")
    bad = re.findall(r"[\\{}$~;\u2013\u2014]|\[\d+\]", text)
    if bad:
        fails.append(f"forbidden characters in rewrite-chunks.txt: {sorted(set(bad))}")
    print(f"file: {len(blocks)} chunks, {len(text.split()) - 2 * len(blocks)} words of text, largest chunk {max(c['words'] for c in chunks)} words")

    # 2. inventory of the sources by a separate reading
    main_tex = read(os.path.join(paper, "main.tex"))
    order = list(dict.fromkeys(re.findall(r"\\input\{(sections/[^}]+)\}", main_tex)))
    expected = []
    for name in order:
        rel = name + ".tex"
        lines = read(os.path.join(paper, rel)).split("\n")
        env = None
        for k, line in enumerate(lines, 1):
            s = line.strip()
            m = re.match(r"\\(begin|end)\{([^}]*)\}", s)
            if m and m.group(2) in ("figure", "figure*", "table", "table*", "itemize", "enumerate", "abstract", "IEEEkeywords"):
                env = m.group(2) if m.group(1) == "begin" else None
                continue
            if env in ("figure", "figure*", "table", "table*"):
                if s.startswith("\\caption{"):
                    expected.append(f"{rel}:{k}")
                continue
            if env == "IEEEkeywords" or not s or s.startswith("%") or re.match(r"\\(sub)?section\{", s):
                continue
            if env in ("itemize", "enumerate") and not s.startswith("\\item "):
                fails.append(f"unexpected list line {rel}:{k}")
                continue
            prev = lines[k - 2].strip() if k > 1 else ""
            starts_paragraph = env in ("itemize", "enumerate", "abstract") or not prev or prev.startswith("%") or re.match(r"\\((sub)?section\{|end\{)", prev)
            if starts_paragraph or env == "abstract":
                if env == "abstract" and expected and expected[-1].startswith(rel):
                    continue
                expected.append(f"{rel}:{k}")
    got = [u["uid"] for u in units]
    if got != expected:
        fails.append(f"inventory differs: missing {sorted(set(expected) - set(got))}, extra {sorted(set(got) - set(expected))}")
    print(f"inventory: {len(expected)} units in the sources, {len(got)} in the chunks")

    # 3. against the built PDF
    # page furniture that pdftotext puts inside words broken across a page or column: the footer, the page
    # number at the foot of a page and the running head. Citation brackets are removed as well.
    pdf = read(pdf_text).replace("VOLUME 11, 2023", "")
    pdf = re.sub(RUNNING_HEAD, "", pdf)
    pdf = re.sub(r"\d{1,2}(\n\n\f)", r"\1", pdf)
    pdf = re.sub(r"\[\d+\](?:\s*[,\u2013-]\s*\[\d+\])*", " ", pdf)
    pdf_n = norm(pdf)
    uncovered = 0
    for u in units:
        shown = u["text"]
        if u["kind"] == "caption":      # the PDF prints the label of a figure caption as FIGURE n.
            shown = re.sub(r"^Fig\. ", "Figure ", shown)
        words = [w for w in (norm(x) for x in shown.split()) if w]
        covered = [False] * len(words)
        for i in range(len(words) - WINDOW + 1):
            if "".join(words[i:i + WINDOW]) in pdf_n:
                for k in range(i, i + WINDOW):
                    covered[k] = True
        if len(words) < WINDOW and "".join(words) in pdf_n:
            covered = [True] * len(words)
        missing = [words[i] for i in range(len(words)) if not covered[i]]
        if missing:
            uncovered += len(missing)
            fails.append(f"PDF does not print {u['uid']} as converted, words not covered: {missing[:12]}")
    print(f"pdf: {sum(len(u['text'].split()) for u in units)} words checked in runs of {WINDOW}, {uncovered} not covered")

    # 4. citations
    n_src = 0
    for u in units:
        found = re.findall(r"\\cite\{([^}]*)\}", u["latex"])
        n_src += len(found)
        if [c["keys"] for c in u["citations"]] != [[k.strip() for k in f.split(",")] for f in found]:
            fails.append(f"citations of {u['uid']} differ from its LaTeX")
        for c in u["citations"]:
            if not u["text"][:c["offset"]].endswith(c["after_words"].split(" ")[-1]):
                fails.append(f"citation place of {u['uid']} does not follow its anchor word")
    print(f"citations: {n_src} in the in-scope LaTeX, {sum(len(u['citations']) for u in units)} recorded")

    # 5. number macros in order
    for u in units:
        pos = 0
        for _macro, value in u["macros"]:
            k = u["text"].find(value, pos)
            if k < 0:
                fails.append(f"{u['uid']}: value {value!r} of {_macro} not found in order")
                break
            pos = k + len(value)
    print(f"macros: {sum(len(u['macros']) for u in units)} number macros checked in order")

    for f in fails:
        print("FAIL", f)
    print("rewrite chunks:", "PASS" if not fails else f"FAIL ({len(fails)})")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
