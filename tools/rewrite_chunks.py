#!/usr/bin/env python3
"""Plain text chunks of the manuscript for the owner's rewrite (rewrite workflow of 2026-11-30).

usage: rewrite_chunks.py <paper_dir> <out_dir> [<source commit>]

The owner rewrites the prose of the paper in his own words, chunk by chunk. This script reads the
manuscript as it was last built: main.tex for the \\input order, the section files, numbers.tex for
the number macros and main.aux for the final numbers of sections, tables, figures and citations
(so the paper must be built first). It writes into <out_dir>:

  rewrite-chunks.txt      the chunks for the owner. Plain text: no LaTeX, no citations, numbers as
                          their values, symbols as plain names, references as their final numbers
  chunk-plan.md           chunk number, part of the paper, source file and lines, word count
  chunk-plan.json         the same table for scripts
  chunks/chunk-NN.json    for every unit of the chunk: the original LaTeX, its plain text, the
                          protected tokens and where each citation sat (kept private, not sent)
  originals/chunk-NN.tex  the original LaTeX of the chunk, unit by unit

In scope: the abstract, the text of every numbered section and the captions of figures and tables.
Out of scope: headings, the bodies of tables and figures, formulas on their own lines, the front
matter, the index terms, the Acknowledgment (the AI use declaration is written separately), the
references and the biography. A chunk holds at most 1000 words, never splits a paragraph, keeps the
paper order and ends at a section boundary where possible.
"""
import json
import os
import re
import sys

MAX_WORDS = 1000
ROMAN = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII", "XIV", "XV"]
MARK = "\x00"                                  # marks where a citation was removed, dropped at the end
NUMBER = re.compile(r"(?<![\w.\-])-?<?\d(?:\d|,(?=\d))*(?:\.\d+)?%?(?!\w)")
NUMBER_WORD = re.compile(
    r"\b(zero|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|"
    r"eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|million|half|twice|once)\b",
    re.IGNORECASE)
TERM_WITH_DIGITS = re.compile(r"(?<![\w.\-])(?=[\w\-]*[A-Za-z])(?=[\w\-]*\d)[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*(?![\w\-])")
TWO_WORD_LABEL = re.compile(r"\b(?:tier \d|rule [A-Z])\b")
REFERENCE = re.compile(r"\b(?:Sections?|Tables?|Figs?\.|Figures?)\s+(?:[IVX]+(?:-[A-Z])?|\d+)(?:\s+(?:to|and)\s+(?:[IVX]+(?:-[A-Z])?|\d+))?")
QUOTE = re.compile(r'"([^"]+)"')


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def group(s, i):
    """Return the content of the brace group that starts at s[i] (spaces before it are skipped) and the index after it."""
    while i < len(s) and s[i] == " ":
        i += 1
    if i >= len(s) or s[i] != "{":
        raise ValueError(f"expected a brace group at {s[i:i + 40]!r}")
    depth, j = 0, i
    while j < len(s):
        c = s[j]
        if c == "\\":
            j += 2
            continue
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return s[i + 1:j], j + 1
        j += 1
    raise ValueError(f"unbalanced braces in {s[i:i + 60]!r}")


def load_numbers(path):
    nums, flags = {}, {}
    for line in read(path).splitlines():
        m = re.match(r"\\expandafter\\def\\csname num@(.+?)\\endcsname\{(.*)\}$", line)
        if m:
            nums[m.group(1)] = m.group(2)
            continue
        m = re.match(r"\\newif\\if([a-z]+)\\\1(true|false)$", line)
        if m:
            flags[m.group(1)] = m.group(2) == "true"
    return nums, flags


def load_aux(path):
    labels, bib = {}, {}
    for line in read(path).splitlines():
        if line.startswith("\\newlabel{"):
            name, i = group(line, len("\\newlabel"))
            fields, _ = group(line, i)
            value, _ = group(fields, 0)
            value = re.sub(r"\\mbox\s*", "", value).replace("{", "").replace("}", "").strip()
            labels[name] = value
        m = re.match(r"\\bibcite\{([^}]*)\}\{(\d+)\}", line)
        if m:
            bib[m.group(1)] = int(m.group(2))
    return labels, bib


def value_plain(v):
    t = v.replace("{,}", ",").replace("$-$", "-").replace("$^\\dagger$", "\u2020")
    if re.search(r"[\\${}]", t):
        raise SystemExit(f"FAIL number value not converted: {v!r}")
    return t


def resolve_conditionals(s, flags):
    """Keep the branch of \\ifX ... \\else ... \\fi that the build takes, for the switches of numbers.tex."""
    parts = re.split(r"(\\if[a-z]+(?![a-zA-Z])|\\else(?![a-zA-Z])|\\fi(?![a-zA-Z]))", s)
    out, stack = [], []
    for p in parts:
        if re.fullmatch(r"\\if[a-z]+", p):
            if p[3:] not in flags:
                raise SystemExit(f"FAIL unknown switch {p}")
            stack.append([flags[p[3:]], False])
        elif p == "\\else":
            stack[-1][1] = True
        elif p == "\\fi":
            stack.pop()
        elif all(value != in_else for value, in_else in stack):
            out.append(p)
    if stack:
        raise SystemExit("FAIL unbalanced switch")
    return "".join(out)


class Converter:
    def __init__(self, nums, labels, bib, flags):
        self.nums, self.labels, self.bib, self.flags = nums, labels, bib, flags

    def number(self, key):
        if key not in self.nums:
            raise SystemExit(f"FAIL missing number {key} in {self.uid}")
        return value_plain(self.nums[key])

    def math(self, m):
        t = m.replace("\\rightarrow", "\u2192").replace("^\\dagger", "\u2020").replace("\\dagger", "\u2020")
        t = t.replace("\\log_2", "log2").replace("\\log", "log").strip()
        if re.search(r"[\\{}^_]", t):
            raise SystemExit(f"FAIL math not converted: {m!r} in {self.uid}")
        self.tokens.append(["math", t])
        return t

    def conv(self, s):
        out, i, n = [], 0, len(s)
        while i < n:
            c = s[i]
            if c == "\\":
                m = re.compile(r"\\([A-Za-z@]+)|\\(.)").match(s, i)
                i = m.end()
                if m.group(1) is None:
                    ch = m.group(2)
                    simple = {"%": "%", "_": "_", "&": "&", ",": "", " ": " "}
                    if ch not in simple:
                        raise SystemExit(f"FAIL unknown escape \\{ch} in {self.uid}")
                    out.append(simple[ch])
                    continue
                name = m.group(1)
                if name == "cite":
                    keys, i = group(s, i)
                    cur = "".join(out).rstrip()
                    out = [cur, f"{MARK}{len(self.cites)}{MARK}"]
                    ks = [k.strip() for k in keys.split(",")]
                    self.cites.append({"keys": ks, "numbers": [self.bib[k] for k in ks], "latex": f"~\\cite{{{keys}}}"})
                elif name in ("N", "pct", "ci"):
                    key, i = group(s, i)
                    if name == "N":
                        t = self.number(key)
                    elif name == "pct":
                        t = self.number(key) + "%"
                    else:
                        t = f"{self.number(key)}% [{self.number(key + '.lo')}, {self.number(key + '.hi')}]{self.number(key + '.mark')}"
                    self.macros.append([f"\\{name}{{{key}}}", t])
                    out.append(t)
                elif name == "sym":
                    arg, i = group(s, i)
                    self.tokens.append(["symbol", arg])
                    out.append(arg)
                elif name == "url":
                    arg, i = group(s, i)
                    self.tokens.append(["url", arg])
                    out.append(arg)
                elif name == "texttt":
                    arg, i = group(s, i)
                    out.append(arg)
                elif name == "ref":
                    arg, i = group(s, i)
                    if arg not in self.labels:
                        raise SystemExit(f"FAIL unknown label {arg} in {self.uid}")
                    out.append(self.labels[arg])
                elif name == "label":
                    _, i = group(s, i)
                elif name in ("emph", "textbf", "textit"):
                    arg, i = group(s, i)
                    out.append(self.conv(arg))
                elif name == "IEEEPARstart":
                    a, i = group(s, i)
                    b, i = group(s, i)
                    out.append(self.conv(a) + self.conv(b))
                elif name == "quad":
                    out.append(" ")
                elif name in ("dots", "ldots"):
                    out.append("...")
                else:
                    raise SystemExit(f"FAIL unknown command \\{name} in {self.uid}")
            elif c == "$":
                j = s.index("$", i + 1)
                out.append(self.math(s[i + 1:j]))
                i = j + 1
            elif c == "~":
                out.append(" ")
                i += 1
            elif c == "{":
                content, i = group(s, i)
                out.append(self.conv(content))
            elif c in "}%":
                raise SystemExit(f"FAIL unexpected {c!r} in {self.uid}: {s[max(0, i - 30):i + 30]!r}")
            elif s.startswith("``", i) or s.startswith("''", i):
                out.append('"')
                i += 2
            else:
                out.append(c)
                i += 1
        return "".join(out)

    def unit(self, uid, latex):
        """Plain text of one unit, with its protected tokens and the places of its citations."""
        self.uid, self.tokens, self.cites, self.macros = uid, [], [], []
        body = resolve_conditionals(latex, self.flags)
        runin = re.match(r"\s*\\emph\{([^}]*)\}", body)
        if runin:
            self.tokens.append(["run-in heading", runin.group(1)])
        text = re.sub(r"\s+", " ", self.conv(body)).strip()
        parts = re.split(f"{MARK}(\\d+){MARK}", text)
        plain, places = "", []
        for k, piece in enumerate(parts):
            if k % 2 == 0:
                plain += piece
            else:
                places.append((int(piece), len(plain)))
        for idx, pos in places:
            words_before = plain[:pos].split()
            self.cites[idx].update({"offset": pos, "after_words": " ".join(words_before[-8:]), "next_text": plain[pos:pos + 12]})
        if MARK in plain or "  " in plain or re.search(r"[\\{}$~]", plain):
            raise SystemExit(f"FAIL leftover LaTeX in {uid}: {plain[:120]!r}")
        tokens = list(self.tokens)
        tokens += [["number", t] for t in NUMBER.findall(plain)]
        tokens += [["number word", t.lower()] for t in NUMBER_WORD.findall(plain)]
        tokens += [["label or term with digits", t] for t in TERM_WITH_DIGITS.findall(plain)]
        tokens += [["label", t] for t in TWO_WORD_LABEL.findall(plain)]
        tokens += [["reference", t] for t in REFERENCE.findall(plain)]
        tokens += [["quotation", t] for t in QUOTE.findall(plain)]
        return plain, tokens, self.cites, self.macros


def roman(n):
    return ROMAN[n - 1]


def parse_paper(paper):
    nums, flags = load_numbers(os.path.join(paper, "numbers.tex"))
    labels, bib = load_aux(os.path.join(paper, "main.aux"))
    conv = Converter(nums, labels, bib, flags)
    main = read(os.path.join(paper, "main.tex"))
    order = []
    for name in re.findall(r"\\input\{(sections/[^}]+)\}", main):
        if name not in order:
            order.append(name)
    units, sec_no, section, sub_no, subsection = [], 0, "", 0, ""
    for name in order:
        rel = name + ".tex"
        lines = read(os.path.join(paper, rel)).splitlines()
        gap = None
        i = 0
        while i < len(lines):
            s = lines[i].strip()
            if not s or s.startswith("%"):
                i += 1
                continue
            m = re.match(r"\\(section|subsection)\{", s)
            if m:
                title, after = group(s, len(m.group(0)) - 1)
                lab = re.match(r"\\label\{([^}]*)\}", s[after:])
                if m.group(1) == "section":
                    sec_no, sub_no, subsection = sec_no + 1, 0, ""
                    section = f"{roman(sec_no)} {title}"
                    number = roman(sec_no)
                else:
                    sub_no += 1
                    number = f"{roman(sec_no)}-{chr(64 + sub_no)}"
                    subsection = f"{number} {title}"
                if lab and labels.get(lab.group(1)) != number:
                    raise SystemExit(f"FAIL heading number {number} differs from the build ({labels.get(lab.group(1))}) for {lab.group(1)}")
                gap = f"heading: {title}"
                i += 1
                continue
            m = re.match(r"\\begin\{(figure\*?|table\*?|itemize|enumerate|abstract|IEEEkeywords)\}", s)
            if m:
                env = m.group(1)
                j = i
                while lines[j].strip() != f"\\end{{{env}}}":
                    j += 1
                block = "\n".join(lines[i:j + 1])
                if env.startswith(("figure", "table")):
                    k = block.index("\\caption")
                    cap, _ = group(block, k + len("\\caption"))
                    lab = re.search(r"\\label\{([^}]*)\}", block).group(1)
                    word = "Table" if env.startswith("table") else "Fig."
                    cap_line = i + 1 + block[:k].count("\n")
                    uid = f"{rel}:{cap_line}"
                    text, tokens, cites, macros = conv.unit(uid, cap)
                    text = f"{word} {labels[lab]}. {text}"
                    tokens.append(["reference", f"{word} {labels[lab]}"])
                    units.append({"uid": uid, "kind": "caption", "file": rel, "lines": [cap_line, cap_line + cap.count("\n")],
                                  "float_lines": [i + 1, j + 1], "float_label": lab, "section": section, "subsection": subsection,
                                  "gap_before": f"{env} {lab}", "latex": cap, "text": text, "tokens": tokens, "citations": cites,
                                  "macros": macros})
                    gap = f"{env} {lab}"
                elif env in ("itemize", "enumerate"):
                    for k in range(i + 1, j):
                        item = lines[k].strip()
                        if not item:
                            continue
                        if not item.startswith("\\item "):
                            raise SystemExit(f"FAIL unexpected list line {rel}:{k + 1}")
                        uid = f"{rel}:{k + 1}"
                        text, tokens, cites, macros = conv.unit(uid, item[len("\\item "):])
                        units.append({"uid": uid, "kind": f"{env} item", "file": rel, "lines": [k + 1, k + 1], "section": section,
                                      "subsection": subsection, "gap_before": gap, "latex": lines[k], "text": text, "tokens": tokens,
                                      "citations": cites, "macros": macros, "list": f"{rel}:{i + 1}"})
                        gap = None
                elif env == "abstract":
                    body = "\n".join(lines[i + 1:j])
                    uid = f"{rel}:{i + 2}"
                    text, tokens, cites, macros = conv.unit(uid, body)
                    units.append({"uid": uid, "kind": "abstract", "file": rel, "lines": [i + 2, j], "section": "Abstract",
                                  "subsection": "", "gap_before": None, "latex": body, "text": text, "tokens": tokens,
                                  "citations": cites, "macros": macros})
                i = j + 1
                continue
            if s.startswith("\\begin{") or s.startswith("\\end{") or s.startswith("\\["):
                raise SystemExit(f"FAIL unexpected environment at {rel}:{i + 1}: {s[:60]}")
            j = i
            while j + 1 < len(lines) and lines[j + 1].strip() and not re.match(r"\\(section|subsection|begin|end)\{", lines[j + 1].strip()):
                j += 1
            body = "\n".join(lines[i:j + 1])
            uid = f"{rel}:{i + 1}"
            text, tokens, cites, macros = conv.unit(uid, body)
            units.append({"uid": uid, "kind": "paragraph", "file": rel, "lines": [i + 1, j + 1], "section": section,
                          "subsection": subsection, "gap_before": gap, "latex": body, "text": text, "tokens": tokens,
                          "citations": cites, "macros": macros})
            gap = None
            i = j + 1
    for u in units:
        u["words"] = len(u["text"].split())
    return units


def plan_chunks(units):
    """Split the units into chunks of at most MAX_WORDS words, preferring section boundaries.

    Costs: 10 per chunk, 30 for a boundary inside a section at a subsection heading, 60 for a boundary between
    paragraphs of one subsection, 15 for a chunk that holds a section start and still ends inside a section, plus a
    small term that prefers chunks of similar size. A list stays whole and stays with the paragraph that introduces it.
    Solved exactly by dynamic programming."""
    n = len(units)
    sec = [u["section"] for u in units]
    sub = [u["subsection"] for u in units]

    def boundary_cost(j):
        if j in (0, n) or sec[j] != sec[j - 1]:
            return 0
        return 30 if sub[j] != sub[j - 1] else 60

    def inside_list(j):
        # a boundary before a list item is allowed only if the item is not preceded by the same list or its lead-in
        return 0 < j < n and "list" in units[j] and (units[j - 1].get("list") == units[j]["list"] or "list" not in units[j - 1])

    best, back = [0.0] + [float("inf")] * n, [0] * (n + 1)
    for j in range(1, n + 1):
        words = 0
        for i in range(j - 1, -1, -1):
            words += units[i]["words"]
            if words > MAX_WORDS:
                break
            if inside_list(j) or inside_list(i):
                continue
            cost = 10 + boundary_cost(j) + (words / MAX_WORDS) ** 2
            if boundary_cost(j) and any(sec[k] != sec[k - 1] for k in range(i + 1, j)):
                cost += 15
            if best[i] + cost < best[j]:
                best[j], back[j] = best[i] + cost, i
    if best[n] == float("inf"):
        raise SystemExit("FAIL a single unit is longer than the chunk limit")
    cuts, j = [], n
    while j > 0:
        cuts.append((back[j], j))
        j = back[j]
    return [units[a:b] for a, b in reversed(cuts)]


def describe(chunk, units):
    """Part of the paper that a chunk holds, in words: whole sections, or where a partial section starts and ends."""
    parts = []
    for section in dict.fromkeys(u["section"] for u in chunk):
        mine = [u for u in chunk if u["section"] == section]
        allu = [u for u in units if u["section"] == section]
        if len(mine) == len(allu):
            parts.append(section)
            continue
        text_all = [u for u in allu if u["kind"] != "caption"]
        text_mine = [u for u in mine if u["kind"] != "caption"]
        first, last = text_mine[0], text_mine[-1]
        if not any(u["subsection"] for u in text_all):
            a, b = text_all.index(first) + 1, text_all.index(last) + 1
            parts.append(f"{section}, paragraph {a} of {len(text_all)}" if a == b else f"{section}, paragraphs {a} to {b} of {len(text_all)}")
            continue

        def label(u):
            return u["subsection"].split(" ")[0] if u["subsection"] else "the opening"

        same_first = [u for u in text_all if u["subsection"] == first["subsection"]]
        same_last = [u for u in text_all if u["subsection"] == last["subsection"]]
        if first is text_all[0]:
            a = "from the start"
        elif first is same_first[0]:
            a = f"from {label(first)}"
        else:
            a = f"from {label(first)} paragraph {same_first.index(first) + 1}"
        if last is text_all[-1]:
            b = "to the end"
        elif last is same_last[-1]:
            b = f"to the end of {label(last)}"
        else:
            b = f"to {label(last)} paragraph {same_last.index(last) + 1}"
        parts.append(f"{section}, {a} {b}")
    caps = [re.match(r"(Table|Fig\.) \d+", u["text"]).group(0) for u in chunk if u["kind"] == "caption"]
    text = ", ".join(parts)
    if caps:
        text += ", with the captions of " + (caps[0] if len(caps) == 1 else ", ".join(caps[:-1]) + " and " + caps[-1])
    return text


def sources(chunk):
    out = []
    for f in dict.fromkeys(u["file"] for u in chunk):
        lines = [x for u in chunk if u["file"] == f for x in (u.get("float_lines") or u["lines"])]
        out.append(f"{f} line {min(lines)}" if min(lines) == max(lines) else f"{f} lines {min(lines)} to {max(lines)}")
    return ", ".join(out)


def main():
    paper, out = sys.argv[1], sys.argv[2]
    units = parse_paper(paper)
    chunks = plan_chunks(units)
    os.makedirs(os.path.join(out, "chunks"), exist_ok=True)
    os.makedirs(os.path.join(out, "originals"), exist_ok=True)
    blocks, rows = [], []
    for n, chunk in enumerate(chunks, 1):
        lines = [f"Chunk {n}", ""]
        for k, u in enumerate(chunk):
            if k > 0:
                lines.append("")
                if u["gap_before"]:
                    lines.append("")
            lines.append(u["text"])
        blocks.append("\n".join(lines))
        words = sum(u["words"] for u in chunk)
        rows.append((n, describe(chunk, units), sources(chunk), words))
        with open(os.path.join(out, "chunks", f"chunk-{n:02d}.json"), "w", encoding="utf-8") as f:
            json.dump({"chunk": n, "words": words, "units": chunk}, f, indent=1, ensure_ascii=False)
            f.write("\n")
        with open(os.path.join(out, "originals", f"chunk-{n:02d}.tex"), "w", encoding="utf-8") as f:
            for u in chunk:
                f.write(f"% unit {u['uid']} ({u['kind']})\n{u['latex']}\n\n")
    with open(os.path.join(out, "rewrite-chunks.txt"), "w", encoding="utf-8") as f:
        f.write("\n\n\n\n\n\n".join(blocks) + "\n")
    with open(os.path.join(out, "chunk-plan.json"), "w", encoding="utf-8") as f:
        json.dump([{"chunk": n, "part": p, "source": s, "words": w} for n, p, s, w in rows], f, indent=1, ensure_ascii=False)
        f.write("\n")
    commit = sys.argv[3] if len(sys.argv) > 3 else "unknown"
    md = [
        "# Chunk plan of the owner's rewrite",
        "",
        f"Made by `tools/rewrite_chunks.py` from commit {commit} of the private repository. Word counts are words of the plain text "
        "that the owner receives, in `rewrite-chunks.txt`.",
        "",
        "In the chunks: the abstract, the text of every numbered section (Introduction to Conclusion, with Artifact Availability) and "
        "the captions of figures and tables. Not in the chunks: headings, the bodies of tables and figures, the front matter, the "
        "index terms, the references, the biography and the Acknowledgment. The Acknowledgment is left out because the owner and "
        "the assistant write a new AI use declaration together after the rewrite. The Software note (IV-H, chunk 7) and the "
        "sentences of the Reliability paragraph that say who did what (chunk 15) also describe AI use, so their wording is "
        "settled together with that declaration.",
        "",
        "Form of the file: a line \"Chunk N\", then the paragraphs with one empty line between them. Two empty lines mark where a "
        "heading, table or figure sat. A caption sits where its table or figure sits and starts with its label (Table 1., Fig. 1.). "
        "Several empty lines separate the chunks. List items are paragraphs of their own.",
        "",
        "| Chunk | Part of the paper | Source file and lines | Words |",
        "| --- | --- | --- | --- |",
    ]
    md += [f"| {n} | {p} | {s} | {w} |" for n, p, s, w in rows]
    md += [f"| | Total | | {sum(r[3] for r in rows)} |", "",
           "Kept in the repository and not sent to the owner: the original LaTeX of every chunk (`originals/`) and, for every unit, its "
           "plain text, its protected tokens and the place of each citation (`chunks/`). Checked by `tools/rewrite_verify.py`."]
    with open(os.path.join(out, "chunk-plan.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")
    for n, p, s, w in rows:
        print(f"{n:2d} {w:5d}  {p}  [{s}]")
    print(f"{len(chunks)} chunks, {sum(r[3] for r in rows)} words, {len(units)} units")


if __name__ == "__main__":
    main()
