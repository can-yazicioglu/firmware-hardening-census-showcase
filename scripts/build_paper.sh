#!/usr/bin/env bash
# Build the paper from the analysis output. Every number comes from the report's numbers.json.
# usage: build_paper.sh REPORT_DIR [--partial]
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
report="${1:?report directory}"
shift
mkdir -p paper/figures
rm -f paper/figures/*.pdf paper/figures/*.png
cp "$report"/figures/*.pdf paper/figures/
python3 -I tools/make_bib.py paper/references.json paper/references.bib docs/reference-checks.md
extras=(--extra cat=catalogue/esp-idf.summary.json --extra zref=catalogue/zephyr.json
  --extra res=out/analysis/resolver_selftest.json --extra cov=out/analysis/coverage.json
  --extra board=out/analysis/explore_board_files.json)
if [ -f out/analysis/old_tools.json ]; then extras+=(--extra oldtools=out/analysis/old_tools.json); fi
if [ -f out/analysis/explore_frame_gap.json ]; then extras+=(--extra gap=out/analysis/explore_frame_gap.json); fi
# the second rater of the catalogue, once a person has filled the sheet and it was compared
if [ -f out/second_rater/agreement.json ]; then extras+=(--extra rater2=out/second_rater/agreement.json); fi
# the hand check (part B section 9) exists once an independent reader has filled the sheet and it was compared
# (in this study an AI agent, with 20 of its rows confirmed by the owner, out/hand_check/spot.json)
if [ -f out/hand_check/agreement.json ]; then extras+=(--extra hand=out/hand_check/agreement.json); fi
if [ -f out/hand_check/spot.json ]; then extras+=(--extra handspot=out/hand_check/spot.json); fi
if [ -f out/analysis/explore_rater_items.json ]; then extras+=(--extra rateritems=out/analysis/explore_rater_items.json); fi
if [ -f out/analysis/explore_validation.json ]; then extras+=(--extra xval=out/analysis/explore_validation.json); fi
# the exploratory check of the defaults files that ESP-IDF build files name (second revision round, 2026-12-01)
if [ -f out/analysis/explore_selection.json ]; then extras+=(--extra xsel=out/analysis/explore_selection.json); fi
python3 -I tools/paper_numbers.py "$report/numbers.json" paper/numbers.tex "$@" "${extras[@]}"
# the official IEEE Access template, when it is unpacked in paper/template (fonts and class are not in git)
TPL="$ROOT/paper/template/ACCESS_latex_template_20260513"
if [ -f "$TPL/ieeeaccess.cls" ]; then
  export TEXINPUTS="$TPL:" TFMFONTS="$TPL:" T1FONTS="$TPL:" TEXFONTMAPS="$TPL:" ENCFONTS="$TPL:" BSTINPUTS="$TPL:"
fi
cd paper
latexmk -pdf -interaction=nonstopmode -halt-on-error -quiet main.tex > ../out/latex.log 2>&1 || { tail -40 ../out/latex.log; exit 1; }
grep -E "Warning|undefined" main.log | grep -v -E "Font shape|Underfull|Overfull" | head -20 || true
echo "built paper/main.pdf, $(pdfinfo main.pdf 2>/dev/null | awk '/Pages/ {print $2}') pages"
