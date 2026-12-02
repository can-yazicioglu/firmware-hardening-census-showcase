# Background primer

Written by Claude on 2026-11-30 (Europe/London) for the owner, as rule 5.11 asks. It explains the ideas the paper rests on in plain words, so that every sentence of the paper can be explained and defended. Numbers are not repeated here. They are in the paper, generated from the analysis output, and each traces to the verification log.

## 1. What a firmware framework configures

A microcontroller has no operating system in the desktop sense. The firmware is one program that holds the application, the framework (drivers, network stack, update code) and, often, a small real time kernel. ESP-IDF is the framework of Espressif for its ESP32 chips. Zephyr is a real time operating system with its own build system, used on many vendors' chips.

Both are configured with Kconfig, the configuration language of the Linux kernel. Every feature is a symbol, for example `CONFIG_SECURE_BOOT` or `CONFIG_COMPILER_STACK_CHECK_MODE_STRONG`. Each symbol has a type (bool, int, string, choice), a default and dependencies. A symbol is visible only when its dependencies hold, and a symbol that is not visible takes no value from the developer.

## 2. Where an ESP-IDF project's configuration comes from

- The framework's own `Kconfig` files define the symbols and their defaults for one release.
- A project may commit `sdkconfig.defaults` (and variants such as `sdkconfig.defaults.esp32s3` for one chip, which the build reads only next to `sdkconfig.defaults`). These fragments hold only the values the developer chose. The build applies them on top of the framework defaults.
- The build writes the complete result to `sdkconfig`, a full configuration file. Many projects commit it. It records every visible symbol, also those that the developer never touched.
- The effective configuration is what the build would use. We compute it with the framework's own Kconfig library (esp-idf-kconfig), for the release line of the project and its chip, exactly as `idf.py` would.

The study's strata follow the files that the pipeline reads: full (the project's `sdkconfig` is a full file, which carries the header that the framework writes or at least 400 configuration lines), fragments (no full file, and at least one defaults file that the build reads holds a configuration line) and none (neither, so the defaults decide everything). A project of the none stratum can still hold other configuration files, for example for continuous integration or for another chip, which the pipeline does not read.

## 3. Defaults, departures and polarity

The catalogue lists the security relevant options, each with a polarity. For a protection (secure boot, flash encryption, stack protector, certificate expiry check) the safe state is on. For a weakening (insecure TLS options, update over plain HTTP, provisioning without security) the safe state is off.

A departure is a value that differs from the default of the project's release line and chip. A departure towards the safe state is hardening, towards the unsafe state is weakening. In a fragment every departure was written by the developer. In a full file a value can also be a default of the older release that generated the file, carried over after the framework changed the default. This is why full files are reported apart and why the stated origin of a full file matters.

## 4. Release lines and why they matter

ESP-IDF releases come in lines (4.4, 5.0, 5.1 and so on). Defaults can change between lines, and so can the set of symbols. The study evaluates each project against its own line. The line comes from stated evidence where it exists (the header of a full file, a lock file, a workflow file) and is otherwise inferred (a fingerprint of the symbols of a full file, or the newest line released before the project's last commit). Every project stores the rule that gave its line, and the tests of H3 use stated evidence only.

From release 5.2 a full file states the release that first generated it (`CONFIG_IDF_INIT_VERSION`). A later release keeps that value when it regenerates the file. This lets the study tell a file that was generated before a default changed from one generated after it.

From release 6.0 a full file also marks which values were defaults when it was written. Older files have no such marks, which is why carried over defaults remain a problem for files written before 6.0.

## 5. Zephyr in this study

Zephyr applications set symbols in `prj.conf` and further fragments, but boards and the devicetree add their own defaults. The effective value therefore depends on the board, and computing it would need a full build for every board. The study therefore compares only the explicit settings of each application with Zephyr's own hardening recommendations, and says so.

## 6. The population and the two frames

The population is every public, non fork GitHub repository that code search returns for four queries on build files (the first frame). Code search returns at most 1,000 results per query, so each query is split by file size until every slice is small enough.

A second frame searches configuration file names (`sdkconfig`, `prj.conf`) in a one in ten sample of file size bins. It only serves to estimate how many repositories the first frame misses. A repository enters this sample when any of its matching files lies in a sampled bin, so a repository with files in many bins is sampled more often. The design weighted estimate counts each repository once in expectation by weighting it with the inverse of the number of bins its files span (a multiplicity estimator).

## 7. Weights and uncertainty

- Every repository counts once: a repository with many projects gives each project the weight one divided by the number of its projects.
- Owners (users or organisations) are the clusters of the uncertainty. The 95% intervals come from a bootstrap that draws owners with replacement. When events are rare, the paper gives an exact interval for the share of owners instead, marked with a dagger.
- Five confirmatory hypotheses (H1 to H5) were fixed in advance. Their eleven tests are corrected with Holm's procedure. Everything else is labelled exploratory.

## 8. What the study cannot show

- A configuration in a repository is not proof of what a shipped device runs. Products may set options in their own build system or in factory provisioning.
- Some protections have a development mode and a release mode for production (flash encryption, whose development mode the configuration menu labels NOT SECURE). Public repositories may therefore show development settings rather than what products ship, so a low share in public repositories does not show that products lack a protection.
- The study measures configuration, not exploitability.
