"""Selftest of the configuration resolver (src/idfconf.py).

usage: selftest_resolver.py <history_dir> <baselines_dir>

1. Ground truth read by hand from the official Kconfig files must come out of the resolver.
2. Negative test: a tree whose chip capability file is removed must fail the same ground truth,
   which proves that the check can fail.
3. For every release and target that the official command line tool can parse (release 4.1 and
   later), the resolver must agree with it exactly, with and without a configuration fragment.
Exit code 1 on any failure.
"""
import json
import os
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import validate_resolver

import idfconf

# (release, target, symbol, expected value, expected visibility), each read from the official Kconfig text
TRUTH = [
    ("v5.5.6", "esp32c3", "ESP_SYSTEM_MEMPROT_FEATURE", "y", True),     # default "y", depends on SOC_MEMPROT_SUPPORTED
    ("v5.5.6", "esp32c3", "SECURE_BOOT", "n", True),                    # default n, the chip supports secure boot
    ("v5.5.6", "esp32", "ESP_SYSTEM_MEMPROT_FEATURE", "n", False),      # the ESP32 has no memory protection unit of this kind
    ("v5.5.6", "esp32", "COMPILER_STACK_CHECK_MODE_NONE", "y", True),   # default of the stack protector choice
    ("v3.3.6", "esp32", "SECURE_BOOT_ENABLED", "n", True),              # old name of the secure boot switch
    ("v6.1.1", "esp32c3", "ESP_SYSTEM_MEMPROT", "y", True),             # name of the switch since release 6
]
FRAGMENT = ("CONFIG_SECURE_BOOT=y\nCONFIG_SECURE_FLASH_ENC_ENABLED=y\nCONFIG_BT_ENABLED=y\n"
            "CONFIG_COMPILER_STACK_CHECK_MODE_STRONG=y\nCONFIG_ESP_TLS_INSECURE=y\n")


def main():
    hist, base = sys.argv[1:3]
    bad = 0
    cache = {}
    for tag, target, sym, value, visible in TRUTH:
        key = (tag, target)
        if key not in cache:
            cache[key] = idfconf.Tree(os.path.join(hist, tag), target, idfconf.version_of(tag)).resolve()
        got = cache[key].get(sym)
        ok = got == (value, visible)
        bad += not ok
        print(f"{'PASS' if ok else 'FAIL'} truth {tag} {target} {sym} expected {(value, visible)} got {got}")

    # negative test on a copy without the chip capability file
    tmp = tempfile.mkdtemp(prefix="selftest_tree_")
    broken = os.path.join(tmp, "v5.5.6")
    shutil.copytree(os.path.join(hist, "v5.5.6"), broken, ignore=shutil.ignore_patterns("Kconfig.soc_caps.in", "docs", "examples"))
    got = idfconf.Tree(broken, "esp32c3", "5.5.6").resolve().get("ESP_SYSTEM_MEMPROT_FEATURE")
    ok = got != ("y", True)
    bad += not ok
    print(f"{'PASS' if ok else 'FAIL'} negative test: without the capability file the switch resolves to {got}, so the truth check can fail")
    shutil.rmtree(tmp)

    with open(os.path.join(base, "summary.json")) as f:
        summary = json.load(f)
    frag = tempfile.NamedTemporaryFile("w", suffix=".defaults", delete=False)  # noqa: SIM115
    frag.write(FRAGMENT)
    frag.close()
    cases = compared = differing = combos = 0
    lines_checked = []
    for tag, info in sorted(summary.items(), key=lambda kv: [int(x) for x in kv[0].lstrip("v").split(".")]):
        if [int(x) for x in tag.lstrip("v").split(".")][:2] < [4, 1]:
            continue
        lines_checked.append(tag)
        for target in sorted(info["targets"]):
            combos += 1
            for fragments in ([], [frag.name]):
                n, diffs = validate_resolver.compare(os.path.join(hist, tag), tag, target, fragments)
                cases += 1
                compared += n
                if diffs:
                    differing += 1
                    print(f"FAIL official tool differs for {tag} {target} with {len(fragments)} fragment: {diffs[:3]}")
    os.remove(frag.name)
    bad += differing
    print(f"{'PASS' if not differing else 'FAIL'} official tool agreement: cases {cases}, symbols compared {compared}, cases with a difference {differing}")
    summary = os.environ.get("RESOLVER_SELFTEST_SUMMARY")
    if summary:
        with open(summary, "w") as f:
            json.dump({"cases": cases, "release_target_combinations": combos, "first_line_checked": lines_checked[0] if lines_checked else None,
                       "lines_checked": len(lines_checked), "symbols_compared": compared, "cases_with_difference": differing,
                       "truth_checks": len(TRUTH)}, f)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
