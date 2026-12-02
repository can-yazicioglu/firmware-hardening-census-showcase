"""Selftest of the whole analysis pipeline with planted ground truth (rule 3.21).

usage: selftest_pipeline.py <history_dir> <baselines_dir> <resolved_catalogue.json> <renames.json> <release_dates.json> <venv_python> <zephyr.json>

Builds a small synthetic collection in a temporary directory, stored exactly as
the collector stores real repositories, with settings that are known in advance.
Runs the three analysis stages on it and compares the results with the values
worked out by hand below. Projects without a planted setting must show no
departure at all. A negative test proves that the comparison can fail.
Two planted projects of 2026-12-02 check the corrected rule for the defaults file of a chip target: it is read
next to a base file that exists, also an empty one, and not read when the base file is missing. A second run of
stage 2 with the frozen rule shows that the check can fail.
This is deliberate fault injection in test data. No real repository is involved.
"""
import collections
import gzip
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile

if os.geteuid() == 0:
    sys.exit("refusing to run as root. Use scripts/as_census.sh")

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "src"))
import fetch  # noqa: E402  only its storage helpers are used
import redact  # noqa: E402

CMAKE = b"cmake_minimum_required(VERSION 3.16)\ninclude($ENV{IDF_PATH}/tools/cmake/project.cmake)\nproject(%s)\n"


def blob_sha(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data, usedforsecurity=False).hexdigest()


class Collection:
    def __init__(self, root):
        self.root = root
        self.records, self.facts, self.hits = [], {}, {}
        os.makedirs(os.path.join(root, "repos"))

    def add(self, repo, files, commit_date="2025-10-01T10:00:00+00:00", first_commit="2025-01-01T10:00:00+00:00", ok=True, framework_root=None,
            owner_type="User", n_commits=20, n_authors=2, query="E1"):
        """files: {path: bytes}. Stores them the way src/fetch.py does."""
        self.hits.setdefault(query, []).append({"repo": repo, "repo_id": len(self.records) + 1, "fork": False, "owner_type": owner_type,
                                                "path": "CMakeLists.txt", "sha": "0" * 40})
        rec = {"repo": repo, "ok": ok, "t": "2026-11-29T00:00:00Z"}
        if not ok:
            rec["error"] = "clone: planted failure"
            self.records.append(rec)
            return
        dirs_ms = {p.rpartition("/")[0] + ("/" if p.rpartition("/")[0] else "") for p in files if p.rsplit("/", 1)[-1].startswith("sdkconfig")}
        dirs_ms |= {("/" + p).split("/main/", 1)[0].lstrip("/") + ("/" if ("/" + p).split("/main/", 1)[0].lstrip("/") else "")
                    for p in files if "/main/" in "/" + p}
        listed, wanted = [], []
        for path, data in sorted(files.items()):
            sha = blob_sha(data)
            listed.append((path, sha))
            kind = fetch.kind_of(path, dirs_ms)
            if not kind:
                continue
            wanted.append([path, sha, kind])
            if kind in ("sdkconfig", "conf"):
                text, n_cfg, n_red = redact.filter_config(data)
                self.facts[sha] = {"k": kind, "cfg_lines": n_cfg, "redacted": n_red}
                if n_cfg:
                    fetch.store_blob(self.root, sha, text)
            elif kind in ("cmake", "makefile", "ci", "platformio.ini"):
                self.facts[sha] = {"k": kind, **fetch.summarise(kind, data)}
            else:
                self.facts[sha] = {"k": kind}
                fetch.store_blob(self.root, sha, fetch.scrub_text(data))
        fetch.write_tree(self.root, repo, listed)
        rec.update({"commit": hashlib.sha1(repo.encode(), usedforsecurity=False).hexdigest(), "commit_date": commit_date, "n_files": len(files),
                    "framework_root": framework_root, "files": wanted, "n_commits": n_commits, "first_commit": first_commit, "n_authors": n_authors,
                    "history_truncated": False, "paths_truncated": False, "n_dropped_limit": 0})
        self.records.append(rec)

    def write(self):
        with open(os.path.join(self.root, "repos", "part-1.jsonl"), "w") as f:
            f.writelines(json.dumps(r) + "\n" for r in self.records)
        with open(os.path.join(self.root, "facts.jsonl"), "w") as f:
            f.writelines(json.dumps({"sha": s, **d}) + "\n" for s, d in self.facts.items())
        for q, items in self.hits.items():
            os.makedirs(os.path.join(self.root, "enum", q), exist_ok=True)
            with open(os.path.join(self.root, "enum", q, "hits.jsonl"), "w") as f:
                f.write(json.dumps({"lo": 0, "hi": 1, "extra": "", "page": 1, "order": None, "total": len(items), "items": items}) + "\n")


def run(cmd, env=None):
    r = subprocess.run(cmd, capture_output=True, text=True, check=False, cwd=ROOT, env=None if env is None else {**os.environ, **env})
    if r.returncode != 0:
        sys.exit(f"stage failed: {' '.join(cmd[:4])}\n{r.stdout[-600:]}\n{r.stderr[-1200:]}")
    return r.stdout


def close(a, b):
    return a is not None and abs(a - b) < 1e-9


def main():
    history, baselines, cat_path, renames, dates, venv, zephyr_ref = sys.argv[1:8]
    tmp = tempfile.mkdtemp(prefix="selftest_pipeline_")
    census, adir, up = (os.path.join(tmp, d) for d in ("census", "analysis", "upstream"))
    os.makedirs(adir)
    os.makedirs(up)
    shutil.copy(dates, os.path.join(adir, "release_dates.json"))

    # a genuine full configuration with three planted protections, written by the framework's own library
    frag = os.path.join(tmp, "planted.defaults")
    with open(frag, "w") as f:
        f.write("CONFIG_SECURE_BOOT=y\nCONFIG_SECURE_FLASH_ENC_ENABLED=y\nCONFIG_COMPILER_STACK_CHECK_MODE_STRONG=y\n")
    full = os.path.join(tmp, "sdkconfig")
    run([venv, "-I", "tools/make_full_config.py", os.path.join(history, "v5.5.6"), "v5.5.6", "esp32", full, frag])
    with open(full, "rb") as f:
        full_bytes = f.read()
    # a file written by release 6 keeps the old name of the merged switch in its compatibility section
    frag6 = os.path.join(tmp, "planted6.defaults")
    with open(frag6, "w") as f:
        f.write('CONFIG_IDF_TARGET="esp32c6"\n')
    full6 = os.path.join(tmp, "sdkconfig6")
    run([venv, "-I", "tools/make_full_config.py", os.path.join(history, "v6.0.3"), "v6.0.3", "esp32c6", full6, frag6])
    with open(full6, "rb") as f:
        full6_bytes = f.read() + b"CONFIG_ESP_SYSTEM_PMP_IDRAM_SPLIT=y\n"

    c = Collection(census)
    secure = {"CMakeLists.txt": CMAKE % b"secure_app", "main/main.c": b"int app_main(void) { return 1; }\n", "sdkconfig": full_bytes}
    c.add("alice/secure-app", secure, first_commit="2024-01-01T10:00:00+00:00")
    c.add("bob/insecure-app", {
        "CMakeLists.txt": CMAKE % b"insecure_app", "main/app.c": b"void app_main(void) {}\n",
        "sdkconfig.defaults": b"CONFIG_ESP_TLS_INSECURE=y\nCONFIG_ESP_TLS_SKIP_SERVER_CERT_VERIFY=y\nCONFIG_ESP_HTTPS_OTA_ALLOW_HTTP=y\n",
        "dependencies.lock": b"dependencies:\n  idf:\n    source:\n      type: idf\n    version: 5.1.2\nmanifest_hash: abc\ntarget: esp32\nversion: 2.0.0\n"})
    c.add("carol/plain", {"CMakeLists.txt": CMAKE % b"plain", "main/x.c": b"void app_main(void) { int plain; }\n"}, commit_date="2023-01-15T10:00:00+00:00",
          first_commit="2022-12-20T10:00:00+00:00")
    copy = {"hello_world/CMakeLists.txt": CMAKE % b"hello_world", "hello_world/main/hello.c": b"void app_main(void) { /* upstream */ }\n",
            "hello_world/main/CMakeLists.txt": b"idf_component_register(SRCS hello.c)\n"}
    c.add("dave/idf-examples-copy", copy)
    c.add("erin/copy-of-alice", dict(secure), first_commit="2025-06-01T10:00:00+00:00")
    c.add("frank/esp8266-thing", {"CMakeLists.txt": CMAKE % b"old_chip", "main/y.c": b"void app_main(void) { int y; }\n",
                                  "sdkconfig.defaults": b"CONFIG_ESP8266_XTAL_FREQ_26=y\n"})
    c.add("bob/second", {"examples/demo1/CMakeLists.txt": CMAKE % b"demo1", "examples/demo1/main/d.c": b"void app_main(void) { int d; }\n",
                         "examples/demo1/sdkconfig.defaults": b"CONFIG_COMPILER_STACK_CHECK_MODE_NORM=y\n",
                         "firmware/CMakeLists.txt": CMAKE % b"firmware", "firmware/main/f.c": b"void app_main(void) { int f; }\n"},
          commit_date="2024-03-01T10:00:00+00:00", first_commit="2024-02-01T10:00:00+00:00")
    c.add("gina/c3-device", {"CMakeLists.txt": b'cmake_minimum_required(VERSION 3.16)\nset(IDF_TARGET "esp32c3" CACHE STRING "ESP-IDF target")\n'
                                               b"include($ENV{IDF_PATH}/tools/cmake/project.cmake)\nproject(c3)\n",
                             "main/g.c": b"void app_main(void) { int g; }\n",
                             ".github/workflows/build.yml": b"jobs:\n  build:\n    container: espressif/idf:v5.3.1\n"}, owner_type="Organization")
    c.add("kim/c6-new", {"CMakeLists.txt": CMAKE % b"c6new", "main/k.c": b"void app_main(void) { int k; }\n", "sdkconfig": full6_bytes})
    c.add("olga/only-in-second-frame", {"CMakeLists.txt": CMAKE % b"second", "main/o.c": b"void app_main(void) { int o; }\n",
                                        "sdkconfig.defaults": b"CONFIG_SECURE_BOOT=y\n"}, query="E3")
    # an older copy of a first frame project in a repository that only the second frame found: the first frame copy
    # must stay in the population (duplicates are found within the population only)
    fresh = {"CMakeLists.txt": CMAKE % b"fresh", "main/z.c": b"void app_main(void) { int fresh; }\n"}
    c.add("zoe/fresh", fresh, first_commit="2025-05-01T10:00:00+00:00")
    c.add("paul/older-copy-of-zoe", dict(fresh), first_commit="2021-01-01T10:00:00+00:00", query="E3")
    # a setting written only in the defaults file for the chip target is explicit too. The build reads that file only
    # next to a base file that exists, and an empty base file is enough (it has no stored content, only its path)
    c.add("quinn/c3-target-fragment", {"CMakeLists.txt": b'cmake_minimum_required(VERSION 3.16)\nset(IDF_TARGET "esp32c3")\n'
                                                         b"include($ENV{IDF_PATH}/tools/cmake/project.cmake)\nproject(q3)\n",
                                       "main/q.c": b"void app_main(void) { int q; }\n",
                                       "sdkconfig.defaults": b"# common defaults: none\n",
                                       "sdkconfig.defaults.esp32c3": b"CONFIG_COMPILER_STACK_CHECK_MODE_NORM=y\n"})
    # the same target file without any base file: the build does not read it (corrected on 2026-12-02)
    c.add("rita/c3-target-file-only", {"CMakeLists.txt": b'cmake_minimum_required(VERSION 3.16)\nset(IDF_TARGET "esp32c3")\n'
                                                         b"include($ENV{IDF_PATH}/tools/cmake/project.cmake)\nproject(r3)\n",
                                       "main/r.c": b"void app_main(void) { int r; }\n",
                                       "sdkconfig.defaults.esp32c3": b"CONFIG_COMPILER_STACK_CHECK_MODE_NORM=y\n"})
    c.add("henry/esp-idf-mirror", {"CMakeLists.txt": b"# framework root\n"}, framework_root="esp")
    zcmake = (b"cmake_minimum_required(VERSION 3.20.0)\nfind_package(Zephyr REQUIRED HINTS $ENV{ZEPHYR_BASE})\n"
              b"project(%s)\ntarget_sources(app PRIVATE src/main.c)\n")
    c.add("zed/zapp", query="Z1", files={"CMakeLists.txt": zcmake % b"zapp", "src/main.c": b"int main(void) { return 0; }\n",
                       "prj.conf": b"CONFIG_STACK_CANARIES=y\nCONFIG_BT_USE_DEBUG_KEYS=y\nCONFIG_SHELL=y\nCONFIG_TEST_RANDOM_GENERATOR=y\n"
                                   b"CONFIG_BOOTLOADER_MCUBOOT=y\n"})
    c.add("yan/zclean", query="Z1", files={"CMakeLists.txt": zcmake % b"zclean", "src/main.c": b"int main(void) { return 2; }\n",
                                           "prj.conf": b"CONFIG_GPIO=y\n"})
    c.add("ivy/broken", {}, ok=False)
    c.write()
    with open(os.path.join(up, "planted.blobs.txt"), "w") as f:
        f.writelines(blob_sha(d) + "\n" for d in copy.values())

    run(["python3", "-I", "src/tables.py", census, up, adir])
    run([venv, "-I", "src/effective.py", census, adir, history, baselines, cat_path, renames])
    # the rule frozen before the analysis, for the negative test of the target file rule (it writes esp_items_frozen.jsonl)
    run([venv, "-I", "src/effective.py", census, adir, history, baselines, cat_path, renames],
        env={"EFFECTIVE_FROZEN_TARGET_FILES": "1", "EFFECTIVE_SUFFIX": "_frozen"})
    run(["python3", "-I", "src/estimate.py", adir, cat_path, baselines])
    run(["python3", "-I", "src/zephyr_explicit.py", census, adir, zephyr_ref])
    with open(os.path.join(adir, "zephyr_results.json")) as f:
        zres = json.load(f)
    with open(os.path.join(adir, "stage1.json")) as f:
        s1 = json.load(f)
    with open(os.path.join(adir, "stage2.json")) as f:
        s2 = json.load(f)
    with open(os.path.join(adir, "results.json")) as f:
        res = json.load(f)
    proj = {}
    with open(os.path.join(adir, "esp_items.jsonl")) as f:
        for line in f:
            r = json.loads(line)
            proj[f"{r['repo']}:{r['dir']}"] = r

    frozen = {}
    with open(os.path.join(adir, "esp_items_frozen.jsonl")) as f:
        for line in f:
            r = json.loads(line)
            frozen[f"{r['repo']}:{r['dir']}"] = r

    def dep(key, iid):
        return proj[key]["items"][iid][4]

    def state(key, iid):
        return proj[key]["items"][iid][0]

    clean = ("carol/plain:", "bob/second:firmware", "gina/c3-device:", "zoe/fresh:", "rita/c3-target-file-only:")
    with open(os.path.join(adir, "projects.jsonl")) as f:
        status = {f"{p['repo']}:{p['dir']}": p["status"] for p in map(json.loads, f)}
    checks = collections.OrderedDict([
        ("stage 1: eighteen repositories recorded, one failed, one framework copy", (s1["repositories_recorded"], s1["repositories_failed"],
                                                                                       s1["repositories_excluded_framework_copy"]) == (18, 1, 1)),
        ("stage 1: fifteen projects found, one upstream copy, one duplicate, two only in the second frame, eleven included",
         (s1["projects_esp_found"], s1["projects_esp_upstream_copy"], s1["projects_esp_duplicate"], s1["projects_esp_second_frame_only"],
          s1["projects_esp_included"]) == (15, 1, 1, 2, 11)),
        ("stage 1: the later copy is the duplicate, not the original", "alice/secure-app:" in proj and "erin/copy-of-alice:" not in proj),
        ("stage 1: an older copy outside the first frame does not remove the population's copy",
         (status["zoe/fresh:"], status["paul/older-copy-of-zoe:"], "zoe/fresh:" in proj) == ("included", "second_frame_only", True)),
        ("stage 2: one foreign variant, strata two full, three fragments, five none",
         (s2.get("foreign_esp8266_symbol"), s2.get("evaluated_full"), s2.get("evaluated_fragments"), s2.get("evaluated_none")) == (1, 2, 3, 5)),
        ("stage 2: a setting written only in the defaults file for the chip target is applied and explicit, next to an empty base file",
         (proj["quinn/c3-target-fragment:"]["target"], proj["quinn/c3-target-fragment:"]["items"]["M1"][0],
          proj["quinn/c3-target-fragment:"]["items"]["M1"][4], "M1" in proj["quinn/c3-target-fragment:"]["explicit"],
          "target_files_without_base" in proj["quinn/c3-target-fragment:"]) == ("esp32c3", "normal", "hardening", True, False)),
        ("stage 2: a target file without its base file is not read, and the project is recorded with it",
         (proj["rita/c3-target-file-only:"]["stratum"], proj["rita/c3-target-file-only:"]["target"], state("rita/c3-target-file-only:", "M1"),
          dep("rita/c3-target-file-only:", "M1"), proj["rita/c3-target-file-only:"].get("target_files_without_base"),
          proj["rita/c3-target-file-only:"]["sdkconfig_files_not_used"])
         == ("none", "esp32c3", "none", "none", ["sdkconfig.defaults.esp32c3"], ["sdkconfig.defaults.esp32c3"])),
        ("negative test: the frozen rule reads the target file without its base file, so the same expectation fails for it",
         (frozen["rita/c3-target-file-only:"]["stratum"], frozen["rita/c3-target-file-only:"]["items"]["M1"][0],
          frozen["rita/c3-target-file-only:"]["items"]["M1"][4]) == ("fragments", "normal", "hardening")),
        ("the frozen rule and the corrected rule agree on every project without such a file",
         all({k: v for k, v in proj[key].items()} == {k: v for k, v in frozen[key].items()} for key in proj if key != "rita/c3-target-file-only:")),
        ("an old name in the compatibility section is not counted as a second setting",
         (state("kim/c6-new:", "M3"), state("kim/c6-new:", "M2"), "file_and_tree_differ" not in proj["kim/c6-new:"]) == ("absent", "on", True)),
        ("stage 2: release line from header, lock file, workflow file and commit date",
         (proj["alice/secure-app:"]["line"], proj["alice/secure-app:"]["line_rule"], proj["bob/insecure-app:"]["line"], proj["bob/insecure-app:"]["line_rule"],
          proj["gina/c3-device:"]["line"], proj["gina/c3-device:"]["line_rule"], proj["carol/plain:"]["line"], proj["carol/plain:"]["line_rule"],
          proj["bob/second:firmware"]["line"]) == ("5.5", "header", "5.1", "lock_file", "5.3", "workflow_file", "5.0", "commit_date", "5.2")),
        ("stage 2: target from full file, build file and framework default",
         (proj["alice/secure-app:"]["target_rule"], proj["gina/c3-device:"]["target"], proj["gina/c3-device:"]["target_rule"],
          proj["carol/plain:"]["target_rule"]) == ("full_file", "esp32c3", "build_file", "framework_default")),
        ("stage 2: fingerprint of the planted full file names its true release line", proj["alice/secure-app:"].get("fingerprint_line") == "5.5"),
        ("planted protections read as hardening",
         (state("alice/secure-app:", "B1"), dep("alice/secure-app:", "B1"), dep("alice/secure-app:", "S1"), state("alice/secure-app:", "M1"),
          dep("alice/secure-app:", "M1")) == ("on", "hardening", "hardening", "strong", "hardening")),
        ("planted weakenings read as weakening", (dep("bob/insecure-app:", "N1"), dep("bob/insecure-app:", "N2"), dep("bob/insecure-app:", "B6"),
                                                  dep("bob/insecure-app:", "B1")) == ("weakening", "weakening", "weakening", "none")),
        ("planted stack protector in a fragment read as hardening and explicit",
         (state("bob/second:examples/demo1", "M1"), dep("bob/second:examples/demo1", "M1"), "M1" in proj["bob/second:examples/demo1"]["explicit"],
          proj["bob/second:examples/demo1"]["class"], proj["bob/second:firmware"]["class"]) == ("normal", "hardening", True, "example_or_test", "application")),
        ("memory protection is on by default on the RISC-V chip and not applicable on the ESP32",
         (state("gina/c3-device:", "M2"), dep("gina/c3-device:", "M2"), state("carol/plain:", "M2")) == ("on", "none", "not_applicable")),
        ("clean projects show no departure on any item", all(v[4] in (None, "none") for k in clean for v in proj[k]["items"].values())),
        ("a full file and the tree of its own release agree on every item", "file_and_tree_differ" not in proj["alice/secure-app:"]),
        ("an item whose prompt is hidden in a full file reads as not applicable", state("alice/secure-app:", "N2") == "not_applicable"),
        ("stage 3: population of ten projects, nine repositories, eight owners",
         (res["population"]["projects"], res["population"]["repositories"], res["population"]["owners"]) == (10, 9, 8)),
        ("stage 3: weighted share with secure boot is 1 of 9 repositories", close(res["items"]["B1"]["safe"]["share"], 1 / 9)),
        ("stage 3: weighted share with stack protector is 2.5 of 9", close(res["items"]["M1"]["safe"]["share"], 2.5 / 9)),
        ("stage 3: insecure TLS switch is safe in 8 of 9", close(res["items"]["N1"]["safe"]["share"], 8 / 9)),
        ("stage 3: skipped verification applies to one project and is unsafe there",
         (res["items"]["N2"]["safe"]["projects"], res["items"]["N2"]["safe"]["share"]) == (1, 0.0)),
        ("stage 3: hardening and weakening departures counted",
         (res["h2_asymmetry"]["hardening_departures"], res["h2_asymmetry"]["weakening_departures"]) == (5, 3)),
        ("stage 3: pooled rates of H2 come with intervals", bool(res["h2_asymmetry"].get("pooled_hardening_rate_ci"))
         and bool(res["h2_asymmetry"].get("pooled_weakening_rate_ci"))),
        ("stage 3: co-occurrence of the five platform features (part B section 8): secure boot with flash encryption once",
         res["co_occurrence_projects"] == {"secure_boot + flash_encryption": 1, "none of them": 9}),
        ("stage 3: explicit choices of the three fragments projects, weights 1, 0.5 and 1: safe 1.5 of 2.5, unsafe 1 of 2.5",
         (res["explicit_choices_esp"]["projects"], close(res["explicit_choices_esp"]["any_tier1_item_set_to_safe"]["share"], 0.6),
          close(res["explicit_choices_esp"]["any_tier1_item_set_to_unsafe"]["share"], 0.4)) == (3, True, True)),
        ("stage 3: departure sources: fragments two hardenings, three weakenings, full files three hardenings, none from a changed default",
         (res["exploratory"]["departure_sources"].get("hardening_fragments"), res["exploratory"]["departure_sources"].get("weakening_fragments"),
          res["exploratory"]["departure_sources"].get("hardening_full_other_item"),
          res["exploratory"]["departure_sources"].get("hardening_full_changed_default_item", 0)) == (2, 3, 3, 0)),
        ("stage 3: the confirmatory family is recorded with its size", isinstance(res.get("holm_family_size"), int)),
        ("stage 3: provisioning without security by release line, stated evidence only: unsafe on 5.1, 5.3 and 5.5, safe on 6.0",
         (sorted(res["h3_default_changes"]["N8"]["by_line"]), res["h3_default_changes"]["N8"]["by_line"]["5.5"]["share"],
          res["h3_default_changes"]["N8"]["by_line"]["6.0"]["share"]) == (["5.1", "5.3", "5.5", "6.0"], 0.0, 1.0)),
        ("stage 3: reporting strata by chip target and by the rule that gave the release line",
         {"target_esp32c3", "target_esp32c6", "line_rule_header", "line_rule_commit_date"} <= set(res["items_by_stratum"])),
        ("Zephyr: two applications in two repositories", (s1["projects_zephyr_included"], zres["population"]["applications"],
                                                          zres["population"]["repositories"]) == (2, 2, 2)),
        ("Zephyr: planted settings in line with and against the rules",
         (close(zres["rules"]["STACK_CANARIES"]["in_line"]["share"], 0.5), close(zres["rules"]["BT_USE_DEBUG_KEYS"]["against"]["share"], 0.5),
          close(zres["rules"]["SHELL"]["against"]["share"], 0.5), zres["rules"]["SHELL"]["profile"],
          close(zres["rules"]["STACK_CANARIES"]["against"]["share"], 0.0))
         == (True, True, True, "strict", True)),
        ("Zephyr: marker symbol, context setting and the clean application",
         (close(zres["markers"]["TEST_RANDOM_GENERATOR"]["share"], 0.5), close(zres["context"]["mcuboot"]["share"], 0.5),
          close(zres["summary"]["any_base_rule_against"]["share"], 0.5), close(zres["summary"]["no_rule_symbol_written_at_all"]["share"], 0.5))
         == (True, True, True, True)),
    ])
    bad = 0
    for name, ok in checks.items():
        bad += not ok
        print(f"{'PASS' if ok else 'FAIL'} {name}")
    # negative test: the same comparison must fail on a wrong expectation
    neg = not close(res["items"]["B1"]["safe"]["share"], 0.4)  # true value is 1/9
    bad += not neg
    print(f"{'PASS' if neg else 'FAIL'} negative test: a wrong expected share is detected")
    with gzip.open(fetch.tree_path(census, "alice/secure-app"), "rt") as f:
        listed = f.read().count("\n") + 1
    print(f"planted collection: {len(c.records)} repositories, {len(c.facts)} stored facts, {listed} files listed for the first repository")
    if bad:
        print(f"kept for inspection: {tmp}")
        return 1
    shutil.rmtree(tmp)
    print("pipeline selftest: all planted values came out, clean projects gave no departure")
    return 0


if __name__ == "__main__":
    sys.exit(main())
