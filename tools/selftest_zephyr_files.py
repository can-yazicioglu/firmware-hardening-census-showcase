"""Selftest of the Zephyr file selection (method part B section 8, corrected on 2026-12-01).

usage: selftest_zephyr_files.py

Planted applications with known answers show that a set CONF_FILE replaces prj.conf, that later
files override earlier ones, and that a CONF_FILE the stored build file cannot resolve is marked as
unresolved. A negative test shows that the check fails for the rule frozen before the analysis, which
read prj.conf in every case. Fixtures added in the second revision round of 2026-12-01 show that the
broader check marks an EXTRA_CONF_FILE or OVERLAY_CONFIG with a variable, a missing file, a path outside
the application or a cache option, and a build variable set twice with different values, and a negative
test shows that the CONF_FILE flag alone misses such a case. Fixtures of 2026-12-02 (after a fourth
pre-submission review) show that a file named twice takes effect at its last place, across the main and
the supplemental list and within the supplemental lists, and a negative test shows that the order used
until then, which kept the first place, gives another value. Prints PASS or FAIL per check and exits
non-zero on any failure.
"""
import hashlib
import os
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import zephyr_explicit as Z  # refuses to run as root on import


def plant(census, files):
    """Writes each file as a stored blob and returns the name to blob hash map of an application."""
    conf = {}
    for name, text in files.items():
        sha = hashlib.sha256(text.encode()).hexdigest()[:40]  # a stand in for the blob hash
        os.makedirs(os.path.join(census, "blobs", sha[:2]), exist_ok=True)
        with open(os.path.join(census, "blobs", sha[:2], sha), "w") as f:
            f.write(text)
        conf[name] = sha
    return conf


def main():
    census = tempfile.mkdtemp(prefix="selftest_zephyr_files_")
    try:
        conf = plant(census, {"prj.conf": "CONFIG_TEST_RANDOM_GENERATOR=y\nCONFIG_STACK_CANARIES=y\n",
                              "production.conf": "CONFIG_STACK_CANARIES=y\nCONFIG_ENTROPY_GENERATOR=y\n",
                              "overlay.conf": "CONFIG_STACK_CANARIES=n\n",
                              "extra.conf": "CONFIG_SHELL=y\n",
                              "prj_release.conf": "CONFIG_BOOT_BANNER=n\n"})
        cases = {
            # (build variables, expected files in merge order, expected unresolved)
            "no CONF_FILE: prj.conf, then EXTRA_CONF_FILE": ({"EXTRA_CONF_FILE": "extra.conf"}, ["prj.conf", "extra.conf"], False),
            "CONF_FILE replaces prj.conf": ({"CONF_FILE": "production.conf"}, ["production.conf"], False),
            "CONF_FILE naming prj.conf keeps it, in its order": ({"CONF_FILE": "prj.conf overlay.conf"}, ["prj.conf", "overlay.conf"], False),
            "an application directory variable resolves": ({"CONF_FILE": "${CMAKE_CURRENT_SOURCE_DIR}/prj_release.conf"}, ["prj_release.conf"], False),
            "a variable in CONF_FILE is unresolved": ({"CONF_FILE": "${BOARD_CONF} prj.conf"}, ["prj.conf"], True),
            "a missing file in CONF_FILE is unresolved": ({"CONF_FILE": "missing.conf"}, [], True),
            "OVERLAY_CONFIG after CONF_FILE": ({"CONF_FILE": "production.conf", "OVERLAY_CONFIG": "overlay.conf"}, ["production.conf", "overlay.conf"], False),
            # correction of 2026-12-02: a file named twice takes effect at its last place
            "a main file named again in EXTRA_CONF_FILE takes effect at its last place": (
                {"CONF_FILE": "prj.conf", "EXTRA_CONF_FILE": "overlay.conf prj.conf"}, ["overlay.conf", "prj.conf"], False),
            "prj.conf named again without CONF_FILE is read once": ({"EXTRA_CONF_FILE": "prj.conf"}, ["prj.conf"], False),
            "a supplemental file named twice keeps its last place": (
                {"EXTRA_CONF_FILE": "overlay.conf extra.conf", "OVERLAY_CONFIG": "overlay.conf"}, ["prj.conf", "extra.conf", "overlay.conf"], False),
        }
        bad = 0
        for name, (sets, files, unresolved) in cases.items():
            got = Z.select_files(conf, sets)
            ok = got == (files, unresolved)
            bad += not ok
            print(f"{'PASS' if ok else 'FAIL'} {name}: {got}")
        # the broader check of the second revision round: supplemental variables and repeated assignments
        broad = {
            # (build variables, stored assignments in order, expected (supplemental, repeated))
            "a resolvable EXTRA_CONF_FILE is resolved": ({"EXTRA_CONF_FILE": "extra.conf"}, [("EXTRA_CONF_FILE", "extra.conf")], (False, False)),
            "a variable in EXTRA_CONF_FILE is unresolved": ({"EXTRA_CONF_FILE": "${BOARD_CONF}"}, [("EXTRA_CONF_FILE", "${BOARD_CONF}")], (True, False)),
            "a missing file in OVERLAY_CONFIG is unresolved": ({"OVERLAY_CONFIG": "missing.conf"}, [("OVERLAY_CONFIG", "missing.conf")], (True, False)),
            "a path outside the application in EXTRA_CONF_FILE is unresolved": ({"EXTRA_CONF_FILE": "../common.conf"},
                                                                                 [("EXTRA_CONF_FILE", "../common.conf")], (True, False)),
            "a cache option in EXTRA_CONF_FILE is unresolved": ({"EXTRA_CONF_FILE": "extra.conf CACHE INTERNAL"},
                                                                 [("EXTRA_CONF_FILE", "extra.conf CACHE INTERNAL")], (True, False)),
            "a variable set twice with different values is repeated": ({"CONF_FILE": "prj.conf"},
                                                                       [("CONF_FILE", "prj.conf"), ("CONF_FILE", "production.conf")], (False, True)),
            "the same value set twice is not repeated": ({"CONF_FILE": "prj.conf"}, [("CONF_FILE", "prj.conf"), ("CONF_FILE", "prj.conf")], (False, False)),
            "an unrelated variable set twice is not repeated": ({}, [("BOARD", "a"), ("BOARD", "b")], (False, False)),
        }
        for name, (sets, assignments, expected) in broad.items():
            got = Z.selection_unresolved(conf, sets, assignments)
            ok = got == expected
            bad += not ok
            print(f"{'PASS' if ok else 'FAIL'} {name}: {got}")
        # negative test: the CONF_FILE flag alone does not mark an unresolved supplemental file, which the broader check does
        sets = {"EXTRA_CONF_FILE": "${BOARD_CONF}"}
        neg = Z.select_files(conf, sets) == (["prj.conf"], False) and Z.selection_unresolved(conf, sets, list(sets.items()))[0]
        bad += not neg
        print(f"{'PASS' if neg else 'FAIL'} negative test: the CONF_FILE flag misses an unresolved EXTRA_CONF_FILE, and the broader check detects it")
        # the values a selection gives: a test generator written only in the unused prj.conf is not attributed
        values = Z.read_values(census, conf, Z.select_files(conf, {"CONF_FILE": "production.conf"})[0])
        ok = "TEST_RANDOM_GENERATOR" not in values and values.get("ENTROPY_GENERATOR") == "y"
        bad += not ok
        print(f"{'PASS' if ok else 'FAIL'} replaced prj.conf contributes no setting")
        # merge order: the later file overrides the earlier one
        values = Z.read_values(census, conf, Z.select_files(conf, {"CONF_FILE": "prj.conf overlay.conf"})[0])
        ok = values.get("STACK_CANARIES") == "n"
        bad += not ok
        print(f"{'PASS' if ok else 'FAIL'} a later file overrides an earlier one")
        # a file named twice: prj.conf sets the canaries, overlay.conf unsets them, and prj.conf is read again last
        sets = {"CONF_FILE": "prj.conf", "EXTRA_CONF_FILE": "overlay.conf prj.conf"}
        values = Z.read_values(census, conf, Z.select_files(conf, sets)[0])
        ok = values.get("STACK_CANARIES") == "y"
        bad += not ok
        print(f"{'PASS' if ok else 'FAIL'} a file named twice overrides the files between its two places")
        # negative test: the order used until 2026-12-02 kept the first place, so the same expectation must fail for it
        first = Z.read_values(census, conf, Z.first_place_order(Z.listed_files(conf, sets)[0]))
        neg = first.get("STACK_CANARIES") == "n"
        bad += not neg
        print(f"{'PASS' if neg else 'FAIL'} negative test: the first place order gives the overlay's value, and the check detects it")
        # negative test: the frozen rule reads prj.conf next to CONF_FILE, so the same expectation must fail for it
        frozen = Z.read_values(census, conf, Z.select_files_frozen(conf, {"CONF_FILE": "production.conf"}))
        neg = "TEST_RANDOM_GENERATOR" in frozen
        bad += not neg
        print(f"{'PASS' if neg else 'FAIL'} negative test: the frozen rule attributes the unused prj.conf, and the check detects it")
    finally:
        shutil.rmtree(census)
    print(f"zephyr file selection selftest: {'PASS' if not bad else 'FAIL'} ({bad} failing)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
