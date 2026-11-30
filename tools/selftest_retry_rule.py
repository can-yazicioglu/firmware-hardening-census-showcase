#!/usr/bin/env python3
"""Selftest of the clone retry rule of method part A, section 6.

usage: selftest_retry_rule.py

A failed clone is retried once in the same run and once on a later day. A
repository that failed on two different days is excluded. The cases below are
worked out by hand. A negative test proves that a wrong expectation is caught.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
from fetch import clone_wanted

TODAY = "2026-11-29"
DONE = {"a/ok": True, "b/fail-today": False, "c/fail-yesterday": False, "d/fail-two-days": False, "e/ok-after-fail": True}
DAYS = {"b/fail-today": {TODAY}, "c/fail-yesterday": {"2026-11-28"}, "d/fail-two-days": {"2026-11-27", "2026-11-28"},
        "e/ok-after-fail": {"2026-11-28"}}
EXPECTED = {"new/repo": True, "a/ok": False, "b/fail-today": False, "c/fail-yesterday": True, "d/fail-two-days": False, "e/ok-after-fail": False}


def check(expected):
    return [k for k, want in expected.items() if clone_wanted(k, DONE, DAYS, TODAY) != want]


def main():
    bad = check(EXPECTED)
    print(f"retry rule on {len(EXPECTED)} hand worked cases: {'PASS' if not bad else 'FAIL ' + str(bad)}")
    wrong = dict(EXPECTED, **{"d/fail-two-days": True})
    caught = bool(check(wrong))
    print(f"negative test detects a wrong expectation: {'PASS' if caught else 'FAIL'}")
    sys.exit(0 if not bad and caught else 1)


if __name__ == "__main__":
    main()
