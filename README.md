# Firmware hardening census

A measurement study of the security configuration of open source microcontroller firmware. It reads the build configuration that public ESP-IDF projects and Zephyr applications commit to GitHub, computes the configuration each ESP-IDF project builds with by using the framework's own configuration library, and asks how much of it comes from framework defaults. The paper written from this repository is "Secure by Default? A Census of Security Hardening Configuration in Open-Source ESP-IDF and Zephyr Firmware" (in preparation).

Status: the collection is complete and the final analysis has run (30 November 2026). The paper is in preparation. The paper cites the public copy of this repository at its tag `v1.0.1`.

The study is defensive. It reads public configuration files only, runs no code from any collected repository, tests no device or network, and reports aggregates only. A weak setting in a source tree is not proof that a device is exploitable, and this project never claims that it is.

## Results

Headline results of the final run. The full tables, the figures and the list of collected repositories with their pinned commits are in `results/`.

<!-- results:start -->
| Measure | Value |
| --- | --- |
| Repositories collected (public GitHub, non-fork) | 39,841 |
| ESP-IDF projects evaluated | 83,973 in 29,317 repositories of 21,839 owners |
| Catalogue of ESP-IDF security options | 82 items from the official text of 19 release lines |
| Median share of projects at the framework default (H1) | 99.90% (95% interval 99.86 to 99.92) across 45 tier 1 options |
| Hardware secure boot enabled | 0.10% (95% interval 0.07 to 0.14) |
| Flash encryption enabled | 0.12% (95% interval 0.08 to 0.16) |
| Compiler stack protector enabled | 1.5% (95% interval 1.3 to 1.7) |
| Provisioning without security off, last line with the old default and first line with the new one (H3) | 0.6% and 89.9% |
| Zephyr applications compared with Zephyr's hardening database | 29,758 in 5,732 repositories |
| Coverage of the first frame, design weighted (ESP-IDF, Zephyr) | 89.1% and 80.0% |

Shares weight each project by one over the number of included projects of its repository, so every repository has a total weight of one in the population and of at most one among the projects to which an item applies. Intervals are 95% bootstrap intervals over owners, and a share whose event fewer than five owners have or lack carries no interval (`results/numbers.json` keeps the exact interval of the share of owners there, see below). Every value is generated from the analysis output, and the paper gives the method, the tests and the limits.
<!-- results:end -->

## How it works

```mermaid
flowchart LR
  A[GitHub code search, sliced by file size] --> B[candidate repositories]
  B --> C[blobless clone at a pinned commit]
  C --> D[configuration files, filtered and redacted]
  D --> E[projects: unit rules, upstream copies and duplicates removed]
  E --> F[chip target and release line]
  F --> G[effective configuration with esp-idf-kconfig]
  G --> H[catalogue items: state, default state, departure]
  H --> I[weighted estimates and pre-registered tests]
  I --> J[report and paper numbers]
```

- `src/` the pipeline: enumeration (`enumerate.py`), collection (`fetch.py`, `redact.py`), stage 1 populations (`tables.py`), stage 2 effective configuration (`effective.py`, `idfconf.py`, `catalogue.py`), Zephyr explicit settings (`zephyr_explicit.py`), stage 3 estimates and tests (`estimate.py`), coverage (`coverage.py`, with the file sizes of the second frame's sample from `tools/fetch_sizes.py`) and the report (`report.py`).
- `catalogue/` the ESP-IDF option catalogue with the decision for every candidate symbol, and the Zephyr reference list generated from Zephyr's own hardening database.
- `tools/` selftests with planted ground truth, the second method for headline counts, the reference and claim checks of the paper.
- `docs/` the frozen method in two parts (`method-collection.md`, `method-analysis.md`) with their change logs, the verification log, a background primer (`primer.md`) and the hard questions a reviewer may ask, with answers (`faq.md`). The planning documents that the method names (`plan.md`, `method-draft.md`) and the development log stay in the private working repository.
- `results/` the aggregate results of the final run (tables, numbers, coverage and figures) and the list of collected repositories with their pinned commits. The manuscript itself is published by the journal.

## Run

The steps that read downloaded content run as an unprivileged user through `scripts/as_census.sh` and refuse to run as root. The `Dockerfile` gives the same environment: its base image is pinned by digest, every Python package is pinned (`requirements.txt`, `constraints.txt`, `requirements-resolver.txt`), and CI builds it from scratch and runs the selftests in it on every push.

```
docker build -t census . && docker run --rm -it census     # or install the pinned packages:
python3 -m pip install -r requirements.txt -c constraints.txt
sudo python3 -m venv /opt/census-venv                      # needs root once, or choose another path and change VENV in the scripts
sudo /opt/census-venv/bin/pip install -r requirements-resolver.txt
scripts/setup_old_tools.sh                                 # pinned old generators for the resolver check, in $OLD_TOOLS_DIR (default /home/census)
scripts/fetch_third_party.sh                               # pinned framework trees
scripts/build_reference_data.sh                            # release files, symbol tables, catalogue, defaults, upstream hash sets
scripts/run_enumeration.sh "E1 E2 Z1 Z2 E3 Z3" 7000        # discovery, resumable, repeat until every query has finished
scripts/run_collection.sh 7000 12                          # collection, resumable, repeat until nothing is left
scripts/finish.sh                                          # last collection round, gate 2, final analysis, gate 3, hand check sample, gate 4
scripts/status.sh                                          # one screen status
```

`scripts/finish.sh` runs, in this order, a last collection round, `scripts/gate.sh 2` (collection complete), `scripts/run_analysis.sh final`, `scripts/gate.sh 3` (analysis selftests), the draw of the hand check sample and `scripts/gate.sh 4` (the paper on the final data). The hand check sheet in `out/hand_check/` is filled by an independent reader and compared with `tools/hand_check_sample.py compare out/hand_check`. When the reader is not a person, `tools/hand_check_sample.py spot` draws 20 of its rows for a person to confirm and `spot-compare` counts the confirmed answers. In this study the reader was an AI agent without access to the pipeline or its answers, and the owner confirmed the answers of 20 of its rows. `scripts/run_analysis.sh` reads the sizes of the matching files of the second frame's sample once (`tools/fetch_sizes.py`, network, resumable) before the coverage step. The blind second rater sheet of the catalogue in `out/second_rater/` is filled the same way and compared with `tools/catalogue_second_rater.py compare out/second_rater catalogue/esp-idf.candidates.tsv`. `scripts/build_paper.sh out/report` rebuilds the manuscript alone. `scripts/verify_all.sh` reruns every gate passed so far, and while an earlier phase is still open it runs the later gates as pre-checks. Gate 4 also checks that the results table of this README matches the paper's numbers (`tools/readme_results.py`).

CI runs the parser, redaction, statistics, retry and Zephyr file selection selftests with the pinned packages, and the first three again inside the pinned container as the unprivileged user. The pipeline and resolver selftests need the framework release files from `scripts/build_reference_data.sh` and run in gate 3, together with the selftest of the validation breakdown.

## Reproducing the results

There are three levels, from the cheapest to the most demanding.

1. Check the paper's numbers against the published aggregates. Every number that the paper quotes is in `results/` or in `catalogue/`. `results/numbers.json` holds the main analysis and `results/coverage.json` the coverage estimates. The checks have files of their own: `explore_validation.json` (the validation breakdowns per item, the direction of every difference of the round trip check, the pairs left out of the departures per item, the spread of the item shares of H1 and the bound for the two Bluetooth options that the catalogue left out), `explore_rater_items.json` (those two options), `explore_selection.json` (the ESP-IDF projects whose build file names defaults files that the stored files cannot show, and the headline results without them, and the projects that hold a defaults file for a chip target without its base file, with the results of the corrected rule and of the rule frozen before the analysis), `explore_frame_gap.json` (the repositories that the first frame missed, compared with those it found), `explore_board_files.json` (full configuration files named after a board), `hand_check_agreement.json` and `hand_check_spot.json` (the hand check and the check of 20 of its rows), `second_rater_agreement.json` (the second rater of the catalogue and the adjudication), `resolver_selftest.json` and `old_tools.json` (the resolver compared with the official tool and with the generators of older releases). `catalogue/esp-idf.summary.json` and `catalogue/zephyr.json` give the counts of the catalogue. `tools/paper_numbers.py` defines every number of the paper from these files (`scripts/build_paper.sh` names the file behind each prefix by its path under `out/`), and `tools/check_claims.py` lists every worded claim of the paper with the test that must hold for it. Some of these tests also read intermediate outputs that are not published, such as the results of stage 3 and the items per project.
2. Collect the inputs again. `results/repositories.csv` lists every collected repository with the commit that was read. The collected files are not published, because they would identify repositories with weak settings, and neither are the intermediate files per project. The collector (`scripts/run_collection.sh`) clones the current default branch, so a new run reads newer commits unless each clone is checked out at the listed commit, and a repository that was deleted or made private since cannot be read again. The reference data rebuild themselves and are checked against the committed ones (`scripts/build_reference_data.sh`).
3. Repeat the discovery. GitHub code search needs an authenticated session. In the original run the workspace's network proxy supplied the credentials. A rerun elsewhere sets a GitHub token in the environment variable `CENSUS_GITHUB_TOKEN`, which `src/gh.py` sends as an Authorization header and never writes anywhere. The search index changes over time, so a new discovery finds a different set of repositories.

In `results/numbers.json` a share has the fields `share` (the weighted share of projects), `projects`, `projects_with_event`, `repositories`, `owners`, `owners_with_event`, `ci` and `ci_method`. With `ci_method` `owner_bootstrap`, `ci` is the 95% interval of `share`. With `ci_method` `clopper_pearson_on_owners`, which the method uses when fewer than five owners have or lack the event, `ci` is the exact interval of another quantity, the share of owners with at least one such project (`owners_with_event` over `owners`), and not an interval of `share`. The paper shows no interval for such a share, and the tables in `results/` give that interval together with the share of owners it belongs to.

## Limitations

The census covers public, non-fork GitHub repositories that code search finds, on their default branch. The search does not find every repository, and the results table above gives the estimated coverage. A committed configuration is not always the configuration that ships on a device, and production settings may be applied elsewhere. For Zephyr only explicit settings are measured, because effective values depend on board files and the devicetree. The full list of limits is in the paper and in `docs/method-analysis.md`.

## Responsible conduct

No repository is named together with a weak setting. Values of configuration symbols whose names indicate credentials are replaced by a marker before anything is written to disk, and credentials are outside the scope of the study. No maintainer or vendor is contacted without the owner's written approval. The study found one defect in a framework tool, which was reported to the Zephyr project and confirmed (see `docs/findings.md`).

## Credit

ESP-IDF and esp-idf-kconfig are developed by Espressif Systems. Zephyr and its hardening database are developed by the Zephyr Project. This repository only reads their published files.

## Licence

Apache License 2.0 (`LICENSE`), for the code, the catalogue and the aggregate data. It is the licence of ESP-IDF and Zephyr, whose help text and hardening database the catalogue and the reference list quote, and it carries an explicit patent grant. `NOTICE` names the quoted projects.

## AI use statement

I conducted the research, read the cited works, chose the topic and scope, and made the decisions about the study and publication. I wrote all manuscript text independently, including the abstract, the numbered sections, captions, tables, Acknowledgment and biography. Figure 1 was generated with Claude Opus 5.5. No other Claude-generated wording is retained in the paper. I ran Paperpal Preflight, an AI language tool, and personally applied its grammar and punctuation suggestions, including equivalent fixes elsewhere.

I used Claude Opus 5.5, an AI assistant made by Anthropic, through the Claude app and its agent tools. Revision rounds four to six used Claude Fable 5.2. Under my supervision, Claude searched the literature, drafted the study design, checked the validity and accuracy of references, wrote most of the code and scripts, and wrote the repository documentation. I reviewed the code and corrected or rewrote parts of it. I wrote most of the tests, and Claude checked them. Claude ran the data collection and analysis, and I repeated and checked the analysis. The software computes the reported numbers and draws the results figures.

Claude classified the catalogue candidates and adjudicated disagreements with my blind second rating of 80 candidates. A Claude agent read the hand check sample of 150 projects. I checked 20 random rows against the repositories and confirmed all 68 answers. A separate Claude agent that had not seen the build process carried out two reviews of the method, code and paper. I subsequently reviewed the method, code and paper myself. I reviewed the results and approved the changes.

I made all the commits, chose the Apache 2.0 licence, and created and populated the repositories. Claude helped with the public repository's text and documents. I approved the public release and created the v1.0 tag. I built the tool that flagged the Zephyr bug with ideas, checks and some code from Claude, and reported the bug to the Zephyr project by e-mail. I also performed web searches and checks. The paper discloses the use of AI in its Acknowledgment, the Figure 1 caption, the Software subsection and the relevant validation and reliability passages.

Every number in `results/` comes from the scripts in this repository and is checked by its tests and gates. I take responsibility for the project's content.

Earlier versions, commit messages and archived records contain superseded contribution descriptions. The statement above records my corrected account of 4 December 2026. Historical Git objects and the v1.0 tag remain unchanged.
