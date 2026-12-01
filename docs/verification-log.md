# Verification log

Appended by `scripts/gate.sh`. Entries are never deleted (rule 5.3). Times are Europe/London.

## 2026-11-29 16:56 GMT gate 0: FAIL

Run as `scripts/gate.sh 0` at commit `no commit yet`.

- PASS toolchain present. Command: `toolchain_present`. Output: `git version 2.43.0 ruff 0.16.9 version: 0.11.0 `
- PASS third party pins match local clones and upstream tags. Command: `scripts/check_pins.sh --remote`. Output: `PASS pin esp-idf v5.5.4 upstream tag 735507283d5b2f9fb363a1901172dbd9e847945d PASS pin zephyr v4.3.0 local HEAD 3568e1b6d5cdd51a6b964a2a1d6d29200fea2056 PASS pin zephyr v4.3.0 upstream tag 3568e1b6d5cdd51a6b964a2a1d6d292`
- PASS python lint clean. Command: `ruff check src tools`. Output: `All checks passed! `
- PASS shell lint clean. Command: `shell_lint`. Output: ` `
- PASS prose style. Command: `scripts/check_prose.sh`. Output: `PASS prose style: no em dash, en dash or semicolon in prose `
- FAIL collector refuses root. Command: `refuses_root src/collect.py`. Output: ` `
- FAIL analysis refuses root. Command: `refuses_root src/pilot_analyze.py`. Output: ` `
- PASS parser selftest with planted ground truth. Command: `scripts/as_census.sh python3 -I tools/selftest_parser.py`. Output: `planted settings read back exactly: PASS negative test detects a wrong expectation: PASS `
- PASS pilot samples present, 350 repositories each. Command: `pilot_present`. Output: `esp=350 zephyr=350 `
- PASS pilot counts agree between parser and grep. Command: `scripts/as_census.sh tools/crosscheck_pilot.sh data/pilot_esp`. Output: `PASS repos with TLS server verification skipped parser=20 grep=20 PASS repos with stack protector on parser=25 grep=25 PASS files with secure boot on parser=0 grep=0 `

## 2026-11-29 16:58 GMT gate 0: PASS

Run as `scripts/gate.sh 0` at commit `no commit yet`.

- PASS toolchain present. Command: `toolchain_present`. Output: `git version 2.43.0 ruff 0.16.9 version: 0.11.0 `
- PASS third party pins match local clones and upstream tags. Command: `scripts/check_pins.sh --remote`. Output: `PASS pin esp-idf v5.5.4 upstream tag 735507283d5b2f9fb363a1901172dbd9e847945d PASS pin zephyr v4.3.0 local HEAD 3568e1b6d5cdd51a6b964a2a1d6d29200fea2056 PASS pin zephyr v4.3.0 upstream tag 3568e1b6d5cdd51a6b964a2a1d6d292`
- PASS python lint clean. Command: `ruff check src tools`. Output: `All checks passed! `
- PASS shell lint clean. Command: `shell_lint`. Output: ` `
- PASS prose style. Command: `scripts/check_prose.sh`. Output: `PASS prose style: no em dash, en dash or semicolon in prose `
- PASS collector refuses root. Command: `refuses_root src/collect.py`. Output: `exit=1 message=refusing to run as root. Use scripts/as_census.sh `
- PASS analysis refuses root. Command: `refuses_root src/pilot_analyze.py`. Output: `exit=1 message=refusing to run as root. Use scripts/as_census.sh `
- PASS parser selftest with planted ground truth. Command: `scripts/as_census.sh python3 -I tools/selftest_parser.py`. Output: `planted settings read back exactly: PASS negative test detects a wrong expectation: PASS `
- PASS pilot samples present, 350 repositories each. Command: `pilot_present`. Output: `esp=350 zephyr=350 `
- PASS pilot counts agree between parser and grep. Command: `scripts/as_census.sh tools/crosscheck_pilot.sh data/pilot_esp`. Output: `PASS repos with TLS server verification skipped parser=20 grep=20 PASS repos with stack protector on parser=25 grep=25 PASS files with secure boot on parser=0 grep=0 `

## 2026-11-29 17:00 GMT gate 0: PASS

Run as `scripts/gate.sh 0` at commit `no commit yet`.

- PASS toolchain present. Command: `toolchain_present`. Output: `git version 2.43.0 ruff 0.16.9 version: 0.11.0 `
- PASS third party pins match local clones and upstream tags. Command: `scripts/check_pins.sh --remote`. Output: `PASS pin esp-idf v5.5.4 upstream tag 735507283d5b2f9fb363a1901172dbd9e847945d PASS pin zephyr v4.3.0 local HEAD 3568e1b6d5cdd51a6b964a2a1d6d29200fea2056 PASS pin zephyr v4.3.0 upstream tag 3568e1b6d5cdd51a6b964a2a1d6d292`
- PASS python lint clean. Command: `ruff check src tools`. Output: `All checks passed! `
- PASS shell lint clean. Command: `shell_lint`. Output: ` `
- PASS prose style. Command: `scripts/check_prose.sh`. Output: `PASS prose style: no em dash, en dash or semicolon in prose `
- PASS collector refuses root. Command: `refuses_root src/collect.py`. Output: `exit=1 message=refusing to run as root. Use scripts/as_census.sh `
- PASS analysis refuses root. Command: `refuses_root src/pilot_analyze.py`. Output: `exit=1 message=refusing to run as root. Use scripts/as_census.sh `
- PASS parser selftest with planted ground truth. Command: `scripts/as_census.sh python3 -I tools/selftest_parser.py`. Output: `planted settings read back exactly: PASS negative test detects a wrong expectation: PASS `
- PASS pilot samples present, 350 repositories each. Command: `pilot_present`. Output: `esp=350 zephyr=350 `
- PASS pilot counts agree between parser and grep. Command: `scripts/as_census.sh tools/crosscheck_pilot.sh data/pilot_esp`. Output: `PASS repos with TLS server verification skipped parser=20 grep=20 PASS repos with stack protector on parser=25 grep=25 PASS files with secure boot on parser=0 grep=0 `

## 2026-11-29 17:15 GMT gate 0: PASS

Run as `scripts/gate.sh 0` at commit `no commit yet`.

- PASS toolchain present. Command: `toolchain_present`. Output: `git version 2.43.0 ruff 0.17.6 version: 0.11.0 `
- PASS third party pins match local clones and upstream tags. Command: `scripts/check_pins.sh --remote`. Output: `PASS pin esp-idf v5.5.4 upstream tag 735507283d5b2f9fb363a1901172dbd9e847945d PASS pin zephyr v4.3.0 local HEAD 3568e1b6d5cdd51a6b964a2a1d6d29200fea2056 PASS pin zephyr v4.3.0 upstream tag 3568e1b6d5cdd51a6b964a2a1d6d292`
- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed! `
- PASS shell lint clean. Command: `shell_lint`. Output: ` `
- PASS prose style. Command: `scripts/check_prose.sh`. Output: `PASS prose style: no em dash, en dash or semicolon in prose `
- PASS collector refuses root. Command: `refuses_root src/collect.py`. Output: `exit=1 message=refusing to run as root. Use scripts/as_census.sh `
- PASS analysis refuses root. Command: `refuses_root src/pilot_analyze.py`. Output: `exit=1 message=refusing to run as root. Use scripts/as_census.sh `
- PASS parser selftest with planted ground truth. Command: `scripts/as_census.sh python3 -I tools/selftest_parser.py`. Output: `planted settings read back exactly: PASS negative test detects a wrong expectation: PASS `
- PASS pilot samples present, 350 repositories each. Command: `pilot_present`. Output: `esp=350 zephyr=350 `
- PASS pilot counts agree between parser and grep. Command: `scripts/as_census.sh tools/crosscheck_pilot.sh data/pilot_esp`. Output: `PASS repos with TLS server verification skipped parser=20 grep=20 PASS repos with stack protector on parser=25 grep=25 PASS files with secure boot on parser=0 grep=0 `

## 2026-11-29 18:39 GMT gate 1: PASS

Run as `scripts/gate.sh 1` at commit `0dfb5b4`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed! `
- PASS shell lint clean. Command: `shell_lint`. Output: ` `
- PASS prose style. Command: `scripts/check_prose.sh`. Output: `PASS prose style: no em dash, en dash or semicolon in prose `
- PASS release snapshots pinned. Command: `history_pins`. Output: `release snapshots with a recorded commit: 42 `
- PASS catalogue: symbols, evidence quotes and renames proven from official files. Command: `catalogue_checked`. Output: `rename files 465, old names 828, pairs 896, written to out/catalogue/esp-idf.renames.json derived aliases from rename tables 8 catalogue items 82, symbols 137, releases scanned 19, failures 0 `
- PASS catalogue: decision record reproduces byte for byte. Command: `decision_record_reproduces`. Output: `distinct symbols 6855, candidates 744, written to /tmp/tmp.8NZvxqBgIU/cand.tsv {"candidates": 744, "decisions": {"included": 124, "hidden": 97, "parameter": 78, "no_security_effect": 445}, "catalogue_items": 82, "catalog`
- PASS Zephyr reference list reproduces byte for byte. Command: `zephyr_list_reproduces`. Output: `database v4.5.0: rules 70 (base 41, strict only 29), markers 9, entries only in the older database 114, rules without symbol ['BT_KEYS_LOG_LEVEL_DBG', 'BT_SMP_LOG_LEVEL_DBG'] `
- PASS resolver refuses root. Command: `refuses_root src/idfconf.py`. Output: `exit=1 message=refusing to run as root. Use scripts/as_census.sh `
- PASS resolver selftest: ground truth, negative test, official tool agreement. Command: `scripts/as_census.sh /opt/census-venv/bin/python -I tools/selftest_resolver.py data/kconfig-history/esp-idf out/baselines/esp-idf`. Output: `PASS truth v6.1.1 esp32c3 ESP_SYSTEM_MEMPROT expected ('y', True) got ('y', True) PASS negative test: without the capability file the switch resolves to ('n', False), so the truth check can fail PASS official tool agreem`
- PASS redaction selftest with planted secrets. Command: `scripts/as_census.sh python3 -I tools/selftest_redact.py`. Output: `no planted secret survives and every measured setting survives: PASS (config lines 12, redacted 6, leaked [], lost []) negative test detects a surviving value: PASS `
- PASS enumerator and collector refuse root. Command: `refuses_root src/fetch.py`. Output: `exit=1 message=refusing to run as root. Use scripts/as_census.sh `
- PASS method parts A and B frozen and committed. Command: `methods_frozen`. Output: `0dfb5b4 2026-11-29T18:36:27+00:00 Freeze method part B 1.0: catalogue, measures, tests and validation, before any collected file is analysed `

## 2026-11-29 18:41 GMT gate 0: PASS

Run as `scripts/gate.sh 0` at commit `0dfb5b4`.

- PASS toolchain present. Command: `toolchain_present`. Output: `git version 2.43.0 ruff 0.17.6 version: 0.11.0 `
- PASS third party pins match local clones and upstream tags. Command: `scripts/check_pins.sh --remote`. Output: `PASS pin esp-idf v5.5.4 upstream tag 735507283d5b2f9fb363a1901172dbd9e847945d PASS pin zephyr v4.3.0 local HEAD 3568e1b6d5cdd51a6b964a2a1d6d29200fea2056 PASS pin zephyr v4.3.0 upstream tag 3568e1b6d5cdd51a6b964a2a1d6d292`
- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed! `
- PASS shell lint clean. Command: `shell_lint`. Output: ` `
- PASS prose style. Command: `scripts/check_prose.sh`. Output: `PASS prose style: no em dash, en dash or semicolon in prose `
- PASS collector refuses root. Command: `refuses_root src/collect.py`. Output: `exit=1 message=refusing to run as root. Use scripts/as_census.sh `
- PASS analysis refuses root. Command: `refuses_root src/pilot_analyze.py`. Output: `exit=1 message=refusing to run as root. Use scripts/as_census.sh `
- PASS parser selftest with planted ground truth. Command: `scripts/as_census.sh python3 -I tools/selftest_parser.py`. Output: `planted settings read back exactly: PASS negative test detects a wrong expectation: PASS `
- PASS pilot samples present, 350 repositories each. Command: `pilot_present`. Output: `esp=350 zephyr=350 `
- PASS pilot counts agree between parser and grep. Command: `scripts/as_census.sh tools/crosscheck_pilot.sh data/pilot_esp`. Output: `PASS repos with TLS server verification skipped parser=20 grep=20 PASS repos with stack protector on parser=25 grep=25 PASS files with secure boot on parser=0 grep=0 `

## 2026-11-29 18:45 GMT gate 1: PASS

Run as `scripts/gate.sh 1` at commit `b8d4474`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS prose style. Command: `scripts/check_prose.sh`. Output: `PASS prose style: no em dash, en dash or semicolon in prose`
- PASS release snapshots pinned. Command: `history_pins`. Output: `release snapshots with a recorded commit: 42`
- PASS catalogue: symbols, evidence quotes and renames proven from official files. Command: `catalogue_checked`. Output: `catalogue items 82, symbols 137, releases scanned 19, failures 0`
- PASS catalogue: decision record reproduces byte for byte. Command: `decision_record_reproduces`. Output: `{"candidates": 744, "decisions": {"included": 124, "hidden": 97, "parameter": 78, "no_security_effect": 445}, "catalogue_items": 82, "catalogue_items_tier1": 74, "catalogue_items_tier2": 8, "catalogue_symbols": 137, "derived_aliases": 8, "catalogue_symbols_not_found_by_keywords": ["APPTRACE_ENABLE",`
- PASS Zephyr reference list reproduces byte for byte. Command: `zephyr_list_reproduces`. Output: `database v4.5.0: rules 70 (base 41, strict only 29), markers 9, entries only in the older database 114, rules without symbol ['BT_KEYS_LOG_LEVEL_DBG', 'BT_SMP_LOG_LEVEL_DBG']`
- PASS resolver refuses root. Command: `refuses_root src/idfconf.py`. Output: `exit=1 message=refusing to run as root. Use scripts/as_census.sh`
- PASS resolver selftest: ground truth, negative test, official tool agreement. Command: `scripts/as_census.sh /opt/census-venv/bin/python -I tools/selftest_resolver.py data/kconfig-history/esp-idf out/baselines/esp-idf`. Output: `PASS official tool agreement: cases 180, symbols compared 242579, cases with a difference 0`
- PASS redaction selftest with planted secrets. Command: `scripts/as_census.sh python3 -I tools/selftest_redact.py`. Output: `negative test detects a surviving value: PASS`
- PASS enumerator and collector refuse root. Command: `refuses_root src/fetch.py`. Output: `exit=1 message=refusing to run as root. Use scripts/as_census.sh`
- PASS method parts A and B frozen and committed. Command: `methods_frozen`. Output: `0dfb5b4 2026-11-29T18:36:27+00:00 Freeze method part B 1.0: catalogue, measures, tests and validation, before any collected file is analysed`

## 2026-11-29 22:38 GMT gate 3: PASS

Run as `scripts/gate.sh 3` at commit `693beb1`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS prose style. Command: `scripts/check_prose.sh`. Output: `PASS prose style: no em dash, en dash or semicolon in prose`
- PASS upstream reference sets hold every file of the pinned clones. Command: `upstream_sets_complete`. Output: `reference set sizes: esp-idf 132555, zephyr 275755, sdk-nrf 93054, mcuboot 4346. Files of the pinned clones missing from them: esp-idf 0, zephyr 0`
- PASS analysis stages refuse root. Command: `refuses_root src/tables.py`. Output: `exit=1 message=refusing to run as root. Use scripts/as_census.sh`
- PASS resolver selftest: ground truth, negative test, official tool agreement. Command: `scripts/as_census.sh /opt/census-venv/bin/python -I tools/selftest_resolver.py data/kconfig-history/esp-idf out/baselines/esp-idf`. Output: `PASS official tool agreement: cases 180, symbols compared 242579, cases with a difference 0`
- PASS pipeline selftest with planted ground truth, both frameworks. Command: `scripts/as_census.sh python3 -I tools/selftest_pipeline.py data/kconfig-history/esp-idf out/baselines/esp-idf out/catalogue/esp-idf.resolved.json out/catalogue/esp-idf.renames.json out/analysis/release_dates.json /opt/census-venv/bin/python catalogue/zephyr.json`. Output: `pipeline selftest: all planted values came out, clean projects gave no departure`
- PASS statistics code agrees with reference libraries. Command: `scripts/as_census.sh python3 -I tools/selftest_stats.py`. Output: `statistics selftest: all checks passed`

## 2026-11-30 12:48 GMT gate 0: PASS

Run as `scripts/gate.sh 0` at commit `4e4afba`.

- PASS toolchain present. Command: `toolchain_present`. Output: `version: 0.11.0`
- PASS third party pins match local clones and upstream tags. Command: `scripts/check_pins.sh --remote`. Output: `PASS pin zephyr v4.3.0 upstream tag 3568e1b6d5cdd51a6b964a2a1d6d29200fea2056`
- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS prose style. Command: `scripts/check_prose.sh`. Output: `PASS prose style: no em dash, en dash or semicolon in prose`
- PASS collector refuses root. Command: `refuses_root src/collect.py`. Output: `exit=1 message=refusing to run as root. Use scripts/as_census.sh`
- PASS analysis refuses root. Command: `refuses_root src/pilot_analyze.py`. Output: `exit=1 message=refusing to run as root. Use scripts/as_census.sh`
- PASS parser selftest with planted ground truth. Command: `scripts/as_census.sh python3 -I tools/selftest_parser.py`. Output: `negative test detects a wrong expectation: PASS`
- PASS pilot samples present, 350 repositories each. Command: `pilot_present`. Output: `esp=350 zephyr=350`
- PASS pilot counts agree between parser and grep. Command: `scripts/as_census.sh tools/crosscheck_pilot.sh data/pilot_esp`. Output: `PASS files with secure boot on parser=0 grep=0`

## 2026-11-30 12:50 GMT gate 1: PASS

Run as `scripts/gate.sh 1` at commit `4e4afba`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS prose style. Command: `scripts/check_prose.sh`. Output: `PASS prose style: no em dash, en dash or semicolon in prose`
- PASS release snapshots pinned. Command: `history_pins`. Output: `release snapshots with a recorded commit: 42`
- PASS catalogue: symbols, evidence quotes and renames proven from official files. Command: `catalogue_checked`. Output: `catalogue items 82, symbols 137, releases scanned 19, failures 0`
- PASS catalogue: decision record reproduces byte for byte. Command: `decision_record_reproduces`. Output: `{"candidates": 744, "decisions": {"included": 124, "hidden": 97, "parameter": 78, "no_security_effect": 445}, "catalogue_items": 82, "catalogue_items_tier1": 74, "catalogue_items_tier2": 8, "catalogue_symbols": 137, "derived_aliases": 8, "catalogue_symbols_not_found_by_keywords": ["APPTRACE_ENABLE",`
- PASS Zephyr reference list reproduces byte for byte. Command: `zephyr_list_reproduces`. Output: `database v4.5.0: rules 70 (base 41, strict only 29), markers 9, entries only in the older database 114, rules without symbol ['BT_KEYS_LOG_LEVEL_DBG', 'BT_SMP_LOG_LEVEL_DBG']`
- PASS resolver refuses root. Command: `refuses_root src/idfconf.py`. Output: `exit=1 message=refusing to run as root. Use scripts/as_census.sh`
- PASS resolver selftest: ground truth, negative test, official tool agreement. Command: `scripts/as_census.sh /opt/census-venv/bin/python -I tools/selftest_resolver.py data/kconfig-history/esp-idf out/baselines/esp-idf`. Output: `PASS official tool agreement: cases 180, symbols compared 242579, cases with a difference 0`
- PASS redaction selftest with planted secrets. Command: `scripts/as_census.sh python3 -I tools/selftest_redact.py`. Output: `negative test detects a surviving value: PASS`
- PASS enumerator and collector refuse root. Command: `refuses_root src/fetch.py`. Output: `exit=1 message=refusing to run as root. Use scripts/as_census.sh`
- PASS method parts A and B frozen and committed. Command: `methods_frozen`. Output: `2750a44 2026-11-30T11:53:47+00:00 Refuse stale draft inputs and classify changed item pairs by stated origin`

## 2026-11-30 12:51 GMT gate 3 pre-check (work in progress, does not close the phase): PASS

Run as `scripts/gate.sh 3` at commit `4e4afba`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS prose style. Command: `scripts/check_prose.sh`. Output: `PASS prose style: no em dash, en dash or semicolon in prose`
- PASS upstream reference sets hold every file of the pinned clones. Command: `upstream_sets_complete`. Output: `reference set sizes: esp-idf 132555, zephyr 275755, sdk-nrf 93054, mcuboot 4346. Files of the pinned clones missing from them: esp-idf 0, zephyr 0`
- PASS analysis stages refuse root. Command: `refuses_root src/tables.py`. Output: `exit=1 message=refusing to run as root. Use scripts/as_census.sh`
- PASS resolver selftest: ground truth, negative test, official tool agreement. Command: `scripts/as_census.sh /opt/census-venv/bin/python -I tools/selftest_resolver.py data/kconfig-history/esp-idf out/baselines/esp-idf`. Output: `PASS official tool agreement: cases 180, symbols compared 242579, cases with a difference 0`
- PASS pipeline selftest with planted ground truth, both frameworks. Command: `scripts/as_census.sh python3 -I tools/selftest_pipeline.py data/kconfig-history/esp-idf out/baselines/esp-idf out/catalogue/esp-idf.resolved.json out/catalogue/esp-idf.renames.json out/analysis/release_dates.json /opt/census-venv/bin/python catalogue/zephyr.json`. Output: `pipeline selftest: all planted values came out, clean projects gave no departure`
- PASS statistics code agrees with reference libraries. Command: `scripts/as_census.sh python3 -I tools/selftest_stats.py`. Output: `statistics selftest: all checks passed`

## 2026-11-30 14:21 GMT gate 2: PASS

Run as `scripts/gate.sh 2` at commit `6928293`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS prose style. Command: `scripts/check_prose.sh`. Output: `PASS prose style: no em dash, en dash or semicolon in prose`
- PASS all six discovery queries finished. Command: `enumeration_complete`. Output: `queries ['E1', 'E2', 'E3', 'Z1', 'Z2', 'Z3'], not finished []`
- PASS clone retry rule selftest with hand worked cases. Command: `scripts/as_census.sh python3 -I tools/selftest_retry_rule.py`. Output: `negative test detects a wrong expectation: PASS`
- PASS every candidate collected, failures retried on a later day. Command: `collection_complete`. Output: `candidates 39841, without record 0, failed 0, failed without a retry on a later day 0`
- PASS stored files hold no credential (filter applied again, secret patterns). Command: `scripts/as_census.sh python3 -I tools/scan_stored_secrets.py data/census`. Output: `PASS stored secrets: 155270 blobs, 0 of unknown kind, 0 change when filtered again, 0 pattern hits`
- PASS upstream reference sets hold every file of the pinned clones. Command: `upstream_sets_complete`. Output: `reference set sizes: esp-idf 132555, zephyr 275755, sdk-nrf 93054, mcuboot 4346. Files of the pinned clones missing from them: esp-idf 0, zephyr 0`

## 2026-11-30 15:49 GMT gate 3: PASS

Run as `scripts/gate.sh 3` at commit `6928293`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS prose style. Command: `scripts/check_prose.sh`. Output: `PASS prose style: no em dash, en dash or semicolon in prose`
- PASS upstream reference sets hold every file of the pinned clones. Command: `upstream_sets_complete`. Output: `reference set sizes: esp-idf 132555, zephyr 275755, sdk-nrf 93054, mcuboot 4346. Files of the pinned clones missing from them: esp-idf 0, zephyr 0`
- PASS analysis stages refuse root. Command: `refuses_root src/tables.py`. Output: `exit=1 message=refusing to run as root. Use scripts/as_census.sh`
- PASS resolver selftest: ground truth, negative test, official tool agreement. Command: `scripts/as_census.sh /opt/census-venv/bin/python -I tools/selftest_resolver.py data/kconfig-history/esp-idf out/baselines/esp-idf`. Output: `PASS official tool agreement: cases 180, symbols compared 242579, cases with a difference 0`
- PASS pipeline selftest with planted ground truth, both frameworks. Command: `scripts/as_census.sh python3 -I tools/selftest_pipeline.py data/kconfig-history/esp-idf out/baselines/esp-idf out/catalogue/esp-idf.resolved.json out/catalogue/esp-idf.renames.json out/analysis/release_dates.json /opt/census-venv/bin/python catalogue/zephyr.json`. Output: `pipeline selftest: all planted values came out, clean projects gave no departure`
- PASS statistics code agrees with reference libraries. Command: `scripts/as_census.sh python3 -I tools/selftest_stats.py`. Output: `statistics selftest: all checks passed`

## 2026-11-30 15:49 GMT gate 4: FAIL

Run as `scripts/gate.sh 4` at commit `6928293`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- FAIL paper on the final data: build, prose, acronyms, form, worded claims. Command: `scripts/check_paper.sh out/report results.json`. Output: `paper checks: FAIL (1 failing)`
- PASS fingerprint of the final data, so every number of the paper traces to this entry (rule 5.4). Command: `final_fingerprint`. Output: `commit 69282938e294, results.json ca51016e250d7cef, numbers.json 1c917226224b1596, numbers.tex 4b7eeaa688f0d73a, coverage.json a1c5c2badfcefcf9, resolver_selftest.json fc902b004fa23399, projects 83973 repositories 29317 owners 21839 H1 median 0.999 Holm family 11`

## 2026-11-30 15:55 GMT gate 4: PASS

Run as `scripts/gate.sh 4` at commit `6928293`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS paper on the final data: build, prose, acronyms, form, worded claims. Command: `scripts/check_paper.sh out/report results.json`. Output: `paper checks: PASS (0 failing)`
- PASS fingerprint of the final data, so every number of the paper traces to this entry (rule 5.4). Command: `final_fingerprint`. Output: `commit 69282938e294, results.json ca51016e250d7cef, numbers.json 1c917226224b1596, numbers.tex 4b7eeaa688f0d73a, coverage.json a1c5c2badfcefcf9, resolver_selftest.json fc902b004fa23399, projects 83973 repositories 29317 owners 21839 H1 median 0.999 Holm family 11`

## 2026-11-30 16:14 GMT gate 4: PASS

Run as `scripts/gate.sh 4` at commit `7e83eb1`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS paper on the final data: build, prose, acronyms, form, worded claims. Command: `scripts/check_paper.sh out/report results.json`. Output: `paper checks: PASS (0 failing)`
- PASS fingerprint of the final data, so every number of the paper traces to this entry (rule 5.4). Command: `final_fingerprint`. Output: `commit 7e83eb1e100e, results.json ca51016e250d7cef, numbers.json 1c917226224b1596, numbers.tex 4b7eeaa688f0d73a, coverage.json a1c5c2badfcefcf9, resolver_selftest.json fc902b004fa23399, projects 83973 repositories 29317 owners 21839 H1 median 0.999 Holm family 11`

## 2026-11-30 16:18 GMT gate 4: PASS

Run as `scripts/gate.sh 4` at commit `b55948f`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS paper on the final data: build, prose, acronyms, form, worded claims. Command: `scripts/check_paper.sh out/report results.json`. Output: `paper checks: PASS (0 failing)`
- PASS fingerprint of the final data, so every number of the paper traces to this entry (rule 5.4). Command: `final_fingerprint`. Output: `commit b55948fcacb5, results.json ca51016e250d7cef, numbers.json 1c917226224b1596, numbers.tex e25b7c08a6a0da59, coverage.json a1c5c2badfcefcf9, resolver_selftest.json fc902b004fa23399, projects 83973 repositories 29317 owners 21839 H1 median 0.999 Holm family 11`

## 2026-11-30 17:26 GMT gate 3: PASS

Run as `scripts/gate.sh 3` at commit `940d037`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS prose style. Command: `scripts/check_prose.sh`. Output: `PASS prose style: no em dash, en dash or semicolon in prose`
- PASS upstream reference sets hold every file of the pinned clones. Command: `upstream_sets_complete`. Output: `reference set sizes: esp-idf 132555, zephyr 275755, sdk-nrf 93054, mcuboot 4346. Files of the pinned clones missing from them: esp-idf 0, zephyr 0`
- PASS analysis stages refuse root. Command: `refuses_root src/tables.py`. Output: `exit=1 message=refusing to run as root. Use scripts/as_census.sh`
- PASS resolver selftest: ground truth, negative test, official tool agreement. Command: `scripts/as_census.sh /opt/census-venv/bin/python -I tools/selftest_resolver.py data/kconfig-history/esp-idf out/baselines/esp-idf`. Output: `PASS official tool agreement: cases 180, symbols compared 242579, cases with a difference 0`
- PASS pipeline selftest with planted ground truth, both frameworks. Command: `scripts/as_census.sh python3 -I tools/selftest_pipeline.py data/kconfig-history/esp-idf out/baselines/esp-idf out/catalogue/esp-idf.resolved.json out/catalogue/esp-idf.renames.json out/analysis/release_dates.json /opt/census-venv/bin/python catalogue/zephyr.json`. Output: `pipeline selftest: all planted values came out, clean projects gave no departure`
- PASS statistics code agrees with reference libraries. Command: `scripts/as_census.sh python3 -I tools/selftest_stats.py`. Output: `statistics selftest: all checks passed`

## 2026-11-30 17:27 GMT gate 4: PASS

Run as `scripts/gate.sh 4` at commit `791df8e`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS paper on the final data: build, prose, acronyms, form, worded claims. Command: `scripts/check_paper.sh out/report results.json`. Output: `paper checks: PASS (0 failing)`
- PASS fingerprint of the final data, so every number of the paper traces to this entry (rule 5.4). Command: `final_fingerprint`. Output: `commit 791df8e6eb63, results.json ca51016e250d7cef, numbers.json dafafaf52411a306, numbers.tex e35db4fe41af9658, coverage.json 2da0b627d3950338, resolver_selftest.json fc902b004fa23399, projects 83973 repositories 29317 owners 21839 H1 median 0.999 Holm family 11`

## 2026-11-30 18:06 GMT gate 4: PASS

Run as `scripts/gate.sh 4` at commit `ed7d419`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS paper on the final data: build, prose, acronyms, form, worded claims. Command: `scripts/check_paper.sh out/report results.json`. Output: `paper checks: PASS (0 failing)`
- PASS fingerprint of the final data, so every number of the paper traces to this entry (rule 5.4). Command: `final_fingerprint`. Output: `commit ed7d4198c0e1, results.json ca51016e250d7cef, numbers.json dafafaf52411a306, numbers.tex e35db4fe41af9658, coverage.json 2da0b627d3950338, resolver_selftest.json fc902b004fa23399, projects 83973 repositories 29317 owners 21839 H1 median 0.999 Holm family 11`

## 2026-11-30 19:08 GMT gate 4: PASS

Run as `scripts/gate.sh 4` at commit `fc6f133`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS paper on the final data: build, prose, acronyms, form, worded claims. Command: `scripts/check_paper.sh out/report results.json`. Output: `paper checks: PASS (0 failing)`
- PASS fingerprint of the final data, so every number of the paper traces to this entry (rule 5.4). Command: `final_fingerprint`. Output: `commit fc6f1331facc, results.json ca51016e250d7cef, numbers.json dafafaf52411a306, numbers.tex 15ff3f728afb9217, coverage.json 2da0b627d3950338, resolver_selftest.json fc902b004fa23399, projects 83973 repositories 29317 owners 21839 H1 median 0.999 Holm family 11`

## 2026-11-30 19:11 GMT gate 0: PASS

Run as `scripts/gate.sh 0` at commit `6b9137b`.

- PASS toolchain present. Command: `toolchain_present`. Output: `version: 0.11.0`
- PASS third party pins match local clones and upstream tags. Command: `scripts/check_pins.sh --remote`. Output: `PASS pin zephyr v4.3.0 upstream tag 3568e1b6d5cdd51a6b964a2a1d6d29200fea2056`
- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS prose style. Command: `scripts/check_prose.sh`. Output: `PASS prose style: no em dash, en dash or semicolon in prose`
- PASS collector refuses root. Command: `refuses_root src/collect.py`. Output: `exit=1 message=refusing to run as root. Use scripts/as_census.sh`
- PASS analysis refuses root. Command: `refuses_root src/pilot_analyze.py`. Output: `exit=1 message=refusing to run as root. Use scripts/as_census.sh`
- PASS parser selftest with planted ground truth. Command: `scripts/as_census.sh python3 -I tools/selftest_parser.py`. Output: `negative test detects a wrong expectation: PASS`
- PASS pilot samples present, 350 repositories each. Command: `pilot_present`. Output: `esp=350 zephyr=350`
- PASS pilot counts agree between parser and grep. Command: `scripts/as_census.sh tools/crosscheck_pilot.sh data/pilot_esp`. Output: `PASS files with secure boot on parser=0 grep=0`

## 2026-11-30 19:12 GMT gate 1: PASS

Run as `scripts/gate.sh 1` at commit `6b9137b`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS prose style. Command: `scripts/check_prose.sh`. Output: `PASS prose style: no em dash, en dash or semicolon in prose`
- PASS release snapshots pinned. Command: `history_pins`. Output: `release snapshots with a recorded commit: 42`
- PASS catalogue: symbols, evidence quotes and renames proven from official files. Command: `catalogue_checked`. Output: `catalogue items 82, symbols 137, releases scanned 19, failures 0`
- PASS catalogue: decision record reproduces byte for byte. Command: `decision_record_reproduces`. Output: `{"candidates": 744, "decisions": {"included": 124, "hidden": 97, "parameter": 78, "no_security_effect": 445}, "catalogue_items": 82, "catalogue_items_tier1": 74, "catalogue_items_tier2": 8, "catalogue_symbols": 137, "derived_aliases": 8, "catalogue_symbols_not_found_by_keywords": ["APPTRACE_ENABLE",`
- PASS Zephyr reference list reproduces byte for byte. Command: `zephyr_list_reproduces`. Output: `database v4.5.0: rules 70 (base 41, strict only 29), markers 9, entries only in the older database 114, rules without symbol ['BT_KEYS_LOG_LEVEL_DBG', 'BT_SMP_LOG_LEVEL_DBG']`
- PASS resolver refuses root. Command: `refuses_root src/idfconf.py`. Output: `exit=1 message=refusing to run as root. Use scripts/as_census.sh`
- PASS resolver selftest: ground truth, negative test, official tool agreement. Command: `scripts/as_census.sh /opt/census-venv/bin/python -I tools/selftest_resolver.py data/kconfig-history/esp-idf out/baselines/esp-idf`. Output: `PASS official tool agreement: cases 180, symbols compared 242579, cases with a difference 0`
- PASS redaction selftest with planted secrets. Command: `scripts/as_census.sh python3 -I tools/selftest_redact.py`. Output: `negative test detects a surviving value: PASS`
- PASS enumerator and collector refuse root. Command: `refuses_root src/fetch.py`. Output: `exit=1 message=refusing to run as root. Use scripts/as_census.sh`
- PASS method parts A and B frozen and committed. Command: `methods_frozen`. Output: `fc6f133 2026-11-30T19:07:51+00:00 Report the owner's spot check of the hand check`

## 2026-11-30 19:16 GMT gate 2: PASS

Run as `scripts/gate.sh 2` at commit `6b9137b`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS prose style. Command: `scripts/check_prose.sh`. Output: `PASS prose style: no em dash, en dash or semicolon in prose`
- PASS all six discovery queries finished. Command: `enumeration_complete`. Output: `queries ['E1', 'E2', 'E3', 'Z1', 'Z2', 'Z3'], not finished []`
- PASS clone retry rule selftest with hand worked cases. Command: `scripts/as_census.sh python3 -I tools/selftest_retry_rule.py`. Output: `negative test detects a wrong expectation: PASS`
- PASS every candidate collected, failures retried on a later day. Command: `collection_complete`. Output: `candidates 39841, without record 0, failed 0, failed without a retry on a later day 0`
- PASS stored files hold no credential (filter applied again, secret patterns). Command: `scripts/as_census.sh python3 -I tools/scan_stored_secrets.py data/census`. Output: `PASS stored secrets: 155270 blobs, 0 of unknown kind, 0 change when filtered again, 0 pattern hits`
- PASS upstream reference sets hold every file of the pinned clones. Command: `upstream_sets_complete`. Output: `reference set sizes: esp-idf 132555, zephyr 275755, sdk-nrf 93054, mcuboot 4346. Files of the pinned clones missing from them: esp-idf 0, zephyr 0`

## 2026-11-30 19:17 GMT gate 3: PASS

Run as `scripts/gate.sh 3` at commit `6b9137b`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS prose style. Command: `scripts/check_prose.sh`. Output: `PASS prose style: no em dash, en dash or semicolon in prose`
- PASS upstream reference sets hold every file of the pinned clones. Command: `upstream_sets_complete`. Output: `reference set sizes: esp-idf 132555, zephyr 275755, sdk-nrf 93054, mcuboot 4346. Files of the pinned clones missing from them: esp-idf 0, zephyr 0`
- PASS analysis stages refuse root. Command: `refuses_root src/tables.py`. Output: `exit=1 message=refusing to run as root. Use scripts/as_census.sh`
- PASS resolver selftest: ground truth, negative test, official tool agreement. Command: `scripts/as_census.sh /opt/census-venv/bin/python -I tools/selftest_resolver.py data/kconfig-history/esp-idf out/baselines/esp-idf`. Output: `PASS official tool agreement: cases 180, symbols compared 242579, cases with a difference 0`
- PASS pipeline selftest with planted ground truth, both frameworks. Command: `scripts/as_census.sh python3 -I tools/selftest_pipeline.py data/kconfig-history/esp-idf out/baselines/esp-idf out/catalogue/esp-idf.resolved.json out/catalogue/esp-idf.renames.json out/analysis/release_dates.json /opt/census-venv/bin/python catalogue/zephyr.json`. Output: `pipeline selftest: all planted values came out, clean projects gave no departure`
- PASS statistics code agrees with reference libraries. Command: `scripts/as_census.sh python3 -I tools/selftest_stats.py`. Output: `statistics selftest: all checks passed`

## 2026-11-30 19:17 GMT gate 4: PASS

Run as `scripts/gate.sh 4` at commit `6b9137b`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS paper on the final data: build, prose, acronyms, form, worded claims. Command: `scripts/check_paper.sh out/report results.json`. Output: `paper checks: PASS (0 failing)`
- PASS fingerprint of the final data, so every number of the paper traces to this entry (rule 5.4). Command: `final_fingerprint`. Output: `commit 6b9137bd7ab3, results.json ca51016e250d7cef, numbers.json dafafaf52411a306, numbers.tex 15ff3f728afb9217, coverage.json 2da0b627d3950338, resolver_selftest.json fc902b004fa23399, projects 83973 repositories 29317 owners 21839 H1 median 0.999 Holm family 11`

## 2026-11-30 19:19 GMT gate 4: PASS

Run as `scripts/gate.sh 4` at commit `6b9137b`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS paper on the final data: build, prose, acronyms, form, worded claims. Command: `scripts/check_paper.sh out/report results.json`. Output: `paper checks: PASS (0 failing)`
- PASS README results table matches the paper's numbers (rule 5.4). Command: `python3 -I tools/readme_results.py check README.md paper/numbers.tex`. Output: `README results table matches paper/numbers.tex`
- PASS fingerprint of the final data, so every number of the paper traces to this entry (rule 5.4). Command: `final_fingerprint`. Output: `commit 6b9137bd7ab3, results.json ca51016e250d7cef, numbers.json dafafaf52411a306, numbers.tex 15ff3f728afb9217, coverage.json 2da0b627d3950338, resolver_selftest.json fc902b004fa23399, projects 83973 repositories 29317 owners 21839 H1 median 0.999 Holm family 11`

## 2026-11-30 20:01 GMT gate 4: PASS

Run as `scripts/gate.sh 4` at commit `77c56e4`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS paper on the final data: build, prose, acronyms, form, worded claims. Command: `scripts/check_paper.sh out/report results.json`. Output: `paper checks: PASS (0 failing)`
- PASS README results table matches the paper's numbers (rule 5.4). Command: `python3 -I tools/readme_results.py check README.md paper/numbers.tex`. Output: `README results table matches paper/numbers.tex`
- PASS fingerprint of the final data, so every number of the paper traces to this entry (rule 5.4). Command: `final_fingerprint`. Output: `commit 77c56e458864, results.json ca51016e250d7cef, numbers.json dafafaf52411a306, numbers.tex 15ff3f728afb9217, coverage.json 2da0b627d3950338, resolver_selftest.json fc902b004fa23399, projects 83973 repositories 29317 owners 21839 H1 median 0.999 Holm family 11`

## 2026-11-30 20:03 GMT gate 4: PASS

Run as `scripts/gate.sh 4` at commit `99d70ec`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS paper on the final data: build, prose, acronyms, form, worded claims. Command: `scripts/check_paper.sh out/report results.json`. Output: `paper checks: PASS (0 failing)`
- PASS README results table matches the paper's numbers (rule 5.4). Command: `python3 -I tools/readme_results.py check README.md paper/numbers.tex`. Output: `README results table matches paper/numbers.tex`
- PASS fingerprint of the final data, so every number of the paper traces to this entry (rule 5.4). Command: `final_fingerprint`. Output: `commit 99d70ec4f320, results.json ca51016e250d7cef, numbers.json dafafaf52411a306, numbers.tex 15ff3f728afb9217, coverage.json 2da0b627d3950338, resolver_selftest.json fc902b004fa23399, projects 83973 repositories 29317 owners 21839 H1 median 0.999 Holm family 11`

## 2026-11-30 20:40 GMT release of the showcase repository (rules 7.10 and 7.11): PASS

Released `can-yazicioglu/firmware-hardening-census-showcase` at commit `7797c11`, built by `scripts/make_showcase.sh` from private commit `be54991`.

- PASS no file over 5 MB in any commit. Command: `git ls-tree -r -l` over every commit. Output: none above 5 MB
- PASS no secret in any commit. Command: the pattern of `scripts/pre-commit.sh` over every file of every commit, plus extra token formats over `git log -p`. Output: only the allowlisted selftest values and the scanner's own pattern
- PASS no private path in any commit. Command: `git ls-tree -r --name-only` against `.agent`, `paper/`, `data/`, `out/` and the planning documents. Output: none
- PASS check of the public copy. Command: `python3 -I tools/showcase_sanitise.py --check`. Output: exit 0 on the new copy, exit 1 on the old one
- PASS licence present. Output: `LICENSE NOTICE`
- PASS links. Output: the public documents hold no hyperlink, and every markdown link target exists
- PASS CI on the released commit. Command: `gh run list`. Output: run 46507486351 completed success
- PASS anonymous view. Command: `curl` without login. Output: the public page shows Public and 1 Commit, its README equals the pushed README byte for byte, the private repository returns 404. The old showcase shows Private in the owner's view

## 2026-12-01 00:43 GMT gate 4: PASS

Run as `scripts/gate.sh 4` at commit `75d5245`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS paper on the final data: build, prose, acronyms, form, worded claims. Command: `scripts/check_paper.sh out/report results.json`. Output: `paper checks: PASS (0 failing)`
- PASS README results table matches the paper's numbers (rule 5.4). Command: `python3 -I tools/readme_results.py check README.md paper/numbers.tex`. Output: `README results table matches paper/numbers.tex`
- PASS fingerprint of the final data, so every number of the paper traces to this entry (rule 5.4). Command: `final_fingerprint`. Output: `commit 75d524583f7b, results.json ca51016e250d7cef, numbers.json dafafaf52411a306, numbers.tex 15ff3f728afb9217, coverage.json 2da0b627d3950338, resolver_selftest.json fc902b004fa23399, projects 83973 repositories 29317 owners 21839 H1 median 0.999 Holm family 11`

## 2026-12-01 00:50 GMT readback of the rewritten paper: PASS

Run at commit `75d5245`, after `scripts/build_paper.sh out/report`.

- PASS the built paper reads back as the accepted text. Command: every unit of `paper/sections/*.tex` converted to plain text by `tools/rewrite_chunks.py` (numbers from `paper/numbers.tex`, labels from `paper/main.aux`) and compared word for word with `paper/rewrite/accepted-text.txt`, where the two passages that wait for the AI use declaration carry the current wording of the paper. Output: `PASS the built paper reads back as the accepted text: 14724 words, 130 units`
- PASS citations. Command: count of `\cite` keys per chunk against the original chunks. Output: `52 citations, the same keys in every chunk`

## 2026-12-01 00:53 GMT gate 4: PASS

Run as `scripts/gate.sh 4` at commit `5ae849f`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS paper on the final data: build, prose, acronyms, form, worded claims. Command: `scripts/check_paper.sh out/report results.json`. Output: `paper checks: PASS (0 failing)`
- PASS README results table matches the paper's numbers (rule 5.4). Command: `python3 -I tools/readme_results.py check README.md paper/numbers.tex`. Output: `README results table matches paper/numbers.tex`
- PASS fingerprint of the final data, so every number of the paper traces to this entry (rule 5.4). Command: `final_fingerprint`. Output: `commit 5ae849fcffdb, results.json ca51016e250d7cef, numbers.json dafafaf52411a306, numbers.tex 15ff3f728afb9217, coverage.json 2da0b627d3950338, resolver_selftest.json fc902b004fa23399, projects 83973 repositories 29317 owners 21839 H1 median 0.999 Holm family 11`

## 2026-12-01 01:10 GMT readback of the rewritten paper after the rebase: PASS

Run at commit `5ae849f`, after `scripts/check_paper.sh out/report results.json`. The four local commits were rebased onto `cff439d` of the remote (the rewrite in the LaTeX is now `02787ea`, earlier `75d5245`), and the Reliability sentence on the review agents takes that commit's wording.

- PASS the built paper reads back as the accepted text. Command: the same readback as at 00:50. Output: `PASS the built paper reads back as the accepted text: 14733 words, 130 units`
- PASS pre-commit checks over the rebased commits. Command: secrets pattern and size limit of `scripts/pre-commit.sh` on the 55 changed files, `ruff` on the changed Python files, commit messages without trailers, dashes or semicolons. Output: no hit, `All checks passed!`

## 2026-12-01 01:30 GMT gate 4: PASS

Run as `scripts/gate.sh 4` at commit `728d900`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS paper on the final data: build, prose, acronyms, form, worded claims. Command: `scripts/check_paper.sh out/report results.json`. Output: `paper checks: PASS (0 failing)`
- PASS README results table matches the paper's numbers (rule 5.4). Command: `python3 -I tools/readme_results.py check README.md paper/numbers.tex`. Output: `README results table matches paper/numbers.tex`
- PASS fingerprint of the final data, so every number of the paper traces to this entry (rule 5.4). Command: `final_fingerprint`. Output: `commit 728d90038fc8, results.json ca51016e250d7cef, numbers.json dafafaf52411a306, numbers.tex 15ff3f728afb9217, coverage.json 2da0b627d3950338, resolver_selftest.json fc902b004fa23399, projects 83973 repositories 29317 owners 21839 H1 median 0.999 Holm family 11`

## 2026-12-01 01:31 GMT wording of the owner's rewrite against the draft: MEASURED

Run at commit `728d900`. It supports the AI use declaration agreed with the owner on 2026-12-01: the owner rewrote the text in his own words, and some sentences keep the draft's wording.

- MEASURED words of the accepted rewrite in runs of six or more words shared with the same chunk of the draft, and sentences identical to a draft sentence. Command: `python3 -I tools/rewrite_overlap.py paper/rewrite/rewrite-chunks.txt paper/rewrite/accepted-text.txt`. Output: `total: 15164 words, 1927 in shared runs of 6 words (12.7 %), 22 of 534 sentences identical to the draft`

## 2026-12-01 01:50 GMT gate 4: PASS

Run as `scripts/gate.sh 4` at commit `9a34292`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS paper on the final data: build, prose, acronyms, form, worded claims. Command: `scripts/check_paper.sh out/report results.json`. Output: `paper checks: PASS (0 failing)`
- PASS README results table matches the paper's numbers (rule 5.4). Command: `python3 -I tools/readme_results.py check README.md paper/numbers.tex`. Output: `README results table matches paper/numbers.tex`
- PASS fingerprint of the final data, so every number of the paper traces to this entry (rule 5.4). Command: `final_fingerprint`. Output: `commit 9a3429220400, results.json ca51016e250d7cef, numbers.json dafafaf52411a306, numbers.tex 15ff3f728afb9217, coverage.json 2da0b627d3950338, resolver_selftest.json fc902b004fa23399, projects 83973 repositories 29317 owners 21839 H1 median 0.999 Holm family 11`

## 2026-12-01 01:55 GMT gate 4: PASS

Run as `scripts/gate.sh 4` at commit `beec9f5`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS paper on the final data: build, prose, acronyms, form, worded claims. Command: `scripts/check_paper.sh out/report results.json`. Output: `paper checks: PASS (0 failing)`
- PASS README results table matches the paper's numbers (rule 5.4). Command: `python3 -I tools/readme_results.py check README.md paper/numbers.tex`. Output: `README results table matches paper/numbers.tex`
- PASS fingerprint of the final data, so every number of the paper traces to this entry (rule 5.4). Command: `final_fingerprint`. Output: `commit beec9f52ea17, results.json ca51016e250d7cef, numbers.json dafafaf52411a306, numbers.tex 15ff3f728afb9217, coverage.json 2da0b627d3950338, resolver_selftest.json fc902b004fa23399, projects 83973 repositories 29317 owners 21839 H1 median 0.999 Holm family 11`

## 2026-12-01 02:32 GMT gate 4: PASS

Run as `scripts/gate.sh 4` at commit `82467df`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS paper on the final data: build, prose, acronyms, form, worded claims. Command: `scripts/check_paper.sh out/report results.json`. Output: `paper checks: PASS (0 failing)`
- PASS README results table matches the paper's numbers (rule 5.4). Command: `python3 -I tools/readme_results.py check README.md paper/numbers.tex`. Output: `README results table matches paper/numbers.tex`
- PASS fingerprint of the final data, so every number of the paper traces to this entry (rule 5.4). Command: `final_fingerprint`. Output: `commit 82467df01700, results.json ca51016e250d7cef, numbers.json dafafaf52411a306, numbers.tex 15ff3f728afb9217, coverage.json 2da0b627d3950338, resolver_selftest.json fc902b004fa23399, projects 83973 repositories 29317 owners 21839 H1 median 0.999 Holm family 11`

## 2026-12-01 02:55 GMT gate 4: PASS

Run as `scripts/gate.sh 4` at commit `20d4dcd`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS paper on the final data: build, prose, acronyms, form, worded claims. Command: `scripts/check_paper.sh out/report results.json`. Output: `paper checks: PASS (0 failing)`
- PASS README results table matches the paper's numbers (rule 5.4). Command: `python3 -I tools/readme_results.py check README.md paper/numbers.tex`. Output: `README results table matches paper/numbers.tex`
- PASS fingerprint of the final data, so every number of the paper traces to this entry (rule 5.4). Command: `final_fingerprint`. Output: `commit 20d4dcd6df02, results.json ca51016e250d7cef, numbers.json dafafaf52411a306, numbers.tex 15ff3f728afb9217, coverage.json 2da0b627d3950338, resolver_selftest.json fc902b004fa23399, projects 83973 repositories 29317 owners 21839 H1 median 0.999 Holm family 11`

## 2026-12-01 03:10 GMT gate 4: PASS

Run as `scripts/gate.sh 4` at commit `2196b20`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS paper on the final data: build, prose, acronyms, form, worded claims. Command: `scripts/check_paper.sh out/report results.json`. Output: `paper checks: PASS (0 failing)`
- PASS README results table matches the paper's numbers (rule 5.4). Command: `python3 -I tools/readme_results.py check README.md paper/numbers.tex`. Output: `README results table matches paper/numbers.tex`
- PASS fingerprint of the final data, so every number of the paper traces to this entry (rule 5.4). Command: `final_fingerprint`. Output: `commit 2196b20d52ce, results.json ca51016e250d7cef, numbers.json dafafaf52411a306, numbers.tex 15ff3f728afb9217, coverage.json 2da0b627d3950338, resolver_selftest.json fc902b004fa23399, projects 83973 repositories 29317 owners 21839 H1 median 0.999 Holm family 11`

## 2026-12-01 03:14 GMT gate 4: PASS

Run as `scripts/gate.sh 4` at commit `253f6e7`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS paper on the final data: build, prose, acronyms, form, worded claims. Command: `scripts/check_paper.sh out/report results.json`. Output: `paper checks: PASS (0 failing)`
- PASS README results table matches the paper's numbers (rule 5.4). Command: `python3 -I tools/readme_results.py check README.md paper/numbers.tex`. Output: `README results table matches paper/numbers.tex`
- PASS fingerprint of the final data, so every number of the paper traces to this entry (rule 5.4). Command: `final_fingerprint`. Output: `commit 253f6e7d87b9, results.json ca51016e250d7cef, numbers.json dafafaf52411a306, numbers.tex 15ff3f728afb9217, coverage.json 2da0b627d3950338, resolver_selftest.json fc902b004fa23399, projects 83973 repositories 29317 owners 21839 H1 median 0.999 Holm family 11`

## 2026-12-01 04:43 GMT gate 3: PASS

Run as `scripts/gate.sh 3` at commit `e4853a1`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS prose style. Command: `scripts/check_prose.sh`. Output: `PASS prose style: no em dash, en dash or semicolon in prose`
- PASS upstream reference sets hold every file of the pinned clones. Command: `upstream_sets_complete`. Output: `reference set sizes: esp-idf 132555, zephyr 275755, sdk-nrf 93054, mcuboot 4346. Files of the pinned clones missing from them: esp-idf 0, zephyr 0`
- PASS analysis stages refuse root. Command: `refuses_root src/tables.py`. Output: `exit=1 message=refusing to run as root. Use scripts/as_census.sh`
- PASS resolver selftest: ground truth, negative test, official tool agreement. Command: `scripts/as_census.sh /opt/census-venv/bin/python -I tools/selftest_resolver.py data/kconfig-history/esp-idf out/baselines/esp-idf`. Output: `PASS official tool agreement: cases 180, symbols compared 242579, cases with a difference 0`
- PASS pipeline selftest with planted ground truth, both frameworks. Command: `scripts/as_census.sh python3 -I tools/selftest_pipeline.py data/kconfig-history/esp-idf out/baselines/esp-idf out/catalogue/esp-idf.resolved.json out/catalogue/esp-idf.renames.json out/analysis/release_dates.json /opt/census-venv/bin/python catalogue/zephyr.json`. Output: `pipeline selftest: all planted values came out, clean projects gave no departure`
- PASS statistics code agrees with reference libraries. Command: `scripts/as_census.sh python3 -I tools/selftest_stats.py`. Output: `statistics selftest: all checks passed`
- PASS Zephyr file selection selftest: replacement, merge order, negative test. Command: `scripts/as_census.sh python3 -I tools/selftest_zephyr_files.py`. Output: `zephyr file selection selftest: PASS (0 failing)`

## 2026-12-01 04:48 GMT gate 3: PASS

Run as `scripts/gate.sh 3` at commit `30789f4`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS prose style. Command: `scripts/check_prose.sh`. Output: `PASS prose style: no em dash, en dash or semicolon in prose`
- PASS upstream reference sets hold every file of the pinned clones. Command: `upstream_sets_complete`. Output: `reference set sizes: esp-idf 132555, zephyr 275755, sdk-nrf 93054, mcuboot 4346. Files of the pinned clones missing from them: esp-idf 0, zephyr 0`
- PASS analysis stages refuse root. Command: `refuses_root src/tables.py`. Output: `exit=1 message=refusing to run as root. Use scripts/as_census.sh`
- PASS resolver selftest: ground truth, negative test, official tool agreement. Command: `scripts/as_census.sh /opt/census-venv/bin/python -I tools/selftest_resolver.py data/kconfig-history/esp-idf out/baselines/esp-idf`. Output: `PASS official tool agreement: cases 180, symbols compared 242579, cases with a difference 0`
- PASS pipeline selftest with planted ground truth, both frameworks. Command: `scripts/as_census.sh python3 -I tools/selftest_pipeline.py data/kconfig-history/esp-idf out/baselines/esp-idf out/catalogue/esp-idf.resolved.json out/catalogue/esp-idf.renames.json out/analysis/release_dates.json /opt/census-venv/bin/python catalogue/zephyr.json`. Output: `pipeline selftest: all planted values came out, clean projects gave no departure`
- PASS statistics code agrees with reference libraries. Command: `scripts/as_census.sh python3 -I tools/selftest_stats.py`. Output: `statistics selftest: all checks passed`
- PASS Zephyr file selection selftest: replacement, merge order, negative test. Command: `scripts/as_census.sh python3 -I tools/selftest_zephyr_files.py`. Output: `zephyr file selection selftest: PASS (0 failing)`

## 2026-12-01 04:48 GMT gate 4: PASS

Run as `scripts/gate.sh 4` at commit `30789f4`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS paper on the final data: build, prose, acronyms, form, worded claims. Command: `scripts/check_paper.sh out/report results.json`. Output: `paper checks: PASS (0 failing)`
- PASS README results table matches the paper's numbers (rule 5.4). Command: `python3 -I tools/readme_results.py check README.md paper/numbers.tex`. Output: `README results table matches paper/numbers.tex`
- PASS fingerprint of the final data, so every number of the paper traces to this entry (rule 5.4). Command: `final_fingerprint`. Output: `commit 30789f4a5f59, results.json b0978eec63f82694, numbers.json 33c0907f3b17f780, numbers.tex af57cbb3a0fee1a4, coverage.json 2da0b627d3950338, resolver_selftest.json fc902b004fa23399, projects 83973 repositories 29317 owners 21839 H1 median 0.999 Holm family 11`

## 2026-12-01 04:50 GMT re-run of the affected stages from the restored collection (feedback round): PASS

Run in a fresh workspace from the archives of the branch `data` (restored with a script that rebuilds `data/census` from them: 195,111 of 195,111 listed files) and the reference data rebuilt with `scripts/build_reference_data.sh`.

- PASS reference data reproduce the recorded ones. Output: `decision record reproduces the committed one`, `Zephyr reference list reproduces the committed one`, the rebuilt `out/baselines` equal the restored ones byte for byte (`diff -r`), `out/analysis/release_dates.json` equal, the tags of the four upstream repositories equal `reference/upstream`.
- PASS stage 1 reproduces its inputs of stage 2. Command: `scripts/as_census.sh python3 -I src/tables.py data/census data/upstream out/analysis`. Output: `projects.jsonl` sha256 ed5dd494697c5b18..., `repos.jsonl` sha256 d250b8d02c731ffe..., equal to `stage2.json` inputs, `stage1.json` identical.
- PASS stage 2 spot check. Command: `EFFECTIVE_LIMIT=1500 EFFECTIVE_SUFFIX=_check /opt/census-venv/bin/python -I src/effective.py ...`. Output: `spot check rows identical 1500 different 0`, inputs equal.
- PASS stage 2 one line older, run again. Command: `EFFECTIVE_LINE_SHIFT=1 EFFECTIVE_SUFFIX=_shifted /opt/census-venv/bin/python -I src/effective.py ...`. Output: `stage2_shifted.json` identical to the recorded one, inputs equal to `stage2.json`.
- PASS Zephyr step with the corrected file rule. Command: `scripts/as_census.sh python3 -I src/zephyr_explicit.py data/census out/analysis catalogue/zephyr.json`. Output: the frozen rule's summary and markers equal the earlier `zephyr_results.json` exactly. Selection {"applications_setting_conf_file": 603, "applications_conf_file_unresolved": 363, "applications_whose_files_change": 208, "applications_whose_files_change_resolved": 21, "applications_whose_verdicts_change": 28}. Largest change of any Zephyr share 0.109 points (no rule symbol written), with the frozen rule 25.50 %, corrected 25.61 %.
- PASS stage 3. Command: `scripts/as_census.sh python3 -I src/estimate.py out/analysis out/catalogue/esp-idf.resolved.json out/baselines/esp-idf results.json`. Output: every key of `results.json` equals the earlier file except `sensitivity`, whose earlier items are unchanged and which adds N8 and N7b (safe share, percent): {"full_stratum_only": {"N8": 12.08, "N7b": 87.73}, "application_class_only": {"N8": 37.52, "N7b": 93.77}, "at_least_ten_commits": {"N8": 42.61, "N7b": 94.31}, "release_line_from_stated_evidence": {"N8": 21.21, "N7b": 97.41}, "previous_release_line_for_strata_without_full_file": {"N8": 24.54, "N7b": 94.46}, "one_project_per_owner": {"N8": 39.8, "N7b": 94.45}}.
- PASS exploratory validation breakdown. Command: `scripts/as_census.sh python3 -I tools/explore_validation.py ...`. Output: file and tree 19349 projects, kinds omitted 48771, file value with tree not applicable 1863 (top H3a 1496), both apply and differ 7 (tier 1 0), tier 1 pairs without departure 1862, round trip B1 4 of 5, M1 33 of 75 missed by fragments, H1 median bound [0.99879, 0.99900].
- Files: results.json b0978eec63f82694, zephyr_results.json 991d70dde0088547, explore_validation.json 4edd610813f535b4, numbers.tex af57cbb3a0fee1a4.

## 2026-12-01 17:34 GMT gate 4: PASS

Run as `scripts/gate.sh 4` at commit `1a1c520`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS paper on the final data: build, prose, acronyms, form, worded claims. Command: `scripts/check_paper.sh out/report results.json`. Output: `paper checks: PASS (0 failing)`
- PASS README results table matches the paper's numbers (rule 5.4). Command: `python3 -I tools/readme_results.py check README.md paper/numbers.tex`. Output: `README results table matches paper/numbers.tex`
- PASS fingerprint of the final data, so every number of the paper traces to this entry (rule 5.4). Command: `final_fingerprint`. Output: `commit 1a1c52032cc7, results.json b0978eec63f82694, numbers.json 33c0907f3b17f780, numbers.tex af57cbb3a0fee1a4, coverage.json 2da0b627d3950338, resolver_selftest.json fc902b004fa23399, projects 83973 repositories 29317 owners 21839 H1 median 0.999 Holm family 11`

## 2026-12-01 18:21 GMT gate 3: PASS

Run as `scripts/gate.sh 3` at commit `ab57292`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS prose style. Command: `scripts/check_prose.sh`. Output: `PASS prose style: no em dash, en dash or semicolon in prose`
- PASS upstream reference sets hold every file of the pinned clones. Command: `upstream_sets_complete`. Output: `reference set sizes: esp-idf 132555, zephyr 275755, sdk-nrf 93054, mcuboot 4346. Files of the pinned clones missing from them: esp-idf 0, zephyr 0`
- PASS analysis stages refuse root. Command: `refuses_root src/tables.py`. Output: `exit=1 message=refusing to run as root. Use scripts/as_census.sh`
- PASS resolver selftest: ground truth, negative test, official tool agreement. Command: `scripts/as_census.sh /opt/census-venv/bin/python -I tools/selftest_resolver.py data/kconfig-history/esp-idf out/baselines/esp-idf`. Output: `PASS official tool agreement: cases 180, symbols compared 242579, cases with a difference 0`
- PASS pipeline selftest with planted ground truth, both frameworks. Command: `scripts/as_census.sh python3 -I tools/selftest_pipeline.py data/kconfig-history/esp-idf out/baselines/esp-idf out/catalogue/esp-idf.resolved.json out/catalogue/esp-idf.renames.json out/analysis/release_dates.json /opt/census-venv/bin/python catalogue/zephyr.json`. Output: `pipeline selftest: all planted values came out, clean projects gave no departure`
- PASS statistics code agrees with reference libraries. Command: `scripts/as_census.sh python3 -I tools/selftest_stats.py`. Output: `statistics selftest: all checks passed`
- PASS Zephyr file selection selftest: replacement, merge order, negative test. Command: `scripts/as_census.sh python3 -I tools/selftest_zephyr_files.py`. Output: `zephyr file selection selftest: PASS (0 failing)`

## 2026-12-01 18:27 GMT gate 3: PASS

Run as `scripts/gate.sh 3` at commit `13c186e`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS prose style. Command: `scripts/check_prose.sh`. Output: `PASS prose style: no em dash, en dash or semicolon in prose`
- PASS upstream reference sets hold every file of the pinned clones. Command: `upstream_sets_complete`. Output: `reference set sizes: esp-idf 132555, zephyr 275755, sdk-nrf 93054, mcuboot 4346. Files of the pinned clones missing from them: esp-idf 0, zephyr 0`
- PASS analysis stages refuse root. Command: `refuses_root src/tables.py`. Output: `exit=1 message=refusing to run as root. Use scripts/as_census.sh`
- PASS resolver selftest: ground truth, negative test, official tool agreement. Command: `scripts/as_census.sh /opt/census-venv/bin/python -I tools/selftest_resolver.py data/kconfig-history/esp-idf out/baselines/esp-idf`. Output: `PASS official tool agreement: cases 180, symbols compared 242579, cases with a difference 0`
- PASS pipeline selftest with planted ground truth, both frameworks. Command: `scripts/as_census.sh python3 -I tools/selftest_pipeline.py data/kconfig-history/esp-idf out/baselines/esp-idf out/catalogue/esp-idf.resolved.json out/catalogue/esp-idf.renames.json out/analysis/release_dates.json /opt/census-venv/bin/python catalogue/zephyr.json`. Output: `pipeline selftest: all planted values came out, clean projects gave no departure`
- PASS statistics code agrees with reference libraries. Command: `scripts/as_census.sh python3 -I tools/selftest_stats.py`. Output: `statistics selftest: all checks passed`
- PASS Zephyr file selection selftest: replacement, merge order, negative test. Command: `scripts/as_census.sh python3 -I tools/selftest_zephyr_files.py`. Output: `zephyr file selection selftest: PASS (0 failing)`

## 2026-12-01 18:27 GMT gate 4: PASS

Run as `scripts/gate.sh 4` at commit `13c186e`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS paper on the final data: build, prose, acronyms, form, worded claims. Command: `scripts/check_paper.sh out/report results.json`. Output: `paper checks: PASS (0 failing)`
- PASS README results table matches the paper's numbers (rule 5.4). Command: `python3 -I tools/readme_results.py check README.md paper/numbers.tex`. Output: `README results table matches paper/numbers.tex`
- PASS fingerprint of the final data, so every number of the paper traces to this entry (rule 5.4). Command: `final_fingerprint`. Output: `commit 13c186e363de, results.json b0978eec63f82694, numbers.json fb392292e12f7a9d, numbers.tex af765893abebe114, coverage.json 2da0b627d3950338, resolver_selftest.json fc902b004fa23399, projects 83973 repositories 29317 owners 21839 H1 median 0.999 Holm family 11`

## 2026-12-01 18:28 GMT re-run of the affected steps from the restored collection (second feedback round): PASS

Run in a fresh workspace from the archives of the branch `data` (`scripts/restore_census.sh`) and the reference data rebuilt with `scripts/build_reference_data.sh`. The gate 3 entry of 17:55 above ran before these changes were committed, so gate 3 was run again at commit `13c186e`.

- PASS reference data reproduce the recorded ones. Output: `decision record reproduces the committed one`, `Zephyr reference list reproduces the committed one`, the rebuilt `out/baselines` equal the archived ones (`diff -r` against `final-small-20261201T045254`), `out/analysis/release_dates.json` identical.
- PASS stage 1 reproduces its recorded output and the inputs of stage 2. Command: `scripts/as_census.sh python3 -I src/tables.py data/census data/upstream out/analysis`. Output: `stage1.json` identical, `projects.jsonl` sha256 ed5dd494697c5b18, `repos.jsonl` d250b8d02c731ffe, equal to the inputs recorded in `stage2.json`.
- PASS Zephyr step with the broader check of unresolved selections. Command: `scripts/as_census.sh python3 -I src/zephyr_explicit.py data/census out/analysis catalogue/zephyr.json`. Output: every key of the earlier `zephyr_results.json` (database release, population, rules, summary, markers, frozen rule, results without the `CONF_FILE` selections, context, application class) is identical, and `selection` keeps its earlier counts and adds {"applications_supplemental_unresolved": 106, "applications_repeated_assignment": 111, "applications_selection_unresolved": 516, "applications_selection_unresolved_beyond_conf_file": 153, "applications_selection_unresolved_with_a_rule_symbol": 322}. Without the 516 applications, 29,242 remain: any base rule in line 8.91 %, against 11.49 %, no rule symbol written 25.38 % (all applications 8.96 %, 11.71 %, 25.61 %).
- PASS Zephyr 4.5.0 stops the build when a listed configuration file does not exist. Command: `git show v4.5.0:cmake/modules/kconfig.cmake` in the pinned history clone. Output: lines 384 to 388, `if(NOT EXISTS ${f} OR IS_DIRECTORY ${f})` then `message(FATAL_ERROR "File not found: ${f}")` for every file of `merge_config_files`, which holds the `CONF_FILE` and `EXTRA_CONF_FILE` files.
- PASS exploratory validation outputs. Command: `scripts/as_census.sh python3 -I tools/explore_validation.py ...`. Output: every earlier key of `explore_validation.json` identical, the eight earlier items of the round trip identical, new keys `departure_exclusions_by_item` (1,862 pairs in all, H3a 1,496 of its 1,744 projects in the prevalence with 248 in the departures) and `h1_item_spread` (42 of 45 items at 0.98 or more, below it N2 0.0443, S2 0.6885, B3a 0.7562), bound rounded up 0.004 percentage points (exact 0.00341) over 29,317 repositories.
- PASS exploratory check of the ESP-IDF defaults files. Command: `scripts/as_census.sh python3 -I tools/explore_selection.py data/census out/analysis out/catalogue/esp-idf.resolved.json out/analysis/results.json out/analysis/explore_selection.json`. Output: 1,479 projects set SDKCONFIG_DEFAULTS, 1,094 marked, 1,047 of them without a full file. Without those, the largest change of a headline share is 0.255 percentage points (N8, 39.46 % to 39.21 %), the H1 median is 0.998974 (all projects 0.998981) over the same 45 items, and H1 holds.
- PASS report. Command: `scripts/as_census.sh python3 -I src/report.py ...`. Output: `numbers.json` differs from the earlier one only in `zephyr.selection` and the new `zephyr.without_any_unresolved_selection`. Fig. 3 (labels with "(safe: off)") and Fig. 6 (axis label, label size) changed, the text of the other figures is identical.
- Files: results.json b0978eec63f82694 (unchanged), zephyr_results.json c400e4f541da1f7b, explore_validation.json 595d7ba1d5779faa, explore_selection.json ffba3ca9ade9760b, numbers.json fb392292e12f7a9d, numbers.tex af765893abebe114.
- Correction to the entry above: the gate 3 run on the changes before they were committed is the entry of 18:21, not 17:55. The run at commit `13c186e` is the entry of 18:27.

## 2026-12-01 18:37 GMT gate 3: PASS

Run as `scripts/gate.sh 3` at commit `967d39a`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS prose style. Command: `scripts/check_prose.sh`. Output: `PASS prose style: no em dash, en dash or semicolon in prose`
- PASS upstream reference sets hold every file of the pinned clones. Command: `upstream_sets_complete`. Output: `reference set sizes: esp-idf 132555, zephyr 275755, sdk-nrf 93054, mcuboot 4346. Files of the pinned clones missing from them: esp-idf 0, zephyr 0`
- PASS analysis stages refuse root. Command: `refuses_root src/tables.py`. Output: `exit=1 message=refusing to run as root. Use scripts/as_census.sh`
- PASS resolver selftest: ground truth, negative test, official tool agreement. Command: `scripts/as_census.sh /opt/census-venv/bin/python -I tools/selftest_resolver.py data/kconfig-history/esp-idf out/baselines/esp-idf`. Output: `PASS official tool agreement: cases 180, symbols compared 242579, cases with a difference 0`
- PASS pipeline selftest with planted ground truth, both frameworks. Command: `scripts/as_census.sh python3 -I tools/selftest_pipeline.py data/kconfig-history/esp-idf out/baselines/esp-idf out/catalogue/esp-idf.resolved.json out/catalogue/esp-idf.renames.json out/analysis/release_dates.json /opt/census-venv/bin/python catalogue/zephyr.json`. Output: `pipeline selftest: all planted values came out, clean projects gave no departure`
- PASS statistics code agrees with reference libraries. Command: `scripts/as_census.sh python3 -I tools/selftest_stats.py`. Output: `statistics selftest: all checks passed`
- PASS Zephyr file selection selftest: replacement, merge order, negative test. Command: `scripts/as_census.sh python3 -I tools/selftest_zephyr_files.py`. Output: `zephyr file selection selftest: PASS (0 failing)`

## 2026-12-01 18:37 GMT gate 4: PASS

Run as `scripts/gate.sh 4` at commit `967d39a`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS paper on the final data: build, prose, acronyms, form, worded claims. Command: `scripts/check_paper.sh out/report results.json`. Output: `paper checks: PASS (0 failing)`
- PASS README results table matches the paper's numbers (rule 5.4). Command: `python3 -I tools/readme_results.py check README.md paper/numbers.tex`. Output: `README results table matches paper/numbers.tex`
- PASS fingerprint of the final data, so every number of the paper traces to this entry (rule 5.4). Command: `final_fingerprint`. Output: `commit 967d39aae381, results.json b0978eec63f82694, numbers.json fb392292e12f7a9d, numbers.tex af765893abebe114, coverage.json 2da0b627d3950338, resolver_selftest.json fc902b004fa23399, projects 83973 repositories 29317 owners 21839 H1 median 0.999 Holm family 11`

## 2026-12-01 18:44 GMT gate 3: PASS

Run as `scripts/gate.sh 3` at commit `1685932`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS prose style. Command: `scripts/check_prose.sh`. Output: `PASS prose style: no em dash, en dash or semicolon in prose`
- PASS upstream reference sets hold every file of the pinned clones. Command: `upstream_sets_complete`. Output: `reference set sizes: esp-idf 132555, zephyr 275755, sdk-nrf 93054, mcuboot 4346. Files of the pinned clones missing from them: esp-idf 0, zephyr 0`
- PASS analysis stages refuse root. Command: `refuses_root src/tables.py`. Output: `exit=1 message=refusing to run as root. Use scripts/as_census.sh`
- PASS resolver selftest: ground truth, negative test, official tool agreement. Command: `scripts/as_census.sh /opt/census-venv/bin/python -I tools/selftest_resolver.py data/kconfig-history/esp-idf out/baselines/esp-idf`. Output: `PASS official tool agreement: cases 180, symbols compared 242579, cases with a difference 0`
- PASS pipeline selftest with planted ground truth, both frameworks. Command: `scripts/as_census.sh python3 -I tools/selftest_pipeline.py data/kconfig-history/esp-idf out/baselines/esp-idf out/catalogue/esp-idf.resolved.json out/catalogue/esp-idf.renames.json out/analysis/release_dates.json /opt/census-venv/bin/python catalogue/zephyr.json`. Output: `pipeline selftest: all planted values came out, clean projects gave no departure`
- PASS statistics code agrees with reference libraries. Command: `scripts/as_census.sh python3 -I tools/selftest_stats.py`. Output: `statistics selftest: all checks passed`
- PASS Zephyr file selection selftest: replacement, merge order, negative test. Command: `scripts/as_census.sh python3 -I tools/selftest_zephyr_files.py`. Output: `zephyr file selection selftest: PASS (0 failing)`

## 2026-12-01 18:44 GMT gate 4: PASS

Run as `scripts/gate.sh 4` at commit `1685932`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS paper on the final data: build, prose, acronyms, form, worded claims. Command: `scripts/check_paper.sh out/report results.json`. Output: `paper checks: PASS (0 failing)`
- PASS README results table matches the paper's numbers (rule 5.4). Command: `python3 -I tools/readme_results.py check README.md paper/numbers.tex`. Output: `README results table matches paper/numbers.tex`
- PASS fingerprint of the final data, so every number of the paper traces to this entry (rule 5.4). Command: `final_fingerprint`. Output: `commit 168593245a7f, results.json b0978eec63f82694, numbers.json fb392292e12f7a9d, numbers.tex af765893abebe114, coverage.json 2da0b627d3950338, resolver_selftest.json fc902b004fa23399, projects 83973 repositories 29317 owners 21839 H1 median 0.999 Holm family 11`

## 2026-12-01 18:47 GMT gate 4: PASS

Run as `scripts/gate.sh 4` at commit `a62c448`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS paper on the final data: build, prose, acronyms, form, worded claims. Command: `scripts/check_paper.sh out/report results.json`. Output: `paper checks: PASS (0 failing)`
- PASS README results table matches the paper's numbers (rule 5.4). Command: `python3 -I tools/readme_results.py check README.md paper/numbers.tex`. Output: `README results table matches paper/numbers.tex`
- PASS fingerprint of the final data, so every number of the paper traces to this entry (rule 5.4). Command: `final_fingerprint`. Output: `commit a62c4485635c, results.json b0978eec63f82694, numbers.json fb392292e12f7a9d, numbers.tex af765893abebe114, coverage.json 2da0b627d3950338, resolver_selftest.json fc902b004fa23399, projects 83973 repositories 29317 owners 21839 H1 median 0.999 Holm family 11`

## 2026-12-01 19:13 GMT gate 4: PASS

Run as `scripts/gate.sh 4` at commit `ec91f64`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS paper on the final data: build, prose, acronyms, form, worded claims. Command: `scripts/check_paper.sh out/report results.json`. Output: `paper checks: PASS (0 failing)`
- PASS README results table matches the paper's numbers (rule 5.4). Command: `python3 -I tools/readme_results.py check README.md paper/numbers.tex`. Output: `README results table matches paper/numbers.tex`
- PASS fingerprint of the final data, so every number of the paper traces to this entry (rule 5.4). Command: `final_fingerprint`. Output: `commit ec91f64a3795, results.json b0978eec63f82694, numbers.json fb392292e12f7a9d, numbers.tex af765893abebe114, coverage.json 2da0b627d3950338, resolver_selftest.json fc902b004fa23399, projects 83973 repositories 29317 owners 21839 H1 median 0.999 Holm family 11`

## 2026-12-01 19:40 GMT gate 4: PASS

Run as `scripts/gate.sh 4` at commit `663afaa`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS paper on the final data: build, prose, acronyms, form, worded claims. Command: `scripts/check_paper.sh out/report results.json`. Output: `paper checks: PASS (0 failing)`
- PASS README results table matches the paper's numbers (rule 5.4). Command: `python3 -I tools/readme_results.py check README.md paper/numbers.tex`. Output: `README results table matches paper/numbers.tex`
- PASS fingerprint of the final data, so every number of the paper traces to this entry (rule 5.4). Command: `final_fingerprint`. Output: `commit 663afaa19991, results.json b0978eec63f82694, numbers.json fb392292e12f7a9d, numbers.tex af765893abebe114, coverage.json 2da0b627d3950338, resolver_selftest.json fc902b004fa23399, projects 83973 repositories 29317 owners 21839 H1 median 0.999 Holm family 11`

## 2026-12-01 19:43 GMT gate 3: PASS

Run as `scripts/gate.sh 3` at commit `663afaa`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS prose style. Command: `scripts/check_prose.sh`. Output: `PASS prose style: no em dash, en dash or semicolon in prose`
- PASS upstream reference sets hold every file of the pinned clones. Command: `upstream_sets_complete`. Output: `reference set sizes: esp-idf 132555, zephyr 275755, sdk-nrf 93054, mcuboot 4346. Files of the pinned clones missing from them: esp-idf 0, zephyr 0`
- PASS analysis stages refuse root. Command: `refuses_root src/tables.py`. Output: `exit=1 message=refusing to run as root. Use scripts/as_census.sh`
- PASS resolver selftest: ground truth, negative test, official tool agreement. Command: `scripts/as_census.sh /opt/census-venv/bin/python -I tools/selftest_resolver.py data/kconfig-history/esp-idf out/baselines/esp-idf`. Output: `PASS official tool agreement: cases 180, symbols compared 242579, cases with a difference 0`
- PASS pipeline selftest with planted ground truth, both frameworks. Command: `scripts/as_census.sh python3 -I tools/selftest_pipeline.py data/kconfig-history/esp-idf out/baselines/esp-idf out/catalogue/esp-idf.resolved.json out/catalogue/esp-idf.renames.json out/analysis/release_dates.json /opt/census-venv/bin/python catalogue/zephyr.json`. Output: `pipeline selftest: all planted values came out, clean projects gave no departure`
- PASS statistics code agrees with reference libraries. Command: `scripts/as_census.sh python3 -I tools/selftest_stats.py`. Output: `statistics selftest: all checks passed`
- PASS Zephyr file selection selftest: replacement, merge order, negative test. Command: `scripts/as_census.sh python3 -I tools/selftest_zephyr_files.py`. Output: `zephyr file selection selftest: PASS (0 failing)`
