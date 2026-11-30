#!/usr/bin/env bash
# Style check for prose. No em dashes, no en dashes and no semicolons in
# Markdown text (outside fenced code blocks and inline code), in the paper
# (outside comments and math) or in code comments. Code itself may use semicolons.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
python3 -I - <<'EOF'
import pathlib
import re
import sys

EM, EN = chr(0x2014), chr(0x2013)
bad = []
for p in sorted(pathlib.Path(".").rglob("*")):
    parts = p.parts
    if not p.is_file() or parts[0] in ("third_party", "data", "out", ".git", ".agent", ".ruff_cache"):
        continue
    if parts[:2] == ("paper", "template"):
        continue      # the journal's own template package, not our prose (git ignored)
    if p.suffix == ".md":
        fenced = False
        for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            if line.lstrip().startswith("```"):
                fenced = not fenced
                continue
            if fenced:
                continue
            text = re.sub(r"`[^`]*`", "", line)          # drop inline code
            text = re.sub(r"https?://\S+", "", text)     # drop URLs
            if EM in text or EN in text or ";" in text:
                bad.append(f"{p}:{n}: {line.strip()[:90]}")
    elif p.suffix == ".tex" and p.name != "numbers.tex":
        # paper prose: no dash characters, no TeX dashes (-- and ---) outside math, no semicolons outside comments
        for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            text = re.split(r"(?<!\\)%", line, maxsplit=1)[0]     # an escaped percent sign is text, not a comment
            text = re.sub(r"\\(url|href|sym|texttt)\{[^}]*\}", "", text)
            text = re.sub(r"\$[^$]*\$", "", text)
            if EM in text or EN in text or "--" in text or ";" in text:
                bad.append(f"{p}:{n}: {line.strip()[:90]}")
    elif p.suffix in (".py", ".sh", ".yml", ".yaml", ".toml") or p.name == "Dockerfile":
        text_all = p.read_text(encoding="utf-8")
        for n, line in enumerate(text_all.splitlines(), 1):
            if EM in line or EN in line:
                bad.append(f"{p}:{n}: dash character in code file")
            stripped = line.strip()
            if stripped.startswith("#") and not stripped.startswith("#!") and ";" in stripped:
                bad.append(f"{p}:{n}: semicolon in comment")
            elif "  # " in line:
                code, comment = line.split("  # ", 1)
                # a real trailing comment starts outside any string: the code before it has balanced quotes
                if code.count(chr(34)) % 2 == 0 and code.count(chr(39)) % 2 == 0 and ";" in comment:
                    bad.append(f"{p}:{n}: semicolon in a trailing comment")
        if p.suffix == ".py":
            # docstrings are prose too: module, class and function docstrings of the file
            import ast
            for node in ast.walk(ast.parse(text_all)):
                if isinstance(node, (ast.Module, ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)):
                    doc = ast.get_docstring(node, clean=False)
                    if doc and ";" in re.sub(r"`[^`]*`", "", doc):
                        bad.append(f"{p}: semicolon in the docstring of {getattr(node, 'name', 'the module')}")
if bad:
    print("\n".join(bad))
    print(f"FAIL prose style: {len(bad)} hit(s)")
    sys.exit(1)
print("PASS prose style: no em dash, en dash or semicolon in prose")
EOF
