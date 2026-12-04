# Environment

Recorded 2026-11-29 (Europe/London). Rule 2.2. All values below were printed by the tools themselves on that date.

## Where the work runs

An isolated cloud workspace that belongs to the assistant session. It is not the owner's computer, and the owner cannot run commands in it. Claude ran the data collection and the analysis here. The owner also repeated and checked the analysis. The session user is root by default, so a dedicated unprivileged user named `census` runs every step that touches downloaded content. Scripts that read downloaded content refuse to run as root. `scripts/as_census.sh` is the only entry point for such steps.

## Machine

- Ubuntu 24.04.5 LTS, x86_64, 2 CPU cores, 7 GB RAM (measured with `nproc` and `free`)
- About 30 GB free disk (measured with `df`)
- No GPU

## Toolchain

| Tool | Version |
| --- | --- |
| Python | 3.13.18 |
| git | 2.43.0 |
| ruff | 0.17.6 (run as `python3 -m ruff`, configured by `ruff.toml`) |
| shellcheck | 0.11.0 (package shellcheck-py 0.11.0.1) |
| kconfiglib | 14.1.0 |
| esp-idf-kconfig | 3.14.0 |
| requests | 2.34.2 |
| pandas | 3.0.5 |
| numpy | 2.5.3 |
| scipy | 1.18.1 |
| statsmodels | 0.15.0 |
| matplotlib | 3.11.2 |

End to end proof: the planted ground truth selftest (`tools/selftest_parser.py`) and the pilot run both completed with this toolchain. See `verification-log.md`.

## Network limits (reported, never bypassed, rule 2.5)

Observed on 2026-11-29.

- Works: GitHub search API (code search at 10 requests per minute, repository search at 30 per minute, as reported by the rate limit endpoint), HTTPS git clone of public repositories, raw.githubusercontent.com, PyPI, npm, the Ubuntu package archive.
- Refused with an explicit message: the per repository GitHub REST API (HTTP 403, "access to this repository is not enabled for this session"), GitHub GraphQL ("not available"), codeload tarballs (HTTP 403) and GitLab (HTTP 403).
- No response at all from the workspace: Docker Hub, Zenodo, Hugging Face, the arXiv API, Crossref, OpenAlex, Semantic Scholar, NVD, OSV and IEEE Xplore.

Consequences:

1. Discovery uses size sliced code search. File content comes from blobless shallow git clones, which is the supported read path for public repositories. Repository metadata comes from the repository search API.
2. A container image cannot be built or verified here because the base image registry is unreachable (rule 2.3). A Dockerfile can be verified later in CI.
3. Reference checks against Crossref or OpenAlex cannot run from the shell. They go through the web fetch tool or through the owner.

## Session limits

- A foreground command may run for at most 10 minutes.
- Background jobs are stopped a few minutes after the assistant's reply ends. Rule 2.9 (long background runs) cannot hold in this workspace. Long runs are therefore split into resumable chunks that each finish inside one command.
- Files persist inside one conversation. A new conversation starts with an empty workspace. Until a private repository exists, the code lives only in the current conversation.

## Measured throughput (pilot)

- Blobless shallow clone plus one batched fetch of the configuration blobs: 350 repositories in 57 seconds with 6 workers (measured, `out/fetch_esp.log`).

## Tools added in phase 1 (measured on 2026-11-29)

- esp-idf-kconfig 3.14.0, the configuration library of ESP-IDF, installed in the virtual environment `/opt/census-venv` that belongs to the unprivileged user. The resolver and its selftest run with that interpreter.
- Three more virtual environments for the old generator check (`tools/validate_old_tools.py`), created by `scripts/setup_old_tools.sh` in `$OLD_TOOLS_DIR` (default `/home/census`, `/opt/old-tools` in the container): `oldtools-venv` with kconfiglib 13.7.1 and future 1.0.0, `kconfig-1.5.0` with esp-idf-kconfig 1.5.0 and kconfiglib 14.1.0, and `kconfig-2.5.4` with esp-idf-kconfig 2.5.4. Every package is pinned in `requirements-old/` (added 2026-11-30).
- PyYAML 6.0.3, SciPy 1.18.1, statsmodels 0.15.0, pandas 3.0.5, NumPy 2.5.3 in the system interpreter.
- Code search rate: about four requests per minute after the first twenty minutes of the run (17 result pages and 17 refused requests in 240 seconds, measured from the enumeration log). The documented limit is ten per minute.
