"""Compute the default configuration of every scanned ESP-IDF release for every chip target.

usage: build_baselines.py <history_dir> <out_dir>

For each release directory and each known chip target the Kconfig tree is
parsed with src/idfconf.py and resolved with no project input. A target counts
as supported by a release when the tree parses and the symbol IDF_TARGET_<NAME>
is y. Releases before 4.0 have no target symbol and support the ESP32 only.
The result per release and target is a JSON file of {symbol: [value, visible]}.
A summary with every failure is written to <out_dir>/summary.json.
"""
import json
import os
import re
import sys
import traceback

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import idfconf


def version_key(tag):
    return [int(x) for x in re.findall(r"\d+", tag)]


def main():
    hist, out_dir = sys.argv[1:3]
    tags = sorted((t for t in os.listdir(hist) if t.startswith("v") and os.path.isdir(os.path.join(hist, t))), key=version_key)
    summary = {}
    for tag in tags:
        tree = os.path.join(hist, tag)
        done, failed = {}, {}
        for target in sorted(idfconf.TARGET_NAMES - {"linux", "esp8684"}):
            try:
                values = idfconf.Tree(tree, target, idfconf.version_of(tag)).resolve()
            except Exception as e:  # noqa: BLE001  every failure is recorded with its reason
                failed[target] = f"{type(e).__name__}: {str(e)[:160]}"
                if os.environ.get("BASELINE_TRACE"):
                    traceback.print_exc()
                continue
            flag = values.get("IDF_TARGET_" + target.upper())
            if flag is None and version_key(tag) < [4] and target == "esp32":
                flag = ("y", False)
            if not flag or flag[0] != "y":
                failed[target] = "target symbol is not y in this release"
                continue
            os.makedirs(os.path.join(out_dir, tag), exist_ok=True)
            with open(os.path.join(out_dir, tag, target + ".json"), "w") as f:
                json.dump(values, f, sort_keys=True)
            done[target] = len(values)
        summary[tag] = {"targets": done, "not_supported_or_failed": failed}
        print(tag, "targets", sorted(done), "| failed", {k: v[:70] for k, v in failed.items() if "target symbol" not in v})
    with open(os.path.join(out_dir, "summary.json"), "w") as f:
        json.dump(summary, f, indent=1, sort_keys=True)


if __name__ == "__main__":
    main()
