#!/usr/bin/env python3
"""Hand check sample of part B, section 9: draw it, and later compare it.

usage: hand_check_sample.py draw <analysis_dir> <out_dir>
       hand_check_sample.py compare <out_dir>
       hand_check_sample.py spot <out_dir> <evidence.csv>
       hand_check_sample.py spot-compare <out_dir>

draw: a random sample of 100 included ESP-IDF projects and 50 included Zephyr
applications, drawn with the seed of the method (20261129). It writes two files:
  sheet.csv  what the rater sees: repository, directory and a link to the
             directory at the pinned commit, with empty columns for unit, class,
             target and release line. The pipeline's answers are not shown, so
             the rater reads the files without being led.
  key.csv    the pipeline's answers for the same rows.
compare: reads the filled sheet and the key and prints the agreement per column.
spot: when the sheet was filled by an independent reader that is not a person (an AI agent that
never saw the key), draws 20 of its rows with the seed of the method and writes spot.csv with the
reader's answers and evidence and empty columns for a person to confirm (ok) or correct each answer.
spot-compare: counts how many of those answers the person confirmed and writes spot.json.

How to fill the sheet: open the link, read the build file and the configuration
files of that directory, and the rest of the repository where it helps (README,
workflow files, platformio.ini, idf_component.yml), and write
  unit     yes when the directory is a buildable project of the framework
           (CMakeLists.txt that includes the framework's project file or calls
           find_package(Zephyr)), else no
  class    application or example_or_test (path parts that start with example,
           sample, demo, test, tutorial or template, or a repository that is a
           library or component, mean example_or_test)
  target   the chip the project builds for (ESP-IDF only), as anything in the
           repository names it, or unknown when nothing names a chip. Do not
           write the framework default when nothing names one.
  line     the ESP-IDF release line, for example 5.2, as anything in the
           repository names it (header of sdkconfig, dependencies.lock, a
           workflow file, README, idf_component.yml), or unknown
Blank and unknown cells are not counted. The comparison reports the target and
the line apart for the projects where the pipeline read them from a file and
where it inferred them (framework default, fingerprint or commit date), so the
check also measures the inference.
"""
import csv
import json
import os
import random
import sys

SEED = 20261129
N_ESP, N_ZEPHYR = 100, 50
COLUMNS = ["unit", "class", "target", "line"]


def draw(adir, out_dir):
    commits = {}
    with open(os.path.join(adir, "repos.jsonl")) as f:
        for line in f:
            r = json.loads(line)
            commits[r["repo"]] = r.get("commit")
    esp, zephyr = [], []
    with open(os.path.join(adir, "esp_items.jsonl")) as f:
        for line in f:
            r = json.loads(line)
            if "items" in r:
                esp.append({"framework": "esp-idf", "repo": r["repo"], "dir": r["dir"], "unit": "yes", "class": r["class"],
                            "target": r["target"], "line": r["line"], "target_rule": r["target_rule"], "line_rule": r["line_rule"]})
    with open(os.path.join(adir, "zephyr_apps.jsonl")) as f:
        for line in f:
            r = json.loads(line)
            zephyr.append({"framework": "zephyr", "repo": r["repo"], "dir": r["dir"], "unit": "yes", "class": r["class"], "target": "", "line": "",
                           "target_rule": "", "line_rule": ""})
    rng = random.Random(SEED)
    esp.sort(key=lambda r: (r["repo"], r["dir"]))
    zephyr.sort(key=lambda r: (r["repo"], r["dir"]))
    rows = rng.sample(esp, min(N_ESP, len(esp))) + rng.sample(zephyr, min(N_ZEPHYR, len(zephyr)))
    os.makedirs(out_dir, exist_ok=True)
    sheet_path, key_path = os.path.join(out_dir, "sheet.csv"), os.path.join(out_dir, "key.csv")
    with open(sheet_path, "w", newline="") as fs, open(key_path, "w", newline="") as fk:
        ws, wk = csv.writer(fs), csv.writer(fk)
        ws.writerow(["row", "framework", "repository", "directory", "link", *COLUMNS])
        wk.writerow(["row", *COLUMNS, "target_rule", "line_rule"])
        for i, r in enumerate(rows, 1):
            path = f"/tree/{commits.get(r['repo'])}/{r['dir']}" if commits.get(r["repo"]) else ""
            link = f"https://github.com/{r['repo']}{path}"
            ws.writerow([i, r["framework"], r["repo"], r["dir"] or "(root)", link, "", "", "", ""])
            wk.writerow([i, *(r[c] for c in COLUMNS), r["target_rule"], r["line_rule"]])
    n_esp = sum(r["framework"] == "esp-idf" for r in rows)
    print(f"sample drawn: {n_esp} ESP-IDF projects, {len(rows) - n_esp} Zephyr applications")


def compare(out_dir):
    with open(os.path.join(out_dir, "sheet.csv"), newline="") as f:
        sheet = {r["row"]: r for r in csv.DictReader(f)}
    with open(os.path.join(out_dir, "key.csv"), newline="") as f:
        key = {r["row"]: r for r in csv.DictReader(f)}
    result = {}
    stated = {"target": ("full_file", "fragment", "build_file", "target_fragment"), "line": ("header", "lock_file", "workflow_file")}
    for c in COLUMNS:
        rated = [k for k in key if sheet.get(k, {}).get(c, "").strip().lower() not in ("", "unknown") and key[k][c].strip()]
        pairs = [(sheet[k][c].strip().lower(), key[k][c].strip().lower()) for k in rated]
        agree = sum(a == b for a, b in pairs)
        result[c] = {"rated": len(pairs), "agree": agree, "agreement": agree / len(pairs) if pairs else None}
        if c in stated:
            for part, test in (("read_from_a_file", lambda k, c=c: key[k][c + "_rule"] in stated[c]),
                               ("inferred", lambda k, c=c: key[k][c + "_rule"] not in stated[c])):
                sub = [(sheet[k][c].strip().lower(), key[k][c].strip().lower()) for k in rated if test(k)]
                ok = sum(a == b for a, b in sub)
                result[c][part] = {"rated": len(sub), "agree": ok, "agreement": ok / len(sub) if sub else None}
    # direction of the disagreements: units the pipeline counted and the reader did not, and lines that the pipeline
    # placed later or earlier than the line the repository names
    yes_no = [k for k in key if sheet.get(k, {}).get("unit", "").strip().lower() == "no" and key[k]["unit"].strip().lower() == "yes"]
    no_yes = [k for k in key if sheet.get(k, {}).get("unit", "").strip().lower() == "yes" and key[k]["unit"].strip().lower() == "no"]
    result["unit"].update({"pipeline_yes_reader_no": len(yes_no), "pipeline_no_reader_yes": len(no_yes)})

    def version(text):
        parts = text.strip().split(".")
        return (int(parts[0]), int(parts[1])) if len(parts) >= 2 and parts[0].isdigit() and parts[1].isdigit() else None
    for part, test in (("read_from_a_file", lambda k: key[k]["line_rule"] in stated["line"]),
                       ("inferred", lambda k: key[k]["line_rule"] not in stated["line"])):
        newer = older = 0
        for k in key:
            a, b = version(sheet.get(k, {}).get("line", "")), version(key[k]["line"])
            if a and b and a != b and test(k):
                newer += b > a
                older += b < a
        result["line"][part].update({"pipeline_newer": newer, "pipeline_older": older})
    result["sample"] = {"esp_idf": sum(1 for r in sheet.values() if r["framework"] == "esp-idf"),
                        "zephyr": sum(1 for r in sheet.values() if r["framework"] == "zephyr")}
    with open(os.path.join(out_dir, "agreement.json"), "w") as f:
        json.dump(result, f, indent=1)
    print(json.dumps(result))


N_SPOT = 20


def spot(out_dir, evidence_path):
    with open(os.path.join(out_dir, "sheet.csv"), newline="") as f:
        rows = list(csv.DictReader(f))
    evidence = {}
    with open(evidence_path, newline="") as f:
        for e in csv.DictReader(f):
            evidence[(e["row"], e["column"])] = e["evidence"]
    filled = [r for r in rows if any(r[c].strip() for c in COLUMNS)]
    chosen = sorted(random.Random(SEED).sample(filled, min(N_SPOT, len(filled))), key=lambda r: int(r["row"]))
    with open(os.path.join(out_dir, "spot.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["row", "framework", "repository", "directory", "link"]
                   + [x for c in COLUMNS for x in (c, f"{c}_evidence", f"{c}_check")])
        for r in chosen:
            w.writerow([r["row"], r["framework"], r["repository"], r["directory"], r["link"]]
                       + [x for c in COLUMNS for x in (r[c], evidence.get((r["row"], c), ""), "")])
    print(f"spot check: {len(chosen)} rows in {out_dir}/spot.csv")


def spot_compare(out_dir):
    with open(os.path.join(out_dir, "spot.csv"), newline="") as f:
        rows = list(csv.DictReader(f))
    checked = agree = 0
    for r in rows:
        for c in COLUMNS:
            answer, check = r[c].strip().lower(), r[f"{c}_check"].strip().lower()
            if not answer or not check:
                continue
            checked += 1
            agree += check in ("ok", answer)
    res = {"rows": len(rows), "answers_checked": checked, "answers_confirmed": agree}
    with open(os.path.join(out_dir, "spot.json"), "w") as f:
        json.dump(res, f, indent=1)
    print(json.dumps(res))


def main():
    if sys.argv[1] == "draw":
        draw(sys.argv[2], sys.argv[3])
    elif sys.argv[1] == "compare":
        compare(sys.argv[2])
    elif sys.argv[1] == "spot":
        spot(sys.argv[2], sys.argv[3])
    elif sys.argv[1] == "spot-compare":
        spot_compare(sys.argv[2])
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
