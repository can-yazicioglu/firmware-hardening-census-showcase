#!/usr/bin/env python3
"""Compare the owner's rewrite of one chunk with the original chunk (step 2 of the rewrite workflow).

usage: rewrite_compare.py <rewrite_dir> <chunk number> <owner's text file>

The owner's file holds the plain text of one chunk, optionally starting with the line "Chunk N".
Paragraphs are separated by empty lines. The script is an aid for the check, which also reads every
sentence by hand. It reports:

1. protected tokens of the original that the rewrite lacks, and tokens that the rewrite adds:
   numbers, number words, labels and terms with digits (H1, RQ2, N8, ESP32, SHA-1), tier and rule
   labels, section, table and figure references, quotations of official text, symbols, URLs, the
   letters of formulas, run-in headings and caption labels
2. the style rules: no em dash, en dash or semicolon, and characters outside plain ASCII
3. American spellings in a paper that uses British spelling, for a check by hand
4. acronyms that the original chunk does not use, for the rule that each is spelled out at first use
5. for every citation of the original: the sentence that carried it and the sentences of the rewrite
   that share the most words with it, to check that the claim is still there and to place the citation
6. paragraphs and words, before and after
Exit status 1 when a protected token is missing or added, or a style rule is broken.
"""
import importlib.util
import json
import os
import re
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("rewrite_chunks", os.path.join(HERE, "rewrite_chunks.py"))
rc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rc)

AMERICAN = re.compile(r"\b\w+(?:iz|yz)(?:e|es|ed|ing|er|ers|ation|ations)\b|\b(?:color|behavior|favor|favorite|center|centered|"
                      r"labeled|labeling|modeled|modeling|traveled|catalog|defense|license[sd]?|program(?:me)?s?)\b", re.IGNORECASE)
ACRONYM = re.compile(r"(?<![\w-])([A-Z][A-Za-z0-9]*[A-Z][A-Za-z0-9]*(?:-[A-Z0-9]+)*|[A-Z]{2,}\d*s?)(?![\w-])")


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def regex_tokens(text):
    out = Counter()
    out.update(("number", t) for t in rc.NUMBER.findall(text))
    out.update(("number word", t.lower()) for t in rc.NUMBER_WORD.findall(text))
    out.update(("label or term with digits", t) for t in rc.TERM_WITH_DIGITS.findall(text))
    out.update(("label", t) for t in rc.TWO_WORD_LABEL.findall(text))
    out.update(("reference", t) for t in rc.REFERENCE.findall(text))
    out.update(("quotation", t) for t in rc.QUOTE.findall(text))
    return out


def literal_count(text, s):
    return len(re.findall(r"(?<![\w./-])" + re.escape(s) + r"(?![\w/-]|\.\w)", text))


def sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.?!])\s+(?=[A-Z0-9])", text) if s.strip()]


def overlap(a, b):
    wa, wb = set(re.findall(r"[a-z0-9]+", a.lower())), set(re.findall(r"[a-z0-9]+", b.lower()))
    return len(wa & wb) / max(1, len(wa))


def main():
    rw, n, path = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    chunk = json.loads(read(os.path.join(rw, "chunks", f"chunk-{n:02d}.json")))
    units = chunk["units"]
    raw = read(path).replace("\r\n", "\n").strip("\n")
    raw = re.sub(rf"^\s*Chunk {n}\s*\n", "", raw)
    paras = [p.strip() for p in re.split(r"\n\s*\n", raw) if p.strip()]
    new = "\n\n".join(paras)
    old = "\n\n".join(u["text"] for u in units)
    problems = []

    # 1. protected tokens
    a, b = regex_tokens(old), regex_tokens(new)
    for kind in ("symbol", "url", "math"):
        for s in sorted({t for u in units for k, t in u["tokens"] if k == kind}):
            a[(kind, s)] = literal_count(old, s)
            b[(kind, s)] = literal_count(new, s)
    for u in units:
        for k, t in u["tokens"]:
            if k == "run-in heading":
                a[(k, t)] += 1
                b[(k, t)] += sum(1 for p in paras if p.startswith(t))
        if u["kind"] == "caption":
            label = re.match(r"(Table|Fig\.) \d+\.", u["text"]).group(0)
            a[("caption label", label)] += 1
            b[("caption label", label)] += sum(1 for p in paras if p.startswith(label))
    missing, added = a - b, b - a
    for (k, t), c in sorted(missing.items()):
        problems.append(f"missing {k}: {t!r}" + (f" (x{c})" if c > 1 else ""))
    for (k, t), c in sorted(added.items()):
        problems.append(f"added {k}: {t!r}" + (f" (x{c})" if c > 1 else ""))

    # 2. style
    for ch, name in ((chr(0x2014), "em dash"), (chr(0x2013), "en dash"), (";", "semicolon")):
        if ch in new:
            problems.append(f"{name} x{new.count(ch)}")
    odd = sorted({c for c in new if ord(c) > 127} - {chr(0x2020)})
    if odd:
        problems.append(f"characters outside plain ASCII: {odd} (curly quotes and similar are replaced when the text goes into LaTeX)")

    print(f"chunk {n}: {len(units)} paragraphs and {len(old.split())} words before, {len(paras)} paragraphs and {len(new.split())} words after")
    print("protected tokens and style:", "no difference" if not problems else "")
    for p in problems:
        print("  ", p)

    # 3. spelling
    am = sorted({m.group(0) for m in AMERICAN.finditer(new)} - {m.group(0) for m in AMERICAN.finditer(old)})
    print("spellings to check by hand (American forms new in the rewrite):", am or "none")

    # 4. acronyms
    acr = sorted(set(ACRONYM.findall(new)) - set(ACRONYM.findall(old)))
    print("acronyms new in the rewrite (each must be spelled out at its first use in the paper):", acr or "none")

    # 5. citations
    new_sents = sentences(new)
    for u in units:
        for c in u["citations"]:
            sent = sentences(u["text"][:c["offset"]])[-1] if u["text"][:c["offset"]] else ""
            best = sorted(new_sents, key=lambda s, sent=sent: -overlap(sent, s))[:2]
            print(f"citation {'/'.join(map(str, c['numbers']))} {','.join(c['keys'])} sat after: ...{c['after_words']}")
            for s in best:
                print(f"    {overlap(sent, s):.2f} {s[:160]}")

    print("result:", "PASS" if not problems else f"CHECK ({len(problems)} items)")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
