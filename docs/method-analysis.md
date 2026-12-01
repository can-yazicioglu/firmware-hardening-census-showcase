# Method part B: catalogue, measures and analysis (FROZEN 1.1)

Frozen on 2026-11-29 (Europe/London) and committed before any collected project file was analysed (rule 3.13). Part A (`method-collection.md`) defines the population and the collection. This part defines what is measured and how it is tested. Any later change is dated, explained in the change log at the end and made before the affected data is seen. Analyses that are not named here are reported as exploratory.

What had been seen when this file was frozen: the pilot sample (not random, not part of the results, see `plan.md`), the framework releases themselves, and run counters of the collection (how many repositories and files were stored). No setting of any collected project had been counted.

## 1. Research questions

- RQ1 Prevalence. How often is each catalogue item in its safe state in open source ESP-IDF projects, among the projects where the item applies? Which settings of the Zephyr hardening database do Zephyr applications set explicitly?
- RQ2 Defaults. How much of the observed state is the framework default? When a project departs from a default, does it harden or weaken? Does the population follow when the framework changes a default?
- RQ3 Correlates. Which project characteristics go with hardening and with weakening?
- RQ4 Evolution. How did the framework defaults change across release lines, and does the share of hardened projects change across release cohorts?

## 2. Catalogue

- ESP-IDF: `catalogue/esp-idf.json`, built and checked as described in `catalogue/README.md`. Tier 1 items are the main results. Tier 2 items are reported apart.
- Zephyr: `catalogue/zephyr.json`, generated from the project's own hardening database of release 4.5.0. The base profile is the main list. Strict only rules and the symbols with the `NOT_SECURE` marker are reported apart.
- The catalogue files are frozen with this file. A later correction of a factual error in an item (for example a wrong alias) is allowed only when the checker proves it from official files, and it is listed in the change log.

## 3. Units, exclusions and classes

1. Projects are found from the stored facts of build files, by the unit definitions of part A. Every project directory counts, also when it is nested in another project.
2. Exclusions, in this order, each counted: repositories that are framework copies, files inside vendored framework trees, upstream copies, duplicate projects (part A, section 5).
3. Project class. A project is of class "example or test" when a component of its path, in lower case, is or starts with one of: `example`, `sample`, `demo`, `test`, `tutorial`, `template`, or when the repository root holds `idf_component.yml`, `library.json`, `library.properties` or `zephyr/module.yml` and the project is not at the root. All other projects are of class "application". The class is a reporting stratum and a model term. It is not an exclusion.
4. Owner. The part of the repository name before the slash. Owners are the clusters for all uncertainty estimates.

## 4. Configuration of an ESP-IDF project

1. Full file. The file `sdkconfig` in the project directory, when it carries the header that the framework writes or holds at least 400 configuration lines.
2. Fragments. If the project build file sets `SDKCONFIG_DEFAULTS`, the fragments are the files it names that exist in the repository, in that order. Otherwise they are `sdkconfig.defaults` and then `sdkconfig.defaults.<target>` in the project directory. Other files whose name starts with `sdkconfig` (for example files for continuous integration) are counted and not used.
3. Stratum. "full" when a full file exists, else "fragments" when at least one fragment exists, else "none".
4. Target. The first rule that gives an answer: `CONFIG_IDF_TARGET` in the full file, the same symbol in a fragment, `IDF_TARGET` set in the build file, exactly one fragment named `sdkconfig.defaults.<target>`, else `esp32`, which is the framework default.
5. Release line, one of the 19 scanned lines.
   - Full stratum: the version in the file header. Without it, the line under which the largest share of the symbols in the file is defined for the target (ties go to the newest line). This fingerprint is validated on the files that state their version.
   - Other strata: the version in `dependencies.lock`, else a release named in a workflow file, else the newest release line whose first release is not later than the pinned commit date.
   - A version of a line that was not scanned maps to the nearest older scanned line. The rule that gave the answer is stored for every project.
   - First release line. Since release 5.2 the framework writes `CONFIG_IDF_INIT_VERSION`, the release that first generated a full file. Where present it is stored as the first release line of the project.
6. Effective configuration.
   - Full stratum: the values in the file. An item applies when one of its symbols is in the file.
   - Fragments stratum: the framework defaults of the release line and target with the fragments loaded on top, computed by `src/idfconf.py`, which uses the framework's own configuration library.
   - None stratum: the framework defaults of the release line and target.
   - Symbols that a project or an external component defines are unknown to the resolver and are ignored. No Kconfig file of a collected project is parsed.
7. Foreign variants. Some vendor kits reuse the ESP-IDF build files, for example the kit for the ESP8266. A project is a foreign variant, and is excluded and counted, when its target is not a chip target of any scanned ESP-IDF release, when the header of its full file names another framework, when one of its configuration files sets a symbol whose name starts with `CONFIG_ESP8266`, or when fewer than half of the symbols of its full file are defined in the best matching release line. The distribution of that share is reported.

## 5. Measures per project and item

- State and safety: as defined in `src/catalogue.py`. An item that does not exist in the release or cannot be set in the configuration is not applicable and leaves the denominator.
- Default state: the state the item takes when the project configuration is loaded without the symbols of that item. This is the value the framework would choose given everything else the project set.
- Departure: "hardening" when the item is safe and its default state is not, "weakening" when the item is not safe and its default state is, "none" otherwise.
- Explicit: in the fragments stratum, whether a symbol of the item is written in a fragment.

## 6. Estimates

- Weights. Each included project has the weight one divided by the number of included projects of its repository, so that every repository counts once. Unweighted project counts and the repository view "at least one project" are reported next to it.
- Main estimate per item: the weighted share of applicable projects in the safe state, with the number of applicable projects, repositories and owners.
- Intervals: 95% percentile bootstrap over owners, 2,000 resamples, seed 20261129. When fewer than five owners have the event or fewer than five lack it, the interval is the exact Clopper-Pearson interval on owners (an owner has the event when any of its projects has it).
- Reporting strata: stratum of section 4, project class, release cohort (up to 3.3, 4.0 to 4.2, 4.3 to 4.4, 5.0 to 5.1, 5.2 to 5.3, 5.4 to 5.5, 6.0 and later), target.
- Items with fewer than 30 applicable owners are listed with counts only.

## 7. Confirmatory analyses

The family for the Holm correction is the set of tests marked (T) below. The level is 0.05, two sided.

- H1, default following (criterion, no test). For each tier 1 item with at least 100 applicable owners, the weighted share of applicable projects with departure "none" is computed. The claim "projects follow the defaults" counts as supported when the median of these shares is at least 0.95 and the lower bound of its bootstrap interval is at least 0.90.
- H2, asymmetry (T, one test). For each owner two rates are computed over its applicable project and tier 1 item pairs: the hardening rate (hardening departures divided by pairs whose default state is not safe) and the weakening rate (weakening departures divided by pairs whose default state is safe). Wilcoxon signed rank test on the differences over owners with both denominators above zero. Effect size: matched pairs rank biserial correlation, and both pooled rates with intervals.
- H3, default changes (T, one test per item). Two items changed their default class between consecutive release lines on every target: HTTP digest authentication support (on in 4.4, off from 5.0) and provisioning without security (on up to 5.5, off from 6.0). For each, the safe share among applicable projects of the last line before the change is compared with the first line after it, using only projects whose release line comes from stated evidence (file header, lock file or workflow file). Difference of weighted shares with a bootstrap interval and a bootstrap p value. The result is also shown apart for the full stratum, because a full file keeps the values written by the release that first generated it. Where the first release line is known, the share of projects that were first generated before the change and still hold the old default is reported (descriptive).
- H4, trend (T, two tests). Cochran-Armitage trend test across the release cohorts for (a) the compiler stack protector being on and (b) at least one tier 1 hardening departure. One project per owner, drawn at random with the seed above, so that observations are independent.
- H5, correlates (T, six tests). Two logistic regressions at project level with standard errors clustered by owner. Outcomes: at least one tier 1 hardening departure, and at least one tier 1 weakening departure. Terms: owner is an organisation, a workflow file exists, project class, base 2 logarithm of the commit count, base 2 logarithm of one plus the author count, repository age in years, release cohort, chip architecture (Xtensa or RISC-V), Bluetooth enabled, stratum. The tested terms are the first three in each model. Odds ratios with 95% intervals are reported for all terms.

From version 1.1 the two models are fitted on projects with a configuration file (full and fragments strata), with the fragments stratum as the reference. The models as specified in 1.0 are also reported. See the change log.

Popularity counts (stars) are not part of the models, because the interface that returns them could not be queried for the whole population in this study. This is a stated limit.

## 8. Descriptive analyses

- The table of framework defaults per release line and target for every item (already computable from the framework alone) and the list of default changes.
- Prevalence tables for RQ1 with the strata of section 6.
- Co-occurrence of secure boot, flash encryption, signed applications, anti-rollback and download mode restriction.
- Zephyr. An application's own configuration is `prj.conf` in its directory plus the files named by `CONF_FILE`, `EXTRA_CONF_FILE` or `OVERLAY_CONFIG` in its build file that exist in the repository. For each rule of the hardening database: the weighted share of applications that set the symbol in line with the rule, against the rule, or not at all. The same for the `NOT_SECURE` symbols and for four context settings (MCUboot, TF-M, user mode, stack canaries). Board files are reported apart. Effective values are not computed for Zephyr, because they depend on board defaults and the devicetree. Zephyr results are therefore statements about explicit choices only.
- The two frameworks are compared only on explicit choices: the share of projects with at least one explicit setting towards the safe side and at least one towards the unsafe side.

## 9. Validation and second methods

- Resolver selftest (`tools/selftest_resolver.py`): hand read ground truth, a negative test, and exact agreement with the official command line tool for every release line from 4.1 and every target, with and without a fragment.
- Round trip on collected data: for projects that hold both fragments and a full file, the fragments are resolved and compared with the full file, item by item. Agreement is reported per item. If overall agreement on applicable items is below 90%, the fragments stratum is reported on explicit settings only.
- Fingerprint accuracy for the release line, on full files that state their version: share with the exact line and share within one line.
- Second method for headline numbers: counts for secure boot, flash encryption, the stack protector and skipped server verification in the full stratum are repeated by a plain text count that shares no code with the pipeline. The two must agree exactly.
- Planted ground truth (rule 3.21): a synthetic repository set with known settings runs through the whole pipeline in the selftest and must give the known counts. A clean set must give zero.
- Hand check: a seeded random sample of 100 ESP-IDF projects and 50 Zephyr applications is inspected by hand for unit, class, target and release line. Agreement is reported.
- Statistics come from SciPy and statsmodels. Own code (weights, bootstrap) is checked against them on a case without clustering, and the check is logged.

## 10. Sensitivity analyses

- Full stratum only.
- Class "application" only.
- One project per owner.
- Fragments and none strata resolved with the previous release line.
- Without repositories with fewer than ten commits.
- Projects whose release line comes from stated evidence only.

## 11. Reporting and ethics

- Only aggregates are reported. No repository is named together with a weak setting. No maintainer is contacted without the owner's written approval.
- A setting in a source tree is not proof of the state of a shipped device, and a weak setting is not proof of an exploitable device. The paper says which of the two was shown.
- Credentials are not analysed. Their values were removed when files were stored.
- Every number in the paper is traceable to a script output recorded in `verification-log.md`.

## 12. Known limits

- GitHub, default branch, non-fork repositories, one snapshot.
- The release line and target are inferred for part of the population. The rule used is stored and results are shown by rule.
- A committed full file may be older than the code beside it.
- The catalogue was classified in a single pass without a second independent rater.
- Zephyr is measured on explicit settings only.
- Popularity is not modelled.

## Change log

- Corrections of the code to this text, 2026-11-30, found by an independent review that compared the code with this text, after the ESP-IDF data had been analysed. No rule of this text changed.
  - Section 5, explicit settings. A symbol written only in the defaults file for the chip target (`sdkconfig.defaults.<target>`) was applied but not counted as explicit. It is now explicit.
  - Section 7, H2. The two pooled rates had no intervals. They now have the owner bootstrap interval of section 6.
  - Section 9, fingerprint accuracy. "Within one line" compared major times ten plus minor, so 5.5 and 6.0 counted as five lines apart. Lines are now adjacent when they are neighbours in the list of scanned lines.
  - Section 10. The weights of a sensitivity subset are recomputed on the subset, so that each of its repositories counts once.
  - Section 4.5, lock files. The pattern for the framework version in `dependencies.lock` could run past an `idf` entry without a version into the next dependency and take that version. The version is now read only inside the block of the `idf` entry.
  - Section 6. Items with fewer than 30 applicable owners reached the paper's number file as shares. They are now written as counts only.
- Clarifications of section 4, 2026-11-30. They describe what the code did from the start, which follows the framework's own build.
  - 4.2. Every named defaults file is followed by `<name>.<target>` when that file exists, as the framework's `tools/cmake/kconfig.cmake` does. The text named this only for the default file names.
  - 4.5. A line that does not support the project's target (for example a commit date before the chip was supported) is replaced by the oldest scanned line that supports it. The number of such projects is reported.
  - Section 5. In a full file, an item whose state in the file differs from the state the release's tree computes for the same values (mostly a symbol that an older patch release did not write) gets no departure. The number of such projects is reported in the validation output.
  - Section 7. Minimum counts below which a test is not run: H2 needs ten owners with a non zero difference, H4 five events and five non events, H5 twenty events and twenty non events. The H5 reference cohort is the most common cohort of the data. Repository age is the time from the first to the last commit, and for histories cut at 5,000 commits the first commit is the oldest one read.
  - Section 8, Zephyr. The frozen rule reads `prj.conf` together with the files that `CONF_FILE` names. Zephyr's build reads `prj.conf` only when `CONF_FILE` is not set, so for applications that set `CONF_FILE` the rule can count a setting that their build does not read. This is a known limit of the rule as frozen.
- Frame gap comparison, 2026-11-30, reporting added after its results were seen: the paper also gives the one compared item that differs by more than one point (provisioning without security) and an estimate of how much counting the missed repositories would move its share (the missed share of the compared repositories times the difference). It also states the largest difference of the other compared items. Nothing else changed.
- Second rater of the catalogue, 2026-11-30, added after this text was frozen and before any answer of the rater was seen. It supersedes the known limit that the catalogue was classified in a single pass. A seeded sample of 40 included and 40 rejected candidates (`tools/catalogue_second_rater.py`) was classified by the owner without access to the decisions, on a sheet that stated the three inclusion rules of the catalogue but not its exclusions and not its tier 2 rule. After the comparison every disagreement was adjudicated in `catalogue/second-rater-adjudication.tsv`, and the tool checks that the file names exactly the disagreements. Two rejected Bluetooth bonding options meet rule A. The catalogue stays as frozen, because the data had been analysed, and an exploratory count (`tools/explore_rater_items.py`) bounds what leaving them out changes.
- Hand check outcomes, 2026-11-30, reporting only: the paper gives the direction of the disagreements (units the pipeline counted and the reader did not, inferred release lines that were newer than the named line), and the report compares the defaults of every item across chips within each release line, because the chip is inferred for part of the projects.
- Frame gap comparison, 2026-11-30, a repository level measure added after the copy effect of the search was seen in the coverage check: the share of repositories whose every project build file is held with the same content by ten or more collected repositories.
- Frame gap comparison, 2026-11-30, weights: the groups are now weighted by the design weight k/m of each repository (part A change log of the same day), because the plain sample holds too many repositories with many configuration files. The unweighted comparison stays in the output. The intervals treat the weights as fixed.
- Hand check of section 9, 2026-11-30, the owner's spot check: the owner checked the answers of the 20 seeded random rows (68 answers) against the repositories, on a page that linked each answer to the lines its reader cited, without the pipeline's answers. He confirmed all 68. His stamps are kept in `out/hand_check/spot.csv` and his pasted results in `out/hand_check/spot_owner_results.txt`.
- Hand check of section 9, 2026-11-30, chosen by the owner before any answer of the check was seen. The sample is read by an AI agent that has no access to the pipeline or its answers. It reads each repository at its pinned commit and records every answer with the file it took it from. The owner then checks 20 seeded random rows of these answers against the repositories (`tools/hand_check_sample.py spot`). The paper names the reader an AI agent and reports its agreement with the pipeline next to the share of its answers that the owner confirmed. The sample and the columns are unchanged.
- Exploratory comparison of the coverage gap, 2026-11-30, added after the ESP-IDF data and the draft coverage estimate had been seen. Within the sampled bins of the second frame (E3), the qualifying repositories are split into those that the first frame found and those it missed, their projects are evaluated by stage 2 like the population (`tools/explore_frame_gap.py`), and the shares of strata, classes, departures and main items are compared with owner bootstrap intervals. It describes how the missed repositories differ. It is not part of the confirmatory family and changes no estimate of the population.
- Catalogue display name, 2026-11-30, in answer to the same review. The name of item B3a changed from "JTAG left enabled with secure boot or flash encryption" to "JTAG left enabled with insecure secure boot or development mode flash encryption". The official Kconfig defines its symbol `SECURE_BOOT_ALLOW_JTAG` only when `SECURE_BOOT_INSECURE` or `SECURE_FLASH_ENCRYPTION_MODE_DEVELOPMENT` holds (for example `components/bootloader/Kconfig.projbuild` of v6.1.1, line 1000), so the old name described a wider condition than the item has. Only the name changed. The symbol, polarity, tier, rule and evidence of the item are as frozen, and the checker passes.
- Exploratory analyses, second review, 2026-11-30. H2 without only the pairs of the two changed items in full files that state a first release before the change, and without those and the pairs in files that state none. From 5.2 the build writes `CONFIG_IDF_INIT_VERSION` and sets it to the current release when an existing file has none (`tools/cmake/kconfig.cmake` of v5.2.8, lines 108 to 112), so a file first generated before 5.2 states the first release from 5.2 that regenerated it. The groups of full files in H3 are therefore named by the first release they state, not by the release that first generated them.
- Exploratory analyses, 2026-11-30, added after the ESP-IDF data had been seen, in answer to the same review. They are not part of the confirmatory family of section 7 and carry no Holm correction. The paper labels them as exploratory.
  - H1 and the shares of projects with any departure, for the full and fragments strata apart. The none stratum cannot depart from a default by construction.
  - H2 for the full and fragments strata apart, and H2 without the pairs of the two items whose default changed (N7b, N8) in full files. A full file keeps the value of the release that first generated it, so on a newer line an old default reads as a weakening. The H5 weakening model is refitted on the same basis.
  - H3. For projects without a full file, how many write the changed item themselves. For full files on a line after the change, the safe share by the line that first generated the file (`CONFIG_IDF_INIT_VERSION`, written from 5.2).
  - H4 for the full and fragments strata apart and on stated evidence only, and the mix of strata and line rules in each cohort. The trend figure shows the two tested outcomes with one project per owner, as tested.
  - H1 and H2 repeated in each sensitivity subset.
  - Items by the rule that gave the chip target.
  - Fingerprint accuracy on full files without a version in the header, against the release that a lock file or a workflow file of the same project names.

- 1.0, 2026-11-29. First frozen version. It replaces `method-draft.md`.
- 1.1, 2026-11-29, after the pipeline was first run on the incomplete data (about 53,000 of the projects, collection still running). Section 7, H5. A project of the none stratum has no configuration file, so it cannot depart from any default by construction. In the model of 1.0 its outcome is therefore always zero, the coefficients of the stratum terms diverge (separation), and the stratum terms are not estimable. This is a specification error in 1.0, found when the models were first fitted. The tested terms of H5 had been seen on the incomplete data at that point, so this change is not blind to them. To keep the analysis honest both versions are reported: the model as frozen in 1.0 (with the separation flagged) and the amended model on projects with a configuration file, which is the confirmatory one. No other part of the analysis changed.

- Corrections and additions of 2026-12-01, after a pre-submission review of the paper, made after every result had been seen. The rules of this text that are not named here are unchanged, and every result of the frozen rules stays in the output next to the corrected one.
  - Section 8, Zephyr files (correction). Zephyr's build reads `prj.conf` only when `CONF_FILE` is not set. In the pinned 4.5.0, `cmake/modules/configuration_files.cmake` looks for `prj.conf` only if `CONF_FILE` is not defined and merges `OVERLAY_CONFIG` into `EXTRA_CONF_FILE`, and `cmake/modules/kconfig.cmake` merges the `CONF_FILE` files before the `EXTRA_CONF_FILE` files. `src/zephyr_explicit.py` now reads the files that `CONF_FILE` names in place of `prj.conf`, then those of `EXTRA_CONF_FILE` and `OVERLAY_CONFIG` (in the frozen order between the two). An application whose `CONF_FILE` holds a variable, a path outside the application or a name the repository does not hold is marked as unresolved, and the results are also given without these applications (`without_unresolved_selection`). The results of the frozen rule stay in `zephyr_results.json` under `frozen_rule` and reproduce the earlier run exactly. `tools/selftest_zephyr_files.py` checks the replacement, the merge order and a negative test that fails for the frozen rule. Of 29,758 applications, 603 set `CONF_FILE`, 363 of them unresolved. The files change for 208 applications (21 of them resolved) and a verdict changes for 28. No share of the Zephyr results moves by more than 0.11 percentage points.
  - Section 6, intervals (reporting). The interval of the small count rule is the exact interval of the share of owners with the event, not of the weighted share, and for item B8a the weighted share lies outside it. Figures no longer draw it as the interval of the share, and tables give the owners' share with its interval apart. The results files keep it as computed, marked `clopper_pearson_on_owners`.
  - Section 10, sensitivity (addition). Items N8 and N7b, whose defaults depend on the release line, are added to the headline items of every sensitivity analysis, because the paper reports their overall shares. Stage 2 one line older was run again for this from the restored collection, with the same code and inputs as the main run.
  - Exploratory checks (`tools/explore_validation.py`). The diagnostic of section 5 (an item whose state in a full file differs from the state the release's tree computes) by kind, the tier 1 pairs that the prevalence counts but the departures leave out, the round trip of section 9 per headline item and direction and by whether the project holds its own Kconfig files, and a bound on what the two Bluetooth options that the catalogue missed could change.
  - Section 6, weights (wording). Every repository has a total weight of one in the population. Within the projects to which an item applies, its weight is the share of its projects to which the item applies, so a repository counts at most once there.

- Additions of 2026-12-01, second revision round, after a second pre-submission review of the paper, made after every result had been seen. Nothing above changes, and every earlier result stays in the output.
  - Section 8, Zephyr files (sensitivity, addition). The files are selected by a static reading of the build variables that the stored build file sets. The flag of the correction above marks a selection as unresolved from `CONF_FILE` alone. A broader check (`selection_unresolved` in `src/zephyr_explicit.py`) also marks an `EXTRA_CONF_FILE` or `OVERLAY_CONFIG` value that holds a variable, a path outside the application directory, a word that is not a file name (for example a CMake cache option) or a name that the repository does not hold, and a build file that sets one of the three variables more than once with different values, which the static reading resolves to the first value. In the pinned 4.5.0, `cmake/modules/kconfig.cmake` stops the build with "File not found" when a listed file does not exist, so the stored files of such an application cannot show what its build reads. The results without every application that the broader check marks are added as `without_any_unresolved_selection`, and the counts of each kind are in `selection`. The `CONF_FILE` flag and its results are kept for comparison. `tools/selftest_zephyr_files.py` has fixtures for each kind and a negative test. A static reading cannot see files passed on the command line, list appends, or the conditions and comments around an assignment.
  - Exploratory check of the ESP-IDF defaults files (`tools/explore_selection.py`). Section 4 reads the defaults files that a build file names in `SDKCONFIG_DEFAULTS` by the same kind of static reading. The check marks the projects whose stored files cannot show that selection (same kinds as above) and computes the headline shares and the H1 median without the marked projects that lack a full file (a full file decides every item on its own), with the code of stage 3.
  - Exploratory checks (`tools/explore_validation.py`, additions). The pairs left out of the departures per tier 1 item with the item's two denominators, the round trip of every tier 1 item in both directions, the number of the 45 items of H1 whose share at the default is at least 0.90, 0.95, 0.98 and 0.99 with the items below 0.98, and the bound for the two Bluetooth options in percentage points rounded up, as an upper limit must not be rounded down.
  - Reporting. The H1 median and its interval are also given with two decimals, because with one decimal the interval reads as a single value. The published results of the public copy add the outputs of the two exploratory tools.
