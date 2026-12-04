#!/usr/bin/env python3
"""Measure wording overlap between two archived text sets.

usage: rewrite_overlap.py <original chunks> <accepted chunks> [run length]

Both files hold plain text chunks that start with a line "Chunk N" (paper/rewrite/rewrite-chunks.txt is
the first archived text set, paper/rewrite/accepted-text.txt is the second). Words are lower case
runs of letters and digits. The script reports, per chunk and in total:

1. the words of the accepted text that sit in a run of at least N consecutive words (default 6) that
   also occurs in the same chunk of the draft
2. the sentences of six or more words of the accepted text that are identical to a sentence of the
   same chunk of the draft, after the same normalisation

The author corrected the contribution account on 4 December 2026: he wrote the manuscript text
independently. This tool measures wording overlap only. Its output does not establish authorship or
which text was derived from another. Its calculations and the archived inputs are unchanged.
"""
import re
import sys

WORD = re.compile(r"[a-z0-9]+(?:[.'][a-z0-9]+)*")
SENTENCE_END = re.compile(r"(?<=[.?!])\s+(?=[A-Z(])")


def read_chunks(path):
    chunks, key = {}, None
    with open(path, encoding="utf-8") as f:
        for line in f:
            m = re.match(r"^Chunk (\d+)\s*$", line.strip())
            if m:
                key = int(m.group(1))
                chunks[key] = []
            elif key is not None and line.strip():
                chunks[key].append(line.strip())
    return chunks


def words(text):
    return WORD.findall(text.lower())


def sentences(paragraphs):
    out = []
    for p in paragraphs:
        out += [s for s in SENTENCE_END.split(p) if len(s.split()) >= 6]
    return out


def main():
    if len(sys.argv) not in (3, 4):
        sys.exit(__doc__)
    n = int(sys.argv[3]) if len(sys.argv) == 4 else 6
    draft, accepted = read_chunks(sys.argv[1]), read_chunks(sys.argv[2])
    if sorted(draft) != sorted(accepted):
        sys.exit("FAIL the two files do not hold the same chunks")
    total_words = shared_words = total_sentences = same_sentences = 0
    for key in sorted(accepted):
        d, a = words(" ".join(draft[key])), words(" ".join(accepted[key]))
        runs = {tuple(d[i:i + n]) for i in range(len(d) - n + 1)}
        covered = [False] * len(a)
        for i in range(len(a) - n + 1):
            if tuple(a[i:i + n]) in runs:
                covered[i:i + n] = [True] * n
        draft_sentences = {" ".join(words(s)) for s in sentences(draft[key])}
        accepted_sentences = sentences(accepted[key])
        same = sum(" ".join(words(s)) in draft_sentences for s in accepted_sentences)
        print(f"chunk {key}: {len(a)} words, {sum(covered)} in shared runs of {n} words, "
              f"{same} of {len(accepted_sentences)} sentences identical to the draft")
        total_words += len(a)
        shared_words += sum(covered)
        total_sentences += len(accepted_sentences)
        same_sentences += same
    print(f"total: {total_words} words, {shared_words} in shared runs of {n} words ({100 * shared_words / total_words:.1f} %), "
          f"{same_sentences} of {total_sentences} sentences identical to the draft")


if __name__ == "__main__":
    main()
