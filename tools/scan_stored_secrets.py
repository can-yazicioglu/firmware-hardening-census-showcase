#!/usr/bin/env python3
"""Checks that the stored configuration files hold no credential.

usage: scan_stored_secrets.py <census_dir>

Two independent checks over every stored blob:
1. The filter that the collector applied changes nothing when it is applied again:
   src/redact.py for configuration files (kinds sdkconfig and conf) and the
   line scrubber of src/fetch.py for the metadata files kept as text. The kind of
   each blob is read from facts.jsonl.
2. Patterns of well known secret formats, written separately from the filter:
   private key blocks, cloud access key identifiers, platform tokens and URLs with
   a user name and password. A hit prints only the blob name and the kind of
   pattern, never the value.
Exit status 1 when either check finds anything.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import redact
from fetch import scrub_text

PATTERNS = {
    "private key block": re.compile(rb"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    "cloud access key id": re.compile(rb"\b(AKIA|ASIA)[0-9A-Z]{16}\b"),
    "platform token": re.compile(rb"\b(ghp|gho|ghs|ghu|github_pat|xox[abpr])_[A-Za-z0-9_]{20,}"),
    "google api key": re.compile(rb"\bAIza[0-9A-Za-z_\-]{35}\b"),
    "url with user and password": re.compile(rb"://[^/\s\"@:]+:[^/\s\"@]+@"),
}


def main():
    root = os.path.join(sys.argv[1], "blobs")
    kinds = {}
    with open(os.path.join(sys.argv[1], "facts.jsonl")) as f:
        for line in f:
            try:
                r = json.loads(line)
            except ValueError:
                continue
            kinds[r["sha"]] = r.get("k")
    files = changed = unknown = 0
    hits = []
    for d in sorted(os.listdir(root)):
        for name in os.listdir(os.path.join(root, d)):
            with open(os.path.join(root, d, name), "rb") as f:
                data = f.read()
            files += 1
            kind = kinds.get(name)
            if kind is None:
                # written by a collection run that stopped before its facts were saved: either filter must leave it unchanged
                unknown += 1
                again = data if data.rstrip(b"\n") in (redact.filter_config(data)[0].rstrip(b"\n"), scrub_text(data).rstrip(b"\n")) else b""
            elif kind in ("sdkconfig", "conf"):
                again = redact.filter_config(data)[0]
            else:
                again = scrub_text(data)
            if again.rstrip(b"\n") != data.rstrip(b"\n"):
                changed += 1
                if changed <= 5:
                    print(f"filter changes stored blob {name[:12]}")
            for kind, pat in PATTERNS.items():
                if pat.search(data):
                    hits.append((name[:12], kind))
    for name, kind in hits[:20]:
        print(f"pattern hit: blob {name} kind {kind}")
    ok = changed == 0 and not hits
    print(f"{'PASS' if ok else 'FAIL'} stored secrets: {files} blobs, {unknown} of unknown kind, {changed} change when filtered again, "
          f"{len(hits)} pattern hits")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
