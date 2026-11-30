"""Compare the resolver with the configuration generator that each old release shipped.

usage: validate_old_tools.py <history_dir> <baselines_summary.json> <old_python> <out.json> [tag ... | modern]

With "modern", the release lines from 5.1 are checked with the kconfgen module of the
esp-idf-kconfig version installed for old_python, as the build of those lines runs it.

The resolver (src/idfconf.py) uses today's esp-idf-kconfig 3.14.0 for every
release line. This check runs, for the release lines that ship their own
generator (tools/kconfig_new/confgen.py), that generator instead: the files of
tools/kconfig_new are taken from the release tag in the history repository, the
Kconfig library is the one the release used (its own copy in tools/kconfig_new,
or kconfiglib 13.7.1, which requirements.txt pins from 4.3, in the interpreter
given as old_python), and the environment file is the release's own template
config.env.in filled in the way its tools/cmake/kconfig.cmake fills it. Releases
before 4.0 have no template. Their generator is given the same variables with
--env, with IDF_CMAKE set to n because GNU Make was their stable build system
(the resolver does the same). Releases 2.0 to 3.0 ship no Python generator and
are not covered. Both tools resolve the framework defaults and the defaults with a small
fragment, for the ESP32 and one RISC-V or newer chip where the release has one,
and every symbol value that the old generator writes is compared.

Nothing from a collected project is used. Only official release files run.
Prints PASS or FAIL per case and writes a summary. Exit code 1 on any difference.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

if os.geteuid() == 0:
    sys.exit("refusing to run as root. Use scripts/as_census.sh")

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import idfconf
import kcfg

FRAGMENT = "CONFIG_COMPILER_STACK_CHECK_MODE_STRONG=y\nCONFIG_ESP_TLS_INSECURE=y\nCONFIG_ESP_TLS_SKIP_SERVER_CERT_VERIFY=y\nCONFIG_LOG_DEFAULT_LEVEL_WARN=y\n"
OTHER_CHIPS = ("esp32c3", "esp32s2")      # the first of these that a release supports is checked next to the ESP32 (targets from the baselines)
DEFAULT_TAGS = ("v3.1.7", "v3.2.5", "v3.3.6", "v4.0.4", "v4.1.4", "v4.2.5", "v4.3.7", "v4.4.8", "v5.0.9")
MODERN_TAGS = ("v5.1.7", "v5.2.8", "v5.3.6", "v5.4.5", "v5.5.6", "v6.0.3", "v6.1.1")


def git_show(repo, tag, path):
    r = subprocess.run(["git", "-C", repo, "show", f"{tag}:{path}"], capture_output=True, check=False)
    return r.stdout if r.returncode == 0 else None


def release_tools(repo, tag, dest):
    """The release's own tools/kconfig_new files (Python files and the env template) in dest."""
    r = subprocess.run(["git", "-C", repo, "ls-tree", "--name-only", tag, "tools/kconfig_new/"], capture_output=True, text=True, check=True)
    names = [p.rsplit("/", 1)[1] for p in r.stdout.split() if p.endswith((".py", ".in"))]
    for n in names:
        data = git_show(repo, tag, f"tools/kconfig_new/{n}")
        with open(os.path.join(dest, n), "wb") as f:
            f.write(data)
    return set(names)


def component_lists(tree, target):
    """Kconfig, Kconfig.projbuild and rename files of the components that the default build of the target holds."""
    env = idfconf.build_env(tree, target, "0.0", tempfile.mkdtemp(prefix="oldtools_env_"))
    shutil.rmtree(os.path.dirname(env["COMPONENT_KCONFIGS_SOURCE_FILE"]), ignore_errors=True)
    return tuple([p for p in env[k].split(";") if p] for k in ("COMPONENT_KCONFIGS", "COMPONENT_KCONFIGS_PROJBUILD", "COMPONENT_SDKCONFIG_RENAMES"))


def old_tool(tree, tag, target, fragments, repo, old_python, work):
    tools = os.path.join(work, "kconfig_new")
    os.makedirs(tools)
    names = release_tools(repo, tag, tools)
    kconfigs, projbuilds, renames = component_lists(tree, target)
    values = {"kconfigs": " ".join(kconfigs), "kconfig_projbuilds": " ".join(projbuilds), "sdkconfig_renames": " ".join(renames),
              "idf_target": target, "idf_path": tree, "idf_env_fpga": "", "kconfigs_path": os.path.join(work, "kconfigs.in"),
              "kconfigs_projbuild_path": os.path.join(work, "kconfigs_projbuild.in")}
    env_args = []
    if "config.env.in" in names:
        with open(os.path.join(tools, "config.env.in"), encoding="utf-8") as f:
            text = f.read()
        for k, v in values.items():
            text = text.replace("${" + k + "}", v)
        env_file = os.path.join(work, "config.env")
        with open(env_file, "w", encoding="utf-8") as f:
            f.write(text)
        env_args = ["--env-file", env_file]
        if "prepare_kconfig_files.py" in names and [int(x) for x in idfconf.version_of(tag).split(".")[:2]] < [5, 1]:
            subprocess.run([old_python, os.path.join(tools, "prepare_kconfig_files.py"), "--env-file", env_file], check=True, capture_output=True)
    else:
        # releases before 4.0: GNU Make was the stable build system, so IDF_CMAKE is n, as the resolver sets it
        for k, v in (("COMPONENT_KCONFIGS", values["kconfigs"]), ("COMPONENT_KCONFIGS_PROJBUILD", values["kconfig_projbuilds"]),
                     ("IDF_CMAKE", "n"), ("IDF_TARGET", target), ("IDF_PATH", tree)):
            env_args += ["--env", f"{k}={v}"]
    out = os.path.join(work, "sdkconfig.out")
    version = idfconf.version_of(tag)
    modern = [int(x) for x in version.split(".")[:2]] >= [5, 1]
    if modern:
        # from 5.1 the build runs the kconfgen module of the esp-idf-kconfig package with semicolon separated lists
        with open(os.path.join(tools, "config.env.in"), encoding="utf-8") as f:
            text = f.read()
        filled = {**values, "kconfigs": ";".join(kconfigs), "kconfig_projbuilds": ";".join(projbuilds), "sdkconfig_renames": ";".join(renames),
                  "idf_toolchain": "gcc"}
        for k, v in filled.items():
            text = text.replace("${" + k + "}", v)
        text = text.replace("$ENV{IDF_VERSION}", version)
        with open(env_args[1], "w", encoding="utf-8") as f:
            f.write(text)
        if "prepare_kconfig_files.py" in names:
            subprocess.run([old_python, os.path.join(tools, "prepare_kconfig_files.py"), "--list-separator=semicolon", "--env-file", env_args[1]],
                           check=True, capture_output=True)
        cmd = [old_python, "-m", "kconfgen", "--list-separator=semicolon", "--kconfig", os.path.join(tree, "Kconfig"),
               "--config", os.path.join(work, "sdkconfig"), "--env", "IDF_MINIMAL_BUILD=n"]
    else:
        cmd = [old_python, os.path.join(tools, "confgen.py"), "--kconfig", os.path.join(tree, "Kconfig"), "--config", os.path.join(work, "sdkconfig")]
    rename = os.path.join(tree, "sdkconfig.rename")
    if os.path.isfile(rename):
        cmd += ["--sdkconfig-rename", rename]
    for p in fragments:
        cmd += ["--defaults", p]
    cmd += [*env_args, "--output", "config", out]
    clean = {k: v for k, v in os.environ.items() if k not in idfconf.ENV_KEYS}
    if modern:
        clean["IDF_INIT_VERSION"] = version     # the build passes it in the process environment from 5.2
    else:
        clean["PYTHONPATH"] = tools
    r = subprocess.run(cmd, cwd=tree, env=clean, capture_output=True, text=True, timeout=600, check=False)
    if r.returncode != 0:
        raise RuntimeError(f"old generator failed: {r.stderr[-600:]}")
    with open(out, encoding="utf-8", errors="replace") as f:
        return kcfg.parse_text(f.read())[0]


def renames(tree, rename_files):
    """Old name to (new name, inverted) from the release's rename tables (root and component files)."""
    out = {}
    for path in [os.path.join(tree, "sdkconfig.rename"), *rename_files]:
        if not os.path.isfile(path):
            continue
        with open(path, encoding="utf-8", errors="replace") as f:
            for line in f:
                parts = line.split("#", 1)[0].split()
                if len(parts) == 2 and parts[0].startswith("CONFIG_"):
                    new = parts[1].lstrip("!")
                    out[parts[0][7:]] = (new.removeprefix("CONFIG_"), parts[1].startswith("!"))
    return out


def compare(old, mine, renamed=None):
    """Value differences. An old name that the old generator writes for backward compatibility is compared with
    the value of its new name (inverted where the rename table says so)."""
    diffs = []
    renamed = renamed or {}
    for name, value in old.items():
        if name not in mine and name in renamed and renamed[name][0] in mine:
            new, inverted = renamed[name]
            mv = mine[new][0]
            if inverted and mv in ("y", "n", ""):
                mv = "n" if mv == "y" else "y"
            if value.strip('"') != mv and not (value == "n" and mv in ("n", "")):
                diffs.append((name, value, f"{new}={mine[new][0]}"))
            continue
        if name not in mine:
            diffs.append((name, value, "missing in resolver"))
            continue
        mv = mine[name][0]
        if value.strip('"') != mv and not (value == "n" and mv in ("n", "")):
            diffs.append((name, value, mv))
    for name, (value, visible) in mine.items():
        if name not in old and visible and value not in ("", "n"):
            diffs.append((name, "not written by the old generator", value))
    return diffs


def main():
    hist, summary_path, old_python, out_json = sys.argv[1:5]
    tags = sys.argv[5:] or list(DEFAULT_TAGS)
    if tags == ["modern"]:
        tags = list(MODERN_TAGS)
    with open(summary_path) as f:
        release_targets = {t: sorted(v["targets"]) for t, v in json.load(f).items()}
    repo = os.path.join(hist, ".repo")
    tmp = tempfile.mkdtemp(prefix="oldtools_")
    frag = os.path.join(tmp, "fragment.defaults")
    with open(frag, "w") as f:
        f.write(FRAGMENT)
    summary = {"cases": 0, "cases_with_difference": 0, "symbols_compared": 0, "failed_to_run": [], "by_case": []}
    try:
        for tag in tags:
            tree = os.path.abspath(os.path.join(hist, tag))
            targets = release_targets[tag]
            chips = ["esp32", *[c for c in OTHER_CHIPS if c in targets][:1]]
            for target in chips:
                for fragments in ([], [frag]):
                    work = tempfile.mkdtemp(dir=tmp)
                    case = f"{tag} {target} fragments {len(fragments)}"
                    try:
                        old = old_tool(tree, tag, target, fragments, repo, old_python, work)
                    except (RuntimeError, subprocess.CalledProcessError, OSError) as e:
                        summary["failed_to_run"].append(f"{case}: {str(e)[:200]}")
                        print(f"FAIL {case}: the old generator did not run: {str(e)[:200]}")
                        continue
                    texts = []
                    for p in fragments:
                        with open(p, encoding="utf-8") as f:
                            texts.append(f.read())
                    t = idfconf.Tree(tree, target, idfconf.version_of(tag))
                    mine = t.resolve(texts)
                    t.close()
                    diffs = compare(old, mine, renames(tree, component_lists(tree, target)[2]))
                    summary["cases"] += 1
                    summary["symbols_compared"] += len(old)
                    summary["cases_with_difference"] += bool(diffs)
                    summary["by_case"].append({"case": case, "symbols": len(old), "differences": len(diffs), "first": diffs[:5]})
                    print(f"{'PASS' if not diffs else 'FAIL'} {case}: symbols {len(old)}, differences {len(diffs)} {diffs[:3] if diffs else ''}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    summary["lines_read"] = sorted({c["case"].split()[0] for c in summary["by_case"]}, key=lambda t: [int(x) for x in t.lstrip("v").split(".")])
    with open(out_json, "w") as f:
        json.dump(summary, f, indent=1)
    # an older esp-idf-kconfig cannot parse the syntax of newer release trees. That is recorded, not a failure.
    # A release's own generator that does not run is a failure.
    ok = summary["cases_with_difference"] == 0 and (tags == list(MODERN_TAGS) or not summary["failed_to_run"])
    print(f"{'PASS' if ok else 'FAIL'} old generators: cases {summary['cases']}, symbols compared {summary['symbols_compared']}, "
          f"cases with a difference {summary['cases_with_difference']}, cases this generator cannot read {len(summary['failed_to_run'])}, "
          f"lines read {' '.join(summary['lines_read'])}")
    return 0 if ok else 1


def combine(out_json, parts):
    """One summary for the paper: name=file pairs of the runs above."""
    res = {"runs": {}}
    for part in parts:
        name, path = part.split("=", 1)
        with open(path) as f:
            d = json.load(f)
        res["runs"][name] = {k: d[k] for k in ("cases", "symbols_compared", "cases_with_difference", "lines_read")}
    res["cases"] = sum(r["cases"] for r in res["runs"].values())
    res["symbols_compared"] = sum(r["symbols_compared"] for r in res["runs"].values())
    res["cases_with_difference"] = sum(r["cases_with_difference"] for r in res["runs"].values())
    res["lines_read"] = len({line for r in res["runs"].values() for line in r["lines_read"]})
    with open(out_json, "w") as f:
        json.dump(res, f, indent=1)
    print(f"old generators combined: cases {res['cases']}, symbols {res['symbols_compared']}, differences {res['cases_with_difference']}, "
          f"release lines read {res['lines_read']}")
    return 1 if res["cases_with_difference"] else 0


if __name__ == "__main__":
    sys.exit(combine(sys.argv[2], sys.argv[3:]) if sys.argv[1] == "combine" else main())
