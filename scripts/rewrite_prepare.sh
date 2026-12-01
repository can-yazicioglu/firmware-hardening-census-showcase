#!/usr/bin/env bash
# rewrite_prepare.sh
# Makes the plain text chunks of the owner's rewrite (rewrite workflow of 2026-11-30) from the paper as
# last built, and checks them against the built PDF and the sources. Run once, after
# scripts/check_paper.sh out/report results.json has built paper/main.pdf and paper/main.aux.
# Writes paper/rewrite/, which the public copy leaves out with the rest of paper/. The originals in
# paper/rewrite/ are the baseline for checking each rewritten chunk, so the script never overwrites them.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
if [ -e paper/rewrite/chunk-plan.md ]; then
  echo "FAIL paper/rewrite already holds a chunk plan, the baseline of the rewrite is never overwritten"; exit 1
fi
if [ ! -f paper/main.pdf ] || [ ! -f paper/main.aux ]; then
  echo "FAIL build the paper first (scripts/check_paper.sh out/report results.json)"; exit 1
fi
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
pdftotext -enc UTF-8 paper/main.pdf "$tmp/main.txt"
python3 -I tools/rewrite_chunks.py paper paper/rewrite "$(git rev-parse --short HEAD)"
python3 -I tools/rewrite_verify.py paper paper/rewrite "$tmp/main.txt"
