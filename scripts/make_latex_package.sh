#!/usr/bin/env bash
# make_latex_package.sh OUTZIP
# Builds the LaTeX package of the paper that the owner uploads to the journal or to Overleaf: the class,
# fonts, logos and bst of the official IEEE Access template (paper/template, restored by
# scripts/restore_outputs.sh, not in git), and main.tex, numbers.tex, references.bib, sections/, figures/
# and main.pdf of paper/. It compiles the package from scratch in a temporary folder (pdflatex, bibtex,
# pdflatex twice) and checks that its text equals the text of paper/main.pdf before it writes the zip.
# The zip holds the files at its top level (the journal's form asks for one archive and for the main file),
# and main.bbl, the bibliography as BibTeX wrote it, so that the source also compiles without BibTeX.
# Run scripts/check_paper.sh out/report results.json first, so that paper/main.pdf is current.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OUT="$(realpath -m "${1:?usage: make_latex_package.sh OUTZIP}")"
TPL="$ROOT/paper/template/ACCESS_latex_template_20260513"
[ -d "$TPL" ] || { echo "FAIL the IEEE Access template is missing: run scripts/restore_outputs.sh"; exit 2; }
[ -f "$ROOT/paper/main.pdf" ] || { echo "FAIL paper/main.pdf is missing: run scripts/check_paper.sh first"; exit 2; }
T="$(mktemp -d)"
trap 'rm -rf "$T"' EXIT
D="$T/secure-by-default-paper"
mkdir -p "$D/figures"
# the template's support files, without its example article and example pictures
find "$TPL" -maxdepth 1 -type f ! -name 'access.*' ! -name 'author*.png' ! -name 'equation3.png' ! -name 'fig1.png' -exec cp {} "$D/" \;
cp -r "$ROOT/paper/sections" "$D/sections"
cp "$ROOT"/paper/figures/*.pdf "$D/figures/"
cp "$ROOT/paper/main.tex" "$ROOT/paper/numbers.tex" "$ROOT/paper/references.bib" "$D/"
cat > "$D/README.txt" <<'EOF'
Secure by Default? A Census of Security Hardening Configuration in Open-Source ESP-IDF and Zephyr Firmware

LaTeX source of the paper as prepared for submission to IEEE Access.

Build: pdflatex main, bibtex main, pdflatex main, pdflatex main. In Overleaf, upload this zip (New Project,
Upload Project) and compile with pdfLaTeX.

Files: main.tex is the main file. The sections are in sections/, the figures in figures/. numbers.tex holds
every number of the text, generated from the analysis output, so a number is changed there and not in the
text. references.bib holds the references, and main.bbl is the bibliography that BibTeX wrote from it with
IEEEtran.bst, so the source also compiles without BibTeX. The class ieeeaccess.cls and its fonts, logos and
style files come from the official IEEE Access LaTeX template of 13 May 2026. main.pdf is the compiled paper.

The AI use declaration is in the Acknowledgment, the Figure 1 caption, the Software subsection (IV-H),
and the relevant validation and Reliability passages. The author wrote the manuscript text. Figure 1
is the only retained Claude-generated content.
EOF
( cd "$D" && pdflatex -interaction=nonstopmode main >/dev/null && bibtex main >/dev/null \
  && pdflatex -interaction=nonstopmode main >/dev/null && pdflatex -interaction=nonstopmode main >/dev/null ) \
  || { echo "FAIL the package does not compile"; exit 1; }
pdftotext "$D/main.pdf" "$T/package.txt"
pdftotext "$ROOT/paper/main.pdf" "$T/repo.txt"
if ! diff -q "$T/package.txt" "$T/repo.txt" >/dev/null; then
  echo "FAIL the package's text differs from paper/main.pdf (is paper/main.pdf current?)"; diff "$T/package.txt" "$T/repo.txt" | head -20; exit 1
fi
echo "PASS the package compiles from scratch to the text of paper/main.pdf ($(pdfinfo "$D/main.pdf" | grep Pages | tr -s ' '))"
cp "$ROOT/paper/main.pdf" "$D/main.pdf"
rm -f "$D"/main.aux "$D"/main.blg "$D"/main.log "$D"/main.out
rm -f "$OUT"
( cd "$D" && zip -qr "$OUT" . )
echo "package: $OUT ($(du -h "$OUT" | cut -f1), $(unzip -Z1 "$OUT" | grep -vc '/$') files)"
