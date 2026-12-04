# Hard questions a reviewer may ask, with honest answers

Written 2026-11-30 (Europe/London) as rule 5.11 asks. Each answer points to where the paper or the repository shows it. Numbers are left to the paper, where they are generated from the analysis output and trace to the verification log.

## Relevance

**Repositories are not products. Why does a census of public source matter?**
A compiled image cannot show whether a protection was switched off on purpose, left at a default or never offered by the framework. Source shows the choice, and with the release line it shows what the default was. The paper does not claim that products ship these configurations. The threats section says that public repositories include personal, example and inactive projects, and the class strata and sensitivity analyses (applications only, repositories with at least ten commits) show how much the results depend on them.

**Most of these projects are hobby projects. Is anything here relevant to industry?**
Partly. The finding that defaults decide the configuration (H1) holds in every sensitivity subset, among them applications only and repositories with at least ten commits. The discussion draws its advice for vendors from that, because a default reaches every project that never touches the option. The paper does not generalise to commercial firmware, which it names as outside the population.

## Correctness of the measurement

**How do you know your effective configuration equals what the build would produce?**
The resolver uses the framework's own Kconfig library, pinned per release. A selftest compares it with the official command line tool for every release line from 4.1 and every chip, with and without a fragment, and it has hand read ground truth and a negative test (method part B, gate 3). The pipeline selftest plants known settings in synthetic projects and must read them back exactly. The resolved configuration is the one that the committed files give: project Kconfig files (25.7 % of projects hold one) and build settings outside the repository are not read, and the build files are read statically, so the paper calls its shares states reconstructed from the committed files. For the ESP-IDF projects without a full file whose build file names defaults files that the stored files cannot show (1,047 projects), an exploratory check finds that leaving them out moves no headline share by more than 0.3 percentage points (`results/explore_selection.json`).

**Why do you not compute the effective configuration for Zephyr?**
Zephyr's effective value depends on the board's own defaults and on the devicetree, so it needs a full build for each board and application. The study compares only what applications write explicitly, and the paper says that this cannot show how often defaults decide the outcome there.

**Which ESP-IDF defaults files are read?**
The files that the project's build file names in `SDKCONFIG_DEFAULTS`, or else `sdkconfig.defaults`, each followed by its variant for the chip target (for example `sdkconfig.defaults.esp32c3`) when both exist. The framework's build reads such a variant only next to its base file, and an empty base file is enough. The rule frozen before the analysis read the variant also when the base file is missing. A pre-submission review found this, and it was corrected on 2026-12-02 (method part B change log) after the build files of eleven releases had been read. 175 of 83,973 projects hold such a variant without its base file: 141 of them moved from the fragments stratum to the none stratum, and the other 34 have a full file, which decides every item on its own. No item's share moved by more than 0.01 percentage points and the H1 median did not move. The results of the frozen rule for these projects stay in `explore_selection.json`, and the pipeline selftest plants both cases.

**Does the none stratum mean that a project holds no configuration file at all?**
No. The strata follow the files that the pipeline reads (method part B, section 4). A project is in the full stratum when its `sdkconfig` is a full file, which carries the header that the framework writes or at least 400 configuration lines. It is in the fragments stratum when it has no full file and at least one defaults file that the build reads holds a configuration line. Every other project is in the none stratum. Such a project can still hold other files whose name starts with `sdkconfig`, for example for continuous integration, for another chip or as a backup, which the default build does not use and the pipeline counts without reading them. A few hold a file named `sdkconfig` that falls short of the rule for a full file, which the pipeline does not read either. The paper used to describe the none stratum as projects without any configuration file. A pre-submission review pointed out that this is not what the stratum means, and the wording of the paper was corrected on 2026-12-02. No rule and no number changed.

**Which Zephyr files are read?**
The files that Zephyr's build would read according to a static reading of the build variables that the application's build file sets: `prj.conf`, or instead the files that `CONF_FILE` names, then those that `EXTRA_CONF_FILE` and `OVERLAY_CONFIG` name. The rule frozen before the analysis also read `prj.conf` when `CONF_FILE` replaces it. This was corrected on 2026-12-01 (method part B change log), with a selftest that shows the replacement and the merge order. The correction moves no Zephyr share by more than 0.11 percentage points, and the frozen results stay in the output. A file that the variables name twice takes effect at its last place, as in Zephyr's merge (corrected on 2026-12-02: 6 applications name a file twice, and no value changes). A static reading cannot see files passed on the command line, list appends or the conditions and comments around an assignment. Applications whose stored files cannot show the selection are counted: 363 whose `CONF_FILE` holds a variable or a file the repository lacks, and, in a broader check added in the second revision round, those whose `EXTRA_CONF_FILE` or `OVERLAY_CONFIG` cannot be resolved (106) or whose build file sets one of the three variables twice with different values (111), 516 in all. In Zephyr 4.5.0 a listed file that does not exist stops the build. Without the 516 applications the three Zephyr shares of the paper move by at most 0.23 percentage points, and both sets of results are in the output.

**How was the catalogue chosen, and is it cherry picked?**
Items enter by three fixed rules on official text only: the help text states a security effect, the framework marks the option as insecure or not for production, or the official security guide names it. A script proves that every symbol exists in an official release and that the quoted evidence is a literal part of the official text. A second rater (the owner) classified a stratified sample of candidates without seeing the catalogue, and the paper reports the agreement. Most disagreements came from rules that the rater's sheet did not state (the exclusions and tier 2). Two rejected Bluetooth options do meet rule A. The catalogue was not changed after the analysis, the paper says so, and a count shows that almost no repository sets those two options.

**The release line of many projects is inferred. Does that bias the results?**
The tests of H3 use only projects whose line comes from stated evidence. A sensitivity analysis uses the previous release line for every project without a full file. The fingerprint of full files was measured against files that state their version. The threats section says that the inference from the commit date can be too new for projects built with an older release, and the hand check confirms it: where the repository names a release that differs from the inferred line, the inferred line is usually the newer one.

**Which items depend on the inferred release line?**
Only the two items whose default changed between release lines: provisioning without security (N8) and HTTP digest authentication (N7b). Their overall safe shares move a lot between the sensitivity subsets, for example N8 from 39.5% overall to 12.1% in full files, so the paper treats their overall shares as dependent on the inference and tests H3 on stated release lines only. The other headline items move by at most 0.5 percentage points.

**The chip of most projects is the framework default. Does a wrong chip matter?**
The build itself uses the default chip unless the developer sets another one with a command that the repository does not record, so the pipeline follows the build. The hand check shows that many such repositories mention another chip elsewhere. No catalogue item has a default that is safe on one chip and unsafe on another in the same release line, so a wrong chip can change which items apply to a project but not the default state of an item.

## The hypotheses

**H1 says that projects keep defaults. Is that not trivial for projects of the none stratum?**
The pipeline reads no configuration file from those projects, so they cannot depart, but they are part of the population, because for them the defaults decide every protection. The result also holds in every stratum and subset of the sensitivity analyses.

**H2 is significant but small. Does it mean anything?**
The effect is small, and the paper says that it is not significant with one project per owner. The excess of weakening comes from the two items whose default changed, in full files. The paper leaves open how much of it was written by developers and how much was carried over from an older release, because full files written before release 5.2 do not say which release generated them.

**H3 looks mechanical: when the default changes, of course the share changes.**
For projects without a full file, the state of the item is the default of the line unless the project sets it, so the test measures whether projects override the new default. They rarely do, which is the point. Full files are reported apart because they keep the values of the release that generated them.

**Why are the intervals clustered by owner?**
One owner often has many repositories with similar configurations. Treating them as independent would make the intervals too narrow. Every repository has a total weight of one, and the bootstrap draws owners. The bootstrap covers sampling variation over owners, not the repositories that the search missed or errors in inferred release lines and chips.

**Why do some values carry a dagger and no interval?**
When fewer than five owners have the event, or fewer than five lack it, the bootstrap is unreliable and the method fixed in advance gives the exact interval of the share of owners with the event. That interval describes owners, not the weighted share of projects, and for one item the weighted share lies outside it. The figures therefore draw no interval for such values, and the tables give the owners' share with its interval apart.

**Is H3 a natural experiment?**
No. It compares the projects on the last release line with the old default with other projects on the first line with the new default. It does not follow the same projects through the change, and for projects without a full file the new state follows from the default unless they set the item. The paper describes it as a comparison of release cohorts and reports the full files apart.

**How do you handle multiple testing?**
The five hypotheses form a family of eleven tests corrected with Holm's procedure. Every other analysis is labelled exploratory in the paper, is not part of the correction and is used to describe where the confirmatory results come from.

## The population

**How complete is the population?**
The paper gives the file coverage of every query and estimates the share of qualifying repositories that the first frame found, using a second frame built on configuration file names. The estimate fixed in advance overstated coverage, because a repository with files in many sampled bins is more likely to be sampled and also more likely to be found. The paper reports it with a corrected interval and a design weighted estimate next to it, which is checked against the size of the first frame by a second method. Both frames use the same search index, so repositories that the index misses are missed by both. An exploratory comparison shows how the missed repositories differ.

**Is the Zephyr population complete?**
Less so than ESP-IDF. The design weighted coverage of Zephyr is about four in five, so the Zephyr results describe the repositories that the first frame found. For ESP-IDF, the repositories that the first frame missed more often hold only build files that many repositories share, which the search returns only in part.

**Code search results change over time. Can anyone repeat the collection?**
Not the search itself, which finds a different set of repositories as its index changes (a rerun sets a GitHub token in `CENSUS_GITHUB_TOKEN`). The public repository lists every collected repository with the commit that was analysed. The collected files are not published, because they would identify repositories with weak settings, and a repository that was deleted or made private since cannot be read again. The README explains the three levels of reproduction: checking the paper's numbers against the published aggregates, collecting the inputs again at the listed commits, and repeating the discovery. Every script runs from pinned versions in the container.

## Process

**What changed after the data had been seen?**
Every change is dated in the change logs of the two method parts, with its reason. The main ones are the correlate models of H5 (both versions are reported), the exploratory analyses (labelled), the corrections found by two independent reviews, and the corrected coverage estimate.

**Who checked the pipeline's reading of the repositories?**
A hand check sample was read by an independent AI agent that had no access to the pipeline or its answers and recorded the file behind every answer. The owner then checked the answers of 20 random rows against the repositories and confirmed all 68 of them. The paper names the reader as an AI agent.

**Does the study expose vulnerable projects?**
The paper names no repository. The public data hold aggregate results and the list of collected repositories and commits, not their configurations. Values of credential like symbols were replaced before anything was stored, and credentials are outside the scope of the study.

**How was AI used?**
Claude Opus 5.5, an AI assistant made by Anthropic, was used through the Claude app and its agent tools. Revision rounds four to six used Claude Fable 5.2. Under the owner's supervision, Claude searched the literature, drafted the study design, checked the validity and accuracy of references, wrote most of the code and scripts, and wrote the repository documentation. The owner conducted the research, read the cited works, reviewed the code and corrected or rewrote parts of it, and wrote most of the tests, which Claude checked. Claude ran the data collection and analysis, and the owner repeated and checked the analysis. Claude classified the catalogue candidates and adjudicated disagreements with the owner's blind second rating of 80 candidates. A Claude agent read the hand check sample of 150 projects, and the owner checked 20 random rows against the repositories and confirmed all 68 answers. A separate Claude agent that had not seen the build process carried out two reviews of the method, code and paper, after which the owner also reviewed the method, code and paper. The owner wrote all manuscript text independently. Figure 1 is the only retained Claude-generated content. The owner ran Paperpal Preflight, an AI language tool, and personally applied its grammar and punctuation suggestions, including equivalent fixes elsewhere. The owner chose the topic and scope, made the study and publication decisions, reviewed the results, approved the changes, made all commits, chose the licence, created and populated the repositories, and takes full responsibility. The README gives the owner's AI use statement. The paper discloses AI use in its Acknowledgment, the Figure 1 caption, the Software subsection and the relevant validation and reliability passages. The AI-assisted steps may share blind spots despite the author's checks. Planted ground truth, the framework's own tools, reference statistics libraries and the author's checks provide additional verification.
