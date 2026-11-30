# Method part A: population and collection (FROZEN 1.4)

Version 1.0 was frozen on 2026-11-29 (Europe/London) and committed before the enumeration started (rule 3.13). Version 1.1 changed the collection steps on the same day, before any repository was collected. Version 1.2 changed the role of the second frame on the same day, before any request of that frame was sent. Version 1.3 made the rules for copies exact on the same day, before any collected file was analysed. The change log is at the end. Part B (option catalogue, measures, statistics) is frozen separately, before any collected file is analysed. Any later change to this file is dated, explained and made before the affected data is seen.

Pilot data exists (see `plan.md`). It was a non-random sample used to test the method. It is not part of the results.

## 1. Units

- Repository: a public GitHub repository that the search API does not flag as a fork.
- ESP-IDF project: a directory whose `CMakeLists.txt` includes the framework file `tools/cmake/project.cmake`, or whose `Makefile` includes `make/project.mk` (the build style before release 4.0).
- Zephyr application: a directory whose `CMakeLists.txt` calls `find_package(Zephyr ...)` or includes `cmake/app/boilerplate.cmake` (the older form).

These are the frameworks' own definitions of a buildable project. A project with no configuration file is still a project. It runs on framework defaults.

## 2. Discovery frames

Six code search queries. E1, E2, Z1 and Z2 follow the unit definitions and form the first frame. E3 and Z3 are a second, independent frame built on configuration file names.

| Id | Query |
| --- | --- |
| E1 | `filename:CMakeLists.txt "tools/cmake/project.cmake"` |
| E2 | `filename:Makefile "make/project.mk"` |
| E3 | `filename:sdkconfig` |
| Z1 | `filename:CMakeLists.txt find_package Zephyr` |
| Z2 | `filename:CMakeLists.txt "cmake/app/boilerplate.cmake"` |
| Z3 | `filename:prj.conf` |

The candidate set of a framework is the set of repositories returned by its first frame, read in full (E1 and E2 for ESP-IDF, Z1 and Z2 for Zephyr).

The second frame is read as a probability sample and has one purpose: to estimate how many qualifying repositories the first frame misses. The size axis from 0 to 400,000 bytes is cut into fixed bins. Every size below 128 bytes is its own bin, and each octave above is cut into 128 equal bins. A bin is read when the SHA-256 hash of the seed string `census-frame2-2026-11-29`, a colon and the first size of the bin is divisible by 10. Every file of the frame therefore has the same chance of one in ten, and whole bins are drawn, so bins are the clusters of the sample. Repositories found this way are collected like all others. Those that hold a project by the unit definition are compared with the first frame. The share that the first frame also found is the estimated coverage of the first frame, with a confidence interval from a bootstrap over bins. Repositories found only by the second frame are reported in this estimate and are not added to the population.

## 3. Enumeration

- The search API returns at most 1,000 results per query. Each query is split with the file size qualifier `size:lo..hi`, starting from 0 to 400,000 bytes and halving a range while it reports more than 1,000 results.
- A range of one byte size that still reports more than 1,000 results is read once, in the default order. If files are still missing, the range is split by content terms from a fixed list in `src/enumerate.py`, to a depth of at most eight terms. A term that does not divide the range (the part reports at least 98% of the total of its parent) is not read again, because the parent was already read in every order, and the next term is tried.
- Requests are paced below the documented limit of the code search API.
- Every leaf range stores the total reported by the API and the number of distinct files retrieved. Coverage is reported from these numbers. Leaves that stay incomplete are listed.
- A response flagged as incomplete by the API is retried up to three times.
- The enumeration window (first and last request time per query) is recorded. Code search covers default branches and files below 384 kB.

## 4. Collection

For every candidate repository, once:

1. Blobless shallow clone of the default branch (`--depth 1 --filter=blob:none --no-checkout`). No checkout, no hooks, no submodules. No code from the repository is executed.
2. Record the commit hash and commit date. This pins the snapshot of that repository.
3. List the tree (paths, blob hashes, modes).
4. Detect vendored framework trees by marker files. A directory is an ESP-IDF tree when it holds `components/esptool_py/Kconfig.projbuild` together with `tools/idf.py` or `make/project.mk`. A directory is a Zephyr tree when it holds `kernel/Kconfig` together with `scripts/kconfig/kconfig.py` or `Kconfig.zephyr`. A repository whose root is such a tree is a framework copy.
5. Fetch these blobs outside vendored trees, in one batched request: every file whose name starts with `sdkconfig`, every `.conf` file, every `CMakeLists.txt`, every `Makefile` that sits beside a `main` directory or an `sdkconfig` file, the files `dependencies.lock`, `idf_component.yml`, `west.yml`, `platformio.ini` and `.gitmodules`, any `.csv` file with `partition` in its name, and the workflow files under `.github/workflows`.
6. Limits: at most 4,000 blobs per repository, at most 400 kB per blob, no symbolic links. Every blob dropped by a limit is counted.
7. Configuration files (`sdkconfig` and `.conf`) are stored in filtered form. Only assignments, explicit "is not set" lines and the generated header lines are kept. A file with no such line is not stored.
8. Redaction at ingestion: the value of any symbol whose name contains PASSWORD, PASSWD, PASSPHRASE, PSK, SECRET, TOKEN, APIKEY, API_KEY, PRIVATE_KEY, SSID, USERNAME, _PASS_, _PWD, or ends in _PASS or _KEY, is replaced by the word REDACTED before the file is written to disk. The same happens to a quoted string of ten or more characters under a name that contains AUTH or CREDENTIAL, and to an opaque key like string of twenty or more characters under any name that does not denote a board, file, path, version, host or similar identifier. User information inside an address is removed. Switch values (`y`, `n`, empty) are never changed. Credentials are not analysed in this study.
9. Build files and workflow files are never stored. Only extracted facts are kept: whether a `CMakeLists.txt` declares an ESP-IDF project or a Zephyr application, the values it sets for the configuration file variables, the board and the target, whether a `Makefile` declares a legacy ESP-IDF project, the platform, framework and board keys of `platformio.ini`, and the container image or framework release named in a workflow file. Other metadata files are stored after lines that mention a token, password or secret are dropped.
10. Tree listing: the path and the blob hash of every file outside vendored trees, at most 5,000 files per repository, and a count of files per extension. Blob hashes are also kept for submodule entries. A blob hash identifies file content without storing it.
11. History metadata: a commits only fetch of at most 5,000 commits gives the number of commits, the date of the first commit and the number of distinct author addresses. The addresses themselves are not stored.
12. Blobs are stored once per blob hash.

## 5. Exclusions (all counted and reported)

- Repositories flagged as forks.
- The frameworks' own repositories and repositories that are framework copies (step 4).
- Files inside vendored framework trees.
- Upstream copies. A project is an upstream copy when every file in its directory has the blob hash of a file in a tagged release of an upstream reference repository. The reference set is `espressif/esp-idf`, `zephyrproject-rtos/zephyr`, `nrfconnect/sdk-nrf` and `mcu-tools/mcuboot`. Another upstream repository may be added only by this rule: it is the origin of copied projects found in at least 1% of candidate repositories, and the addition is dated and made before outcome data is analysed. A project that changed or added at least one file stays in the study with all its files, because keeping an example's configuration is itself a configuration choice.
- Duplicate projects. Projects in different repositories whose directories hold the same files (same relative paths and blob hashes) are one distinct project. The copy in the repository with the earliest first commit is kept and the number of copies is recorded.
- For both rules these files are ignored when directories are compared: files named `sdkconfig` or `sdkconfig.old`, files under a directory named `build`, and files under directories whose name starts with a dot.
- A project in a repository whose listing was cut at 5,000 files is compared on the listed files only and is flagged.
- Repositories that fail to clone twice, on two different days.

## 6. Failure rules

- A clone that fails or times out (120 seconds) is retried once in the same run and once on a later day.
- An enumeration leaf that errors is retried at the end of the run.
- No rule is added after outcome data is seen.

## 7. What is stored and what is published

Stored privately: search hits, leaf coverage records, tree listings, redacted blobs, per repository records.

Planned public artifact, subject to the owner's approval: the code, the list of repositories with pinned commit hashes and blob hashes, and aggregate tables. No repository is named together with a weak setting.

## 8. Known limits of the frame

- GitHub only, default branch only, forks excluded.
- Code search does not index every repository. The capture and recapture estimate bounds this.
- Search totals are estimates and change between requests. Reported coverage uses the stored totals.

## Change log

- Erratum and correction of the coverage estimate (section 2), 2026-11-30, made after the data of the second frame had been seen. No rule of the collection changed.
  - Interval. The replicate of the bootstrap counted each repository of the drawn bins once. When a repository lies in several sampled bins this is not the statistic of the estimate, and on the final data it put the estimate at the lower end of its own interval. A repository whose files lie in k sampled bins now counts 1/k in each of them, so the full sample gives the estimate and every replicate is the same statistic. The selftest compares the interval with an independent loop and detects the old replicate.
  - Estimate. Section 2 says that every file has the same chance of one in ten, which is true for files. A repository enters the sample when any of its matching files lies in a sampled bin, so a repository whose files span m bins of the axis is sampled with a probability of about 1 - 0.9^m, and on the final data the first frame found such repositories more often. The share in the sample therefore overstates the coverage of repositories. The paper reports the share fixed in section 2 with the corrected interval and, next to it, a design weighted estimate: the multiplicity estimator, in which a repository counts 1/m in each sampled bin that holds one of its files. It is unbiased for totals under the bin sample, and the bootstrap over bins applies unchanged. m comes from the sizes of the repository's matching files at the pinned commit (`tools/fetch_sizes.py`). It uses the route of section 4, a clone without file contents and then the blobs of the matching files, and keeps only path, blob hash and size. A file matches when its base name holds the query's file name term, ignoring case, as the hits do. Two checks: the bins of the hits are compared with the sizes, and ten times the weighted count of repositories that the first frame found is compared with the count of first frame repositories that hold a matching file in their stored listing (a second method). The exploratory comparison of the repositories that the first frame missed or found (part B change log) uses the same weights.
- Erratum and corrections of the code to this text, 2026-11-30, found by an independent review that compared the code with this text. No rule of this text changed. Each item says what the code did and what it does now.
  - Section 3, term depth. The code counted every NOT term twice, so a path of exclusions stopped after four or five terms instead of eight and skipped terms of the list. In E1 this left eight leaves, one in each of the sizes 234 to 241 bytes, whose reported totals exceed what they returned by 5,438 files in all (an upper bound of the files left unread, because the reads of the parent slices cover part of them). E2 and the part of Z1 read so far have no such leaf. From 2026-11-30 the depth counts terms, and the next term is the first term of the list that the path does not use yet. The coverage of E1 was measured on the leaves as they are, so it includes this loss.
  - Section 6. A leaf that errors was retried after one minute. It is now retried at the end of the run. Which files are found does not depend on this.
  - Section 5, duplicates. Copies were compared across all collected repositories, so an older copy in a repository outside the first frame could have removed the population's own copy. Copies are now compared among the projects of each framework's first frame. Whether this changed any project on the data collected so far is recorded in the development log.
  - Section 2, coverage. The bootstrap resampled the parts of a sampled bin instead of the bins and counted a repository once per bin. It now resamples the sampled bins and counts each repository of the drawn bins once. A repository qualifies when it holds a project of the framework that is not an unchanged upstream copy.
  - Sections 2 and 8, wording. The second frame is independent of the first in its queries, not in its source: both use the same code search index, so a repository that the index misses is missed by both. The estimate is therefore the coverage among indexed repositories, and it does not bound the share of repositories that the index misses, as section 8 said.
  - Status labels. Projects of one framework found only by the queries of the other framework were labelled as found by the second frame. They now have their own label. Neither label is part of the population.

- Erratum to 1.4, 2026-11-29, found while checking the claims of the paper draft, no change to the method. The entry for 1.4 calls the files in the oversized byte sizes identical template files. They are not identical: in each of the eleven sizes between 234 and 246 bytes that hold more than 1,000 files, the most common content holds 4 to 16 percent of the retrieved files (measured on that date from the stored blob hashes of the hits, with E1 still running). The limit itself is unchanged and is measured by `src/coverage.py`.

- 1.4, 2026-11-29, during the enumeration of E1. Reason: the search interface ignores the sort parameter. On the five byte sizes read so far with more than 1,000 files, the two sorted reads returned exactly the files of the default order (measured from the stored hits: identical sets on sizes 234 to 238). The sorted reads are dropped. This saves requests and cannot change which files are found. A consequence is recorded as a limit: one byte size with more than 1,000 identical template files cannot be read in full, so file level coverage in those sizes is about one half. Coverage of repositories is higher, because repositories of that kind hold many such files, and it is estimated by the second frame.

- 1.3, 2026-11-29, before any collected file was analysed. Reason: the earlier wording of the copy rule worked on single files, which would have removed projects that only kept an example's build file, and it could not detect copied projects, because listings held paths without hashes.
  - Tree listings keep the blob hash of every listed file (step 10). No new content is stored. Repositories collected before this change are listed again at their pinned commit by `src/relist.py`. A repository whose pinned commit can no longer be fetched is reported.
  - The copy rule now works on whole project directories, and a rule for duplicate projects across repositories is added (section 5).

- 1.2, 2026-11-29, before any request of the second frame (E3, Z3) was sent and before any collected file was analysed. Reason: the code search API slowed to about five requests per minute during the run, so reading the second frame in full (about 394,000 files by the reported totals) was no longer feasible in the collection window.
  - The second frame is read as a one in ten sample of size bins and is used only for the coverage estimate. The population is the first frame. Before this change the population was the union of both frames.
  - Two changes that save requests and do not change which files are found: a single byte size with at most 2,000 results is read in the two sorted orders only, and a content term that does not divide a range is not read again.
  - The first frame queries E1, Z1, E2 and Z2 are unchanged. Part of E1 was already enumerated under the earlier rules. Those results stay valid, because the earlier rules read at least the same files.

- 1.1, 2026-11-29, before any repository was collected. Reasons: safer handling of secrets and less stored data.
  - Configuration files are stored filtered (step 7). Free text comments could hold secrets.
  - The redaction rule is wider (step 8) and leaves switch values alone, because a switch is a setting and not a secret.
  - Build and workflow files are reduced to facts (step 9). They can hold credentials in compiler definitions.
  - `sample.yaml`, `testcase.yaml`, `Kconfig.projbuild` and `VERSION` are no longer fetched. Their presence is read from the tree listing.
  - `.gitmodules` and workflow files are added. They help to infer the framework release of a project.
  - The tree listing is capped (step 10) and history metadata is added (step 11).
