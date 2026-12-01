"""Minimal GitHub REST client with rate-limit handling.

Used by the collection scripts. In the original run the requests went through the
workspace's proxy, which supplied the credentials. A rerun elsewhere can set a
GitHub token in the environment variable CENSUS_GITHUB_TOKEN (added 2026-12-01,
second revision round), which is then sent as an Authorization header. The variable
has its own name, so that a token another tool keeps in the environment is not used
by accident. The token is read from the environment only and is never written anywhere.
"""
import os
import sys
import threading
import time

import requests

API = "https://api.github.com"


class GitHub:
    def __init__(self, min_interval_core=0.08, min_interval_code=6.5, min_interval_search=2.2):
        self.s = requests.Session()
        self.s.headers.update({
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "firmware-hardening-census (research)",
        })
        if os.environ.get("CENSUS_GITHUB_TOKEN"):
            self.s.headers["Authorization"] = "Bearer " + os.environ["CENSUS_GITHUB_TOKEN"]
        self._lock = threading.Lock()
        self._last = {"core": 0.0, "code": 0.0, "search": 0.0}
        self._gap = {"core": min_interval_core, "code": min_interval_code, "search": min_interval_search}
        self._floor = dict(self._gap)
        self.calls = {"core": 0, "code": 0, "search": 0}

    def _throttle(self, bucket):
        with self._lock:
            now = time.monotonic()
            wait = self._last[bucket] + self._gap[bucket] - now
            if wait > 0:
                time.sleep(wait)
            self._last[bucket] = time.monotonic()
            self.calls[bucket] += 1

    def get(self, path, params=None, bucket="core", raw=False, retries=8):
        url = path if path.startswith("http") else API + path
        headers = {"Accept": "application/vnd.github.raw+json"} if raw else None
        for attempt in range(retries):
            self._throttle(bucket)
            try:
                r = self.s.get(url, params=params, headers=headers, timeout=40)
            except requests.RequestException:
                time.sleep(2 + 3 * attempt)
                continue
            if r.status_code == 200:
                # after a success, move slowly back towards the configured pace
                self._gap[bucket] = max(self._floor[bucket], self._gap[bucket] * 0.98)
                self._pace(r, bucket)
                return r
            print(f"[gh] {r.status_code} attempt={attempt} bucket={bucket} url={r.url[:110]} "
                  f"remaining={r.headers.get('X-RateLimit-Remaining')} retry_after={r.headers.get('Retry-After')} "
                  f"body={r.text[:120]!r}", file=sys.stderr, flush=True)
            if r.status_code in (403, 429):
                # primary or secondary rate limit: slow down, so that refused requests stay rare
                self._gap[bucket] = min(max(self._gap[bucket], 1.0) * 1.25, 45.0)
                reset = r.headers.get("X-RateLimit-Reset")
                retry_after = r.headers.get("Retry-After")
                remaining = r.headers.get("X-RateLimit-Remaining")
                if retry_after:
                    time.sleep(min(int(retry_after) + 1, 120))
                elif remaining == "0" and reset:
                    time.sleep(max(1, min(int(reset) - int(time.time()) + 2, 120)))
                else:
                    time.sleep(15 + 15 * attempt)
                continue
            if r.status_code in (404, 409, 451, 422):
                return r
            time.sleep(2 + 3 * attempt)
        return None

    @staticmethod
    def _pace(r, bucket):
        """Obey the rate limit the server reports: wait for the reset when the budget is spent."""
        if bucket not in ("code", "search"):
            return
        try:
            remaining = int(r.headers.get("X-RateLimit-Remaining", "5"))
            reset = int(r.headers.get("X-RateLimit-Reset", "0"))
        except ValueError:
            return
        if remaining <= 1 and reset:
            time.sleep(max(1, min(reset - int(time.time()) + 2, 90)))

    def code_search(self, q, page=1, per_page=100):
        r = self.get("/search/code", params={"q": q, "per_page": per_page, "page": page}, bucket="code")
        if r is None or r.status_code != 200:
            return None
        return r.json()
