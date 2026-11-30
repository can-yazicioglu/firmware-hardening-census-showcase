"""Compare the in-process resolver with the official command line tool.

usage: validate_resolver.py <tree_dir> <tag> <target> [config_fragment...]

Runs kconfgen (package esp-idf-kconfig) the way the official CMake build does
and compares the configuration it writes with the result of src/idfconf.py
for the same release, target and fragments. Prints the number of symbols
compared and every difference. Exit code 1 on any difference.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import idfconf
import kcfg


def official(tree, tag, target, fragments):
    work = tempfile.mkdtemp(prefix="kconfgen_cli_")
    try:
        return run_official(tree, tag, target, fragments, work)
    finally:
        shutil.rmtree(work, ignore_errors=True)


def run_official(tree, tag, target, fragments, work):
    env = idfconf.build_env(tree, target, idfconf.version_of(tag), work)
    env_file = os.path.join(work, "config.env")
    with open(env_file, "w") as f:
        json.dump(env, f)
    out = os.path.join(work, "sdkconfig")
    cmd = [sys.executable, "-I", "-m", "kconfgen", "--list-separator=semicolon", "--kconfig", os.path.join(env["IDF_PATH"], "Kconfig"),
           "--env-file", env_file, "--dont-write-deprecated", "--output", "config", out]
    rename = os.path.join(env["IDF_PATH"], "sdkconfig.rename")
    if os.path.isfile(rename):
        cmd += ["--sdkconfig-rename", rename]
    for p in fragments:
        cmd += ["--defaults", os.path.abspath(p)]
    clean = {k: v for k, v in os.environ.items() if k not in idfconf.ENV_KEYS}
    r = subprocess.run(cmd, cwd=env["IDF_PATH"], env=clean, capture_output=True, text=True, timeout=300, check=False)
    if r.returncode != 0:
        sys.exit(f"official tool failed: {r.stderr[-800:]}")
    with open(out, encoding="utf-8", errors="replace") as f:
        values, _header = kcfg.parse_text(f.read())
    return values


def compare(tree, tag, target, fragments):
    cli = official(tree, tag, target, fragments)
    texts = []
    for p in fragments:
        with open(p, encoding="utf-8", errors="replace") as f:
            texts.append(f.read())
    mine = idfconf.Tree(tree, target, idfconf.version_of(tag)).resolve(texts)
    diffs = []
    for name, value in cli.items():
        if name not in mine:
            diffs.append((name, value, "missing in resolver"))
            continue
        mv = mine[name][0]
        if value.strip('"') != mv and not (value == "n" and mv in ("n", "")):
            diffs.append((name, value, mv))
    # a visible switch that the official file does not mention must be absent from it for a reason
    for name, (value, visible) in mine.items():
        if name not in cli and visible and value not in ("", "n"):
            diffs.append((name, "not written by the official tool", value))
    return len(cli), diffs


def main():
    tree, tag, target = sys.argv[1:4]
    n, diffs = compare(tree, tag, target, sys.argv[4:])
    for d in diffs[:40]:
        print("DIFF", d)
    print(f"{tag} {target} fragments {len(sys.argv) - 4}: symbols written by the official tool {n}, differences {len(diffs)}")
    return 1 if diffs else 0


if __name__ == "__main__":
    sys.exit(main())
