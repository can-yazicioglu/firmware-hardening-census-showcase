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
- PASS Zephyr reference list reproduces byte for byte. Command: `zephyr_list_reproduces`. Output: `database v4.5.0: rules 70 (base 41, strict only 29), markers 9, entries only in the older database 114, skipped lines 1, rules without symbol ['BT_KEYS_LOG_LEVEL_DBG', 'BT_SMP_LOG_LEVEL_DBG'] `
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
- PASS Zephyr reference list reproduces byte for byte. Command: `zephyr_list_reproduces`. Output: `database v4.5.0: rules 70 (base 41, strict only 29), markers 9, entries only in the older database 114, skipped lines 1, rules without symbol ['BT_KEYS_LOG_LEVEL_DBG', 'BT_SMP_LOG_LEVEL_DBG']`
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
- PASS Zephyr reference list reproduces byte for byte. Command: `zephyr_list_reproduces`. Output: `database v4.5.0: rules 70 (base 41, strict only 29), markers 9, entries only in the older database 114, skipped lines 1, rules without symbol ['BT_KEYS_LOG_LEVEL_DBG', 'BT_SMP_LOG_LEVEL_DBG']`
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
- PASS Zephyr reference list reproduces byte for byte. Command: `zephyr_list_reproduces`. Output: `database v4.5.0: rules 70 (base 41, strict only 29), markers 9, entries only in the older database 114, skipped lines 1, rules without symbol ['BT_KEYS_LOG_LEVEL_DBG', 'BT_SMP_LOG_LEVEL_DBG']`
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

## 2026-12-01 21:00 GMT gate 4: PASS

Run as `scripts/gate.sh 4` at commit `46ef901`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS paper on the final data: build, prose, acronyms, form, worded claims. Command: `scripts/check_paper.sh out/report results.json`. Output: `paper checks: PASS (0 failing)`
- PASS README results table matches the paper's numbers (rule 5.4). Command: `python3 -I tools/readme_results.py check README.md paper/numbers.tex`. Output: `README results table matches paper/numbers.tex`
- PASS fingerprint of the final data, so every number of the paper traces to this entry (rule 5.4). Command: `final_fingerprint`. Output: `commit 46ef901a5e96, results.json b0978eec63f82694, numbers.json fb392292e12f7a9d, numbers.tex af765893abebe114, coverage.json 2da0b627d3950338, resolver_selftest.json fc902b004fa23399, projects 83973 repositories 29317 owners 21839 H1 median 0.999 Holm family 11`

## 2026-12-02 02:20 GMT gate 3: PASS

Run as `scripts/gate.sh 3` at commit `784d055`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS prose style. Command: `scripts/check_prose.sh`. Output: `PASS prose style: no em dash, en dash or semicolon in prose`
- PASS upstream reference sets hold every file of the pinned clones. Command: `upstream_sets_complete`. Output: `reference set sizes: esp-idf 132555, zephyr 275755, sdk-nrf 93054, mcuboot 4346. Files of the pinned clones missing from them: esp-idf 0, zephyr 0`
- PASS analysis stages refuse root. Command: `refuses_root src/tables.py`. Output: `exit=1 message=refusing to run as root. Use scripts/as_census.sh`
- PASS resolver selftest: ground truth, negative test, official tool agreement. Command: `scripts/as_census.sh /opt/census-venv/bin/python -I tools/selftest_resolver.py data/kconfig-history/esp-idf out/baselines/esp-idf`. Output: `PASS official tool agreement: cases 180, symbols compared 242579, cases with a difference 0`
- PASS pipeline selftest with planted ground truth, both frameworks. Command: `scripts/as_census.sh python3 -I tools/selftest_pipeline.py data/kconfig-history/esp-idf out/baselines/esp-idf out/catalogue/esp-idf.resolved.json out/catalogue/esp-idf.renames.json out/analysis/release_dates.json /opt/census-venv/bin/python catalogue/zephyr.json`. Output: `pipeline selftest: all planted values came out, clean projects gave no departure`
- PASS statistics code agrees with reference libraries. Command: `scripts/as_census.sh python3 -I tools/selftest_stats.py`. Output: `statistics selftest: all checks passed`
- PASS Zephyr file selection selftest: replacement, merge order, negative test. Command: `scripts/as_census.sh python3 -I tools/selftest_zephyr_files.py`. Output: `zephyr file selection selftest: PASS (0 failing)`
- PASS validation breakdown selftest: direction of a round trip difference, negative test. Command: `scripts/as_census.sh python3 -I tools/explore_validation.py --selftest catalogue/esp-idf.json`. Output: `validation breakdown selftest: PASS (0 failing)`

## 2026-12-02 02:20 GMT gate 4: PASS

Run as `scripts/gate.sh 4` at commit `784d055`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS paper on the final data: build, prose, acronyms, form, worded claims. Command: `scripts/check_paper.sh out/report results.json`. Output: `paper checks: PASS (0 failing)`
- PASS README results table matches the paper's numbers (rule 5.4). Command: `python3 -I tools/readme_results.py check README.md paper/numbers.tex`. Output: `README results table matches paper/numbers.tex`
- PASS fingerprint of the final data, so every number of the paper traces to this entry (rule 5.4). Command: `final_fingerprint`. Output: `commit 784d055f2d6d, results.json 7ab26a8aeac8bb72, numbers.json 8562b1faae28e058, numbers.tex fc405182d78eeea6, coverage.json 2da0b627d3950338, resolver_selftest.json fc902b004fa23399, projects 83973 repositories 29317 owners 21839 H1 median 0.999 Holm family 11`

## 2026-12-02 02:21 GMT re-run of stages 2 and 3 with the corrected rule for the defaults file of a chip target (fourth feedback round): PASS

Run in a fresh workspace from the archives of the branch `data` (`scripts/restore_census.sh`, output `PASS census restored`, 195,111 blob files) with the reference data rebuilt (`scripts/build_reference_data.sh`, output `decision record reproduces the committed one` and `Zephyr reference list reproduces the committed one`). The code is that of commit `784d055`, at which gates 3 and 4 above passed. The workspace restarted at about 00:15 and 00:38 and stopped the running jobs, so stage 2 ran in resumable chunks (`tools/run_stage2_chunks.py`).

- PASS the framework's build reads a target file only next to a listed defaults file. Command: `grep` for the two existence tests in `tools/cmake/project.cmake` and `tools/cmake/kconfig.cmake` of the upstream tags v3.3.6, v4.0.4, v4.1.4, v4.2.5, v4.3.7, v4.4.8, v5.0.9, v5.2.8, v5.5.6, v6.0.3 and v6.1.1 (fetched from the upstream repository). Output: every `project.cmake` holds `if(EXISTS "${CMAKE_SOURCE_DIR}/sdkconfig.defaults")` before it lists the file (v3.3.6 without the quotes), and every `kconfig.cmake` tests `<listed file>.<target>` only for a listed file (v6.1.1 line 190: `if(EXISTS "${sdkconfig_default}.${idf_target}")` inside `foreach(sdkconfig_default ${sdkconfig_defaults})`, v4.0.4 line 161 and v3.3.6 line 110 with the single listed file).
- PASS stage 1 reproduces its recorded output. Command: `scripts/as_census.sh python3 -I src/tables.py data/census data/upstream out/analysis`. Output: `stage1.json` identical, `projects.jsonl` sha256 ed5dd494697c5b18, `repos.jsonl` d250b8d02c731ffe, the inputs of every earlier run of stage 2.
- PASS the code before the correction reproduces the archived records of the affected projects, and the switch for the frozen rule gives the same records. Command: `src/effective.py` of commit `46ef901` and of this commit with `EFFECTIVE_FROZEN_TARGET_FILES=1` on the 177 projects whose record the correction changes. Output: 177 of 177 records equal apart from the new field `target_files_without_base`, which 175 of them carry. Strata of the 177: fragments 141, full 34, none 2 with the frozen rule, and none 143, full 34 with the corrected rule.
- PASS the chunked runner gives the output of `src/effective.py`. Command: both on the 177 projects. Output: records and summary byte for byte equal, also after a stopped and resumed run.
- PASS stage 2 with the corrected rule differs from the archived output only in the affected records. Command: `tools/run_stage2_chunks.py` on all projects (00:50 to 01:14), then the 177 records replaced by those of the code before the correction. Output: sha256 af627992acc38bbf, equal to the archived `esp_items-20261201T194559.jsonl.gz` of the branch `data`. New `esp_items.jsonl` 6079c29aa8340d3f. Summary: evaluated fragments 38,186 (before 38,327), full 22,380, none 23,407 (before 23,266), projects 85,960, resolver errors 0, code sha256 45a8b1dd1583a732.
- PASS stage 2 one release line older. Command: the same runner with `EFFECTIVE_LINE_SHIFT=1 EFFECTIVE_SUFFIX=_shifted` (01:14 to 01:51). Output: 85,960 records of the same projects as the main run, the same summary and inputs as the main run, and the records of the 177 projects equal a separate run of `src/effective.py` on them. `esp_items_shifted.jsonl` 72028e6805bb7397.
- PASS the results of the frozen rule are reproduced from the new outputs. Command: `python3 -I src/estimate.py` on a copy of both new stage 2 outputs in which the 177 records are those of the frozen rule. Output: `results.json` sha256 b0978eec63f82694, byte for byte the results of the earlier rounds.
- PASS stage 3 with the corrected rule. Command: `scripts/as_census.sh python3 -I src/estimate.py out/analysis out/catalogue/esp-idf.resolved.json out/baselines/esp-idf results.json`. Output: `{"projects": 83973, "owners": 21839, "items_reported": 77, "confirmatory_tests": 11, "written": "results.json"}`, sha256 7ab26a8aeac8bb72. H1 median 0.998981 as before (interval 0.998620 to 0.999221, before 0.998621 to 0.999221). H2 p 0.000672 (before 0.000528), Holm 0.00537 (before 0.005). H3 both at the floor of 0.0005, Holm 0.005. H4 stack protector p 1.5e-10, any tier 1 hardening p 0.910. No term of H5 below 0.05 after Holm (smallest 0.141). Hardening departures 3,442 (before 3,443), weakening 4,830 (before 4,835). Round trip 6,594 projects, 166,594 comparisons, 609 differences (before 6,628, 167,468 and 617).
- PASS Zephyr step with the merge order of a repeated name. Command: `scripts/as_census.sh python3 -I src/zephyr_explicit.py data/census out/analysis catalogue/zephyr.json`. Output: every earlier key of `zephyr_results.json` identical, and `selection` adds `applications_naming_a_file_twice` 6 and `applications_whose_values_change_with_the_merge_order` 0.
- PASS exploratory validation breakdown. Command: `scripts/as_census.sh python3 -I tools/explore_validation.py ...`, twice. Output: both runs byte for byte equal. On the output of the frozen rule the corrected tool gives every earlier key unchanged (473 tier 1 and 144 tier 2 differences, 47 pairs of two safe levels, all in the tier 2 items T1, T5 and T3). With the corrected rule: 466 tier 1 differences (128 with the full file safe and the fragments unsafe, 338 the other way, 0 pairs of two safe levels) and 143 tier 2 differences (46 such pairs: T1 35, T5 10, T3 1). Secure boot 4 of 5 and stack protector 33 of 75 full files whose fragments do not enable it, as before. All 33 have the fragments at the level none.
- PASS exploratory comparison of the two rules. Command: `scripts/as_census.sh python3 -I tools/explore_selection.py data/census out/analysis out/catalogue/esp-idf.resolved.json out/analysis/results.json out/analysis/explore_selection.json /opt/census-venv/bin/python data/kconfig-history/esp-idf out/baselines/esp-idf out/catalogue/esp-idf.renames.json`, several times. Output: 175 projects hold a target file without its base file, 141 moved from fragments to none, 34 with a full file, 51 pairs of a project and an item change, largest change of a weighted safe share 0.0088 percentage points (T3, among tier 1 items 0.0041 for N8), H1 median 0.998980802255404 under both rules, 0 projects exposed to the other order of target files on the lines 4.1 to 4.4. The first run listed the items with equal counts in the order of a set. The list is now sorted, and the runs after that are byte for byte equal. The earlier part of the output: 1,094 projects marked, 1,047 without a full file, largest change 0.2553 points.
- PASS second method, board files, frame gap. Command: `tools/second_method_counts.py`, `tools/explore_board_files.py`, `tools/explore_frame_gap.py` as in `scripts/run_analysis.sh`. Output: `second_method.json` identical. `explore_board_files.json` differs only in the strata of the board files (fragments 906, none 3,454, before 915 and 3,445). `explore_frame_gap.json`: 770 missed and 7,189 found repositories as before, and no share or interval end of its measures moves by more than 0.0032.
- PASS report and paper. Command: `scripts/as_census.sh python3 -I src/report.py out/analysis out/catalogue/esp-idf.resolved.json out/baselines/esp-idf out/report results.json`, then `scripts/check_paper.sh out/report results.json`. Output: `report written to out/report: figures 10, tables 18`, the five data figures print the same words and numbers as before, `paper checks: PASS (0 failing)` with 19 pages, abstract 249 words, 138 worded claims, 0 overfull lines. 48 numbers that the paper prints change (list in `paper/rewrite/feedback-round-4.md`).
- PASS negative tests of the four new claim tests. Command: `tools/check_claims.py` on five copies of the outputs with one changed value each (the count of projects with a defaults file, a pair of two safe levels in tier 1, equal denominators in the table, a larger change of a share, one more moved project). Output: the claim test of the sentence fails in each case and no other test fails.
- Files: results.json 7ab26a8aeac8bb72, numbers.json 8562b1faae28e058, numbers.tex fc405182d78eeea6, zephyr_results.json 9acd99cc2093bebd, explore_validation.json 4fb323dba0c99686, explore_selection.json 3efae8e985ba7945, explore_board_files.json dbd53e30f5f63f01, explore_frame_gap.json b798b484a4624ba6, stage2.json and stage2_shifted.json 0941a1099b68874e.

## 2026-12-02 02:26 GMT gate 3: PASS

Run as `scripts/gate.sh 3` at commit `898384c`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS prose style. Command: `scripts/check_prose.sh`. Output: `PASS prose style: no em dash, en dash or semicolon in prose`
- PASS upstream reference sets hold every file of the pinned clones. Command: `upstream_sets_complete`. Output: `reference set sizes: esp-idf 132555, zephyr 275755, sdk-nrf 93054, mcuboot 4346. Files of the pinned clones missing from them: esp-idf 0, zephyr 0`
- PASS analysis stages refuse root. Command: `refuses_root src/tables.py`. Output: `exit=1 message=refusing to run as root. Use scripts/as_census.sh`
- PASS resolver selftest: ground truth, negative test, official tool agreement. Command: `scripts/as_census.sh /opt/census-venv/bin/python -I tools/selftest_resolver.py data/kconfig-history/esp-idf out/baselines/esp-idf`. Output: `PASS official tool agreement: cases 180, symbols compared 242579, cases with a difference 0`
- PASS pipeline selftest with planted ground truth, both frameworks. Command: `scripts/as_census.sh python3 -I tools/selftest_pipeline.py data/kconfig-history/esp-idf out/baselines/esp-idf out/catalogue/esp-idf.resolved.json out/catalogue/esp-idf.renames.json out/analysis/release_dates.json /opt/census-venv/bin/python catalogue/zephyr.json`. Output: `pipeline selftest: all planted values came out, clean projects gave no departure`
- PASS statistics code agrees with reference libraries. Command: `scripts/as_census.sh python3 -I tools/selftest_stats.py`. Output: `statistics selftest: all checks passed`
- PASS Zephyr file selection selftest: replacement, merge order, negative test. Command: `scripts/as_census.sh python3 -I tools/selftest_zephyr_files.py`. Output: `zephyr file selection selftest: PASS (0 failing)`
- PASS validation breakdown selftest: direction of a round trip difference, negative test. Command: `scripts/as_census.sh python3 -I tools/explore_validation.py --selftest catalogue/esp-idf.json`. Output: `validation breakdown selftest: PASS (0 failing)`

## 2026-12-02 02:26 GMT gate 4: PASS

Run as `scripts/gate.sh 4` at commit `898384c`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS paper on the final data: build, prose, acronyms, form, worded claims. Command: `scripts/check_paper.sh out/report results.json`. Output: `paper checks: PASS (0 failing)`
- PASS README results table matches the paper's numbers (rule 5.4). Command: `python3 -I tools/readme_results.py check README.md paper/numbers.tex`. Output: `README results table matches paper/numbers.tex`
- PASS fingerprint of the final data, so every number of the paper traces to this entry (rule 5.4). Command: `final_fingerprint`. Output: `commit 898384c9971e, results.json 7ab26a8aeac8bb72, numbers.json 8562b1faae28e058, numbers.tex fc405182d78eeea6, coverage.json 2da0b627d3950338, resolver_selftest.json fc902b004fa23399, projects 83973 repositories 29317 owners 21839 H1 median 0.999 Holm family 11`

## 2026-12-02 15:26 GMT gate 3: PASS

Run as `scripts/gate.sh 3` at commit `fe7118c`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS prose style. Command: `scripts/check_prose.sh`. Output: `PASS prose style: no em dash, en dash or semicolon in prose`
- PASS upstream reference sets hold every file of the pinned clones. Command: `upstream_sets_complete`. Output: `reference set sizes: esp-idf 132555, zephyr 275755, sdk-nrf 93054, mcuboot 4346. Files of the pinned clones missing from them: esp-idf 0, zephyr 0`
- PASS analysis stages refuse root. Command: `refuses_root src/tables.py`. Output: `exit=1 message=refusing to run as root. Use scripts/as_census.sh`
- PASS resolver selftest: ground truth, negative test, official tool agreement. Command: `scripts/as_census.sh /opt/census-venv/bin/python -I tools/selftest_resolver.py data/kconfig-history/esp-idf out/baselines/esp-idf`. Output: `PASS official tool agreement: cases 180, symbols compared 242579, cases with a difference 0`
- PASS pipeline selftest with planted ground truth, both frameworks. Command: `scripts/as_census.sh python3 -I tools/selftest_pipeline.py data/kconfig-history/esp-idf out/baselines/esp-idf out/catalogue/esp-idf.resolved.json out/catalogue/esp-idf.renames.json out/analysis/release_dates.json /opt/census-venv/bin/python catalogue/zephyr.json`. Output: `pipeline selftest: all planted values came out, clean projects gave no departure`
- PASS statistics code agrees with reference libraries. Command: `scripts/as_census.sh python3 -I tools/selftest_stats.py`. Output: `statistics selftest: all checks passed`
- PASS Zephyr file selection selftest: replacement, merge order, negative test. Command: `scripts/as_census.sh python3 -I tools/selftest_zephyr_files.py`. Output: `zephyr file selection selftest: PASS (0 failing)`
- PASS validation breakdown selftest: direction of a round trip difference, negative test. Command: `scripts/as_census.sh python3 -I tools/explore_validation.py --selftest catalogue/esp-idf.json`. Output: `validation breakdown selftest: PASS (0 failing)`

## 2026-12-02 15:26 GMT gate 4: PASS

Run as `scripts/gate.sh 4` at commit `fe7118c`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS paper on the final data: build, prose, acronyms, form, worded claims. Command: `scripts/check_paper.sh out/report results.json`. Output: `paper checks: PASS (0 failing)`
- PASS README results table matches the paper's numbers (rule 5.4). Command: `python3 -I tools/readme_results.py check README.md paper/numbers.tex`. Output: `README results table matches paper/numbers.tex`
- PASS fingerprint of the final data, so every number of the paper traces to this entry (rule 5.4). Command: `final_fingerprint`. Output: `commit fe7118c6e40b, results.json 7ab26a8aeac8bb72, numbers.json 8562b1faae28e058, numbers.tex fc405182d78eeea6, coverage.json 2da0b627d3950338, resolver_selftest.json fc902b004fa23399, projects 83973 repositories 29317 owners 21839 H1 median 0.999 Holm family 11`

## 2026-12-02 15:27 GMT follow-up of the fourth feedback round, the published record of a reference and the closing lines: PASS

- PASS the reference to Potyondy et al. follows its published record. Command: three pages opened in the owner's browser with his leave (2026-12-02, 15:15 to 15:20): `https://dblp.org/rec/conf/ewsn/PotyondyRSTP24.html`, `https://doi.org/10.3217/13Y1-GP03` and `https://api.datacite.org/dois/10.3217/13y1-gp03` (and `https://doi.org/doiRA/10.3217/13Y1-GP03` for the registration agency). Output: DBLP gives the five authors, 'Workshop: Tabula Rasa: Starting Safe Stays Safe.', EWSN 2024, pages 301 to 305 and the DOI. The DOI resolves to the record of the ACM Digital Library with the same title and authors, 'EWSN '24: Proceedings of the 2024 International Conference on Embedded Wireless Systems and Networks', pages 301 to 305, published 10 December 2024, and no retraction notice. The registration agency is DataCite, and its record gives the same five creators and title, the publisher Graz University of Technology and the year 2024.
- PASS the closing lines of the sections. Command: `pdftotext paper/main.pdf -` and a count of both wordings. Output: 6 lines that cite Claude Opus 5.5 [9] and Claude Fable 5.2 [10] (Sections I, III, IV, V, VII and VIII) and 4 that cite Claude Opus 5.5 [9] alone (Sections II, VI, IX and X), each on two printed lines. 19 pages, the right column of the last page ends at y 690.2.
- PASS the change list explains every change of the paper's text. Command: the listed pairs of old and new text applied to `paper/main.tex` and the six changed sections of commit `46ef901` (session script). Output: byte for byte the files of commit `fe7118c`.
- PASS list of AI statements. Command: `python3 -I tools/ai_statements.py SHOWCASE_CLONE OUT.txt`. Output: both closing lines with their sections, and the references [9] Claude Opus 5.5 and [10] Claude Fable 5.2.
- PASS readiness checks. Command: a spell check of the text of the built paper with the package pyspellchecker in the session workspace, and `pdffonts paper/main.pdf`. Output: 158 of 1,918 distinct words outside the dictionary, all of them names, technical terms or words joined at a line end by the text extraction, and 27 fonts, all embedded.

## 2026-12-02 15:53 GMT gate 4: PASS

Run as `scripts/gate.sh 4` at commit `63d25f3`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS paper on the final data: build, prose, acronyms, form, worded claims. Command: `scripts/check_paper.sh out/report results.json`. Output: `paper checks: PASS (0 failing)`
- PASS README results table matches the paper's numbers (rule 5.4). Command: `python3 -I tools/readme_results.py check README.md paper/numbers.tex`. Output: `README results table matches paper/numbers.tex`
- PASS fingerprint of the final data, so every number of the paper traces to this entry (rule 5.4). Command: `final_fingerprint`. Output: `commit 63d25f32a856, results.json 7ab26a8aeac8bb72, numbers.json 8562b1faae28e058, numbers.tex fc405182d78eeea6, coverage.json 2da0b627d3950338, resolver_selftest.json fc902b004fa23399, projects 83973 repositories 29317 owners 21839 H1 median 0.999 Holm family 11`

## 2026-12-02 16:12 GMT gate 3: PASS

Run as `scripts/gate.sh 3` at commit `63d25f3`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS prose style. Command: `scripts/check_prose.sh`. Output: `PASS prose style: no em dash, en dash or semicolon in prose`
- PASS upstream reference sets hold every file of the pinned clones. Command: `upstream_sets_complete`. Output: `reference set sizes: esp-idf 132555, zephyr 275755, sdk-nrf 93054, mcuboot 4346. Files of the pinned clones missing from them: esp-idf 0, zephyr 0`
- PASS analysis stages refuse root. Command: `refuses_root src/tables.py`. Output: `exit=1 message=refusing to run as root. Use scripts/as_census.sh`
- PASS resolver selftest: ground truth, negative test, official tool agreement. Command: `scripts/as_census.sh /opt/census-venv/bin/python -I tools/selftest_resolver.py data/kconfig-history/esp-idf out/baselines/esp-idf`. Output: `PASS official tool agreement: cases 180, symbols compared 242579, cases with a difference 0`
- PASS pipeline selftest with planted ground truth, both frameworks. Command: `scripts/as_census.sh python3 -I tools/selftest_pipeline.py data/kconfig-history/esp-idf out/baselines/esp-idf out/catalogue/esp-idf.resolved.json out/catalogue/esp-idf.renames.json out/analysis/release_dates.json /opt/census-venv/bin/python catalogue/zephyr.json`. Output: `pipeline selftest: all planted values came out, clean projects gave no departure`
- PASS statistics code agrees with reference libraries. Command: `scripts/as_census.sh python3 -I tools/selftest_stats.py`. Output: `statistics selftest: all checks passed`
- PASS Zephyr file selection selftest: replacement, merge order, negative test. Command: `scripts/as_census.sh python3 -I tools/selftest_zephyr_files.py`. Output: `zephyr file selection selftest: PASS (0 failing)`
- PASS validation breakdown selftest: direction of a round trip difference, negative test. Command: `scripts/as_census.sh python3 -I tools/explore_validation.py --selftest catalogue/esp-idf.json`. Output: `validation breakdown selftest: PASS (0 failing)`

## 2026-12-02 16:45 GMT gate 3: PASS

Run as `scripts/gate.sh 3` at commit `9c1e09c`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS prose style. Command: `scripts/check_prose.sh`. Output: `PASS prose style: no em dash, en dash or semicolon in prose`
- PASS upstream reference sets hold every file of the pinned clones. Command: `upstream_sets_complete`. Output: `reference set sizes: esp-idf 132555, zephyr 275755, sdk-nrf 93054, mcuboot 4346. Files of the pinned clones missing from them: esp-idf 0, zephyr 0`
- PASS analysis stages refuse root. Command: `refuses_root src/tables.py`. Output: `exit=1 message=refusing to run as root. Use scripts/as_census.sh`
- PASS resolver selftest: ground truth, negative test, official tool agreement. Command: `scripts/as_census.sh /opt/census-venv/bin/python -I tools/selftest_resolver.py data/kconfig-history/esp-idf out/baselines/esp-idf`. Output: `PASS official tool agreement: cases 180, symbols compared 242579, cases with a difference 0`
- PASS pipeline selftest with planted ground truth, both frameworks. Command: `scripts/as_census.sh python3 -I tools/selftest_pipeline.py data/kconfig-history/esp-idf out/baselines/esp-idf out/catalogue/esp-idf.resolved.json out/catalogue/esp-idf.renames.json out/analysis/release_dates.json /opt/census-venv/bin/python catalogue/zephyr.json`. Output: `pipeline selftest: all planted values came out, clean projects gave no departure`
- PASS statistics code agrees with reference libraries. Command: `scripts/as_census.sh python3 -I tools/selftest_stats.py`. Output: `statistics selftest: all checks passed`
- PASS Zephyr file selection selftest: replacement, merge order, negative test. Command: `scripts/as_census.sh python3 -I tools/selftest_zephyr_files.py`. Output: `zephyr file selection selftest: PASS (0 failing)`
- PASS validation breakdown selftest: direction of a round trip difference, negative test. Command: `scripts/as_census.sh python3 -I tools/explore_validation.py --selftest catalogue/esp-idf.json`. Output: `validation breakdown selftest: PASS (0 failing)`

## 2026-12-02 16:46 GMT gate 4: PASS

Run as `scripts/gate.sh 4` at commit `9c1e09c`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS paper on the final data: build, prose, acronyms, form, worded claims. Command: `scripts/check_paper.sh out/report results.json`. Output: `paper checks: PASS (0 failing)`
- PASS README results table matches the paper's numbers (rule 5.4). Command: `python3 -I tools/readme_results.py check README.md paper/numbers.tex`. Output: `README results table matches paper/numbers.tex`
- PASS fingerprint of the final data, so every number of the paper traces to this entry (rule 5.4). Command: `final_fingerprint`. Output: `commit 9c1e09c48499, results.json 7ab26a8aeac8bb72, numbers.json 8562b1faae28e058, numbers.tex fc405182d78eeea6, coverage.json 2da0b627d3950338, resolver_selftest.json fc902b004fa23399, projects 83973 repositories 29317 owners 21839 H1 median 0.999 Holm family 11`

## 2026-12-02 16:49 GMT fifth feedback round, the strata described by the files that are read: PASS

Checks behind the verdicts and the changes of the fifth feedback round (`paper/rewrite/feedback-round-5.md` in the private repository). The code and the paper are those of commit `9c1e09c`, at which gates 3 and 4 above passed. No output of the analysis changed.

- PASS the version that the review was made from. Command: `sha256sum` and `pdfinfo` of the two PDFs that the owner sent, `pdftotext` of both compared page by page with the citation numbers masked (session script), `cmp` of the files of the LaTeX package of the afternoon with those of commit `63d25f3`, and `git log` of the public copy. Output: the PDF of the night has 519,370 bytes, the creation time 02:05:42 UTC and the SHA-256 7ef414bc..., the values that the review names, and the commit of the public copy that it names (505329e) is the sync of 02:29:09 UTC. The PDF of the afternoon (SHA-256 6e74bbaa...) has the text of the build of `63d25f3`, and its package holds `main.tex`, `numbers.tex`, `references.bib` and the ten section files of that commit byte for byte. The two PDFs differ on pages 2, 5, 8, 15 and 18 (the lines at the end of six sections) and on page 19 (the references) only, and every page starts and ends with the same words.
- PASS stage 1 reproduces its recorded output. Command: `scripts/restore_census.sh` (output `blob files: 195111 restored, 195111 listed in packed.list` and `PASS census restored`), `scripts/build_reference_data.sh` (output `decision record reproduces the committed one` and `Zephyr reference list reproduces the committed one`, baselines and release dates equal to the restored ones), then `scripts/as_census.sh python3 -I src/tables.py data/census data/upstream` with a scratch directory for its output. Output: `stage1.json` identical to the stored one, `projects.jsonl` sha256 ed5dd494697c5b18 and `repos.jsonl` d250b8d02c731ffe, as recorded on 2026-12-02 at 02:21.
- PASS what the projects of the none stratum hold. Command: session scripts that join the records of stage 2 (`esp_items.jsonl`, sha256 6079c29aa8340d3f) with `projects.jsonl` and the stored files. Output: 23,407 analysed projects in the none stratum. 17,012 hold no file whose name starts with `sdkconfig` in the project directory and 6,395 hold one (6,107 one with a configuration line). Stage 2 counts unused files (`n_sdkconfig_files_not_used`) for 6,150 of them (26.3 %), and 141 of these hold a defaults file of a chip target without its base file. 258 hold an `sdkconfig.defaults` without a configuration line. In the whole population stage 2 counts unused files for 30,669 of 83,973 projects (36.5 %, the share that the paper prints).
- PASS the rule for a full file. Command: a session script over the same join. Output: 22,460 analysed projects hold a file named `sdkconfig`. 22,380 of these files are full files by the rule of `src/effective.py` (the header that the framework writes, or `FULL_MIN_LINES = 400`), which is the full stratum. The other 80 (72 projects of the none stratum, 8 of the fragments stratum) have no header and at most 391 configuration lines, and stage 2 does not read them. 18 of the 80 write a symbol of a catalogue item, 17 of them a tier 1 symbol.
- PASS the new worded claims hold on the data. Command: `python3 -I tools/check_claims.py paper out/report out/analysis results.json`. Output: 145 claims hold. The seven new ones: `src/effective.py: FULL_MIN_LINES = 400, header pattern 'Automatically generated file|Project Configuration'`, `full 22380, fragments 38186 (0 without a read fragment), none 23407 (0 with one)`, `6150 of 23407 projects of the none stratum hold such files`, `0 of 23407 projects of the none stratum have an item away from its default`, `60566 projects, full 22380 plus fragments 38186` for the departures and for the models of Table 5, and `38186 projects, fragments stratum 38186`.
- PASS negative tests of the seven new claim tests. Command: the test functions of `tools/check_claims.py` on changed copies of their inputs (session script): one record of the none stratum with a read fragment, 50 records of the none stratum without unused files, the same 50 with one item away from its default, `results.json` with one more project in the fragments stratum, and a copy of the tool next to a source with `FULL_MIN_LINES = 300`. Output: every test fails on its changed input (`none 23407 (1 with one)`, `0 of 50`, `1 of 50`, `full 22380 plus fragments 38187` and `fragments stratum 38187`, `FULL_MIN_LINES = 300`), and the 50 unchanged records pass.
- PASS the page budget of the new wording. Command: `scripts/build_paper.sh` in a scratch copy with the proposed edits before the owner decided, `pdftotext -bbox-layout` and `tools/check_paper_form.py`. Output: 19 pages with every edit and the new AI wording, 0 lines too wide, every table, figure and section heading on its earlier page, and the last line of the biography at y 699.2 on page 19 (before 690.2). A variant with a count added in Section VII has 20 pages.
- PASS the change list explains every change of the paper's text. Command: the listed pairs of old and new text applied to `paper/main.tex` and the four changed sections of commit `63d25f3` (session script). Output: byte for byte the files of commit `9c1e09c`, apart from two added comment lines of `paper/main.tex`, which the list names. No other file under `paper/` changed, and `paper/numbers.tex` has the sha256 fc405182d78eeea6 as before.
- PASS the lines at the end of the sections. Command: `pdftotext -bbox-layout paper/main.pdf` and `python3 -I tools/ai_statements.py`. Output: ten lines of two printed lines each. The line that cites Claude Opus 5.5 [9] and Claude Fable 5.2 [10] ends Sections I, III, IV, V, VI, VII and VIII, and the line that cites Claude Opus 5.5 [9] alone ends Sections II, IX and X.
- PASS the LaTeX package. Command: `scripts/make_latex_package.sh`. Output: `PASS the package compiles from scratch to the text of paper/main.pdf (Pages: 19)`, 67 files.
- PASS readiness checks. Command: `pdffonts paper/main.pdf`, and the words of the text of the built paper compared with those of the version of the afternoon (session script). Output: 27 fonts, all embedded. Three new words (carries, construction, fifth), all spelled correctly, and seven strings that the text extraction joins at a line end. The spell check with the package pyspellchecker was not run in this round: the session's permission check refused the command that installs the package, and the limit was not bypassed.

## 2026-12-02 18:32 GMT gate 4: PASS

Run as `scripts/gate.sh 4` at commit `9c24719`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS paper on the final data: build, prose, acronyms, form, worded claims. Command: `scripts/check_paper.sh out/report results.json`. Output: `paper checks: PASS (0 failing)`
- PASS README results table matches the paper's numbers (rule 5.4). Command: `python3 -I tools/readme_results.py check README.md paper/numbers.tex`. Output: `README results table matches paper/numbers.tex`
- PASS fingerprint of the final data, so every number of the paper traces to this entry (rule 5.4). Command: `final_fingerprint`. Output: `commit 9c247194eff6, results.json 7ab26a8aeac8bb72, numbers.json 8562b1faae28e058, numbers.tex fc405182d78eeea6, coverage.json 2da0b627d3950338, resolver_selftest.json fc902b004fa23399, projects 83973 repositories 29317 owners 21839 H1 median 0.999 Holm family 11`

## 2026-12-02 19:19 GMT gate 4: PASS

Run as `scripts/gate.sh 4` at commit `957a108`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS paper on the final data: build, prose, acronyms, form, worded claims. Command: `scripts/check_paper.sh out/report results.json`. Output: `paper checks: PASS (0 failing)`
- PASS README results table matches the paper's numbers (rule 5.4). Command: `python3 -I tools/readme_results.py check README.md paper/numbers.tex`. Output: `README results table matches paper/numbers.tex`
- PASS fingerprint of the final data, so every number of the paper traces to this entry (rule 5.4). Command: `final_fingerprint`. Output: `commit 957a1085231c, results.json 7ab26a8aeac8bb72, numbers.json 8562b1faae28e058, numbers.tex fc405182d78eeea6, coverage.json 2da0b627d3950338, resolver_selftest.json fc902b004fa23399, projects 83973 repositories 29317 owners 21839 H1 median 0.999 Holm family 11`

## 2026-12-02 19:31 GMT gate 3: PASS

Run as `scripts/gate.sh 3` at commit `957a108`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS prose style. Command: `scripts/check_prose.sh`. Output: `PASS prose style: no em dash, en dash or semicolon in prose`
- PASS upstream reference sets hold every file of the pinned clones. Command: `upstream_sets_complete`. Output: `reference set sizes: esp-idf 132555, zephyr 275755, sdk-nrf 93054, mcuboot 4346. Files of the pinned clones missing from them: esp-idf 0, zephyr 0`
- PASS analysis stages refuse root. Command: `refuses_root src/tables.py`. Output: `exit=1 message=refusing to run as root. Use scripts/as_census.sh`
- PASS resolver selftest: ground truth, negative test, official tool agreement. Command: `scripts/as_census.sh /opt/census-venv/bin/python -I tools/selftest_resolver.py data/kconfig-history/esp-idf out/baselines/esp-idf`. Output: `PASS official tool agreement: cases 180, symbols compared 242579, cases with a difference 0`
- PASS pipeline selftest with planted ground truth, both frameworks. Command: `scripts/as_census.sh python3 -I tools/selftest_pipeline.py data/kconfig-history/esp-idf out/baselines/esp-idf out/catalogue/esp-idf.resolved.json out/catalogue/esp-idf.renames.json out/analysis/release_dates.json /opt/census-venv/bin/python catalogue/zephyr.json`. Output: `pipeline selftest: all planted values came out, clean projects gave no departure`
- PASS statistics code agrees with reference libraries. Command: `scripts/as_census.sh python3 -I tools/selftest_stats.py`. Output: `statistics selftest: all checks passed`
- PASS Zephyr file selection selftest: replacement, merge order, negative test. Command: `scripts/as_census.sh python3 -I tools/selftest_zephyr_files.py`. Output: `zephyr file selection selftest: PASS (0 failing)`
- PASS validation breakdown selftest: direction of a round trip difference, negative test. Command: `scripts/as_census.sh python3 -I tools/explore_validation.py --selftest catalogue/esp-idf.json`. Output: `validation breakdown selftest: PASS (0 failing)`

## 2026-12-02 19:32 GMT Paperpal round, the grammar fixes of the Paperpal Preflight edited file: PASS

Checks behind the verdicts and the changes of the Paperpal round (`paper/rewrite/paperpal-round.md` in the private repository). The paper and the code are those of commit `957a108` (with `20faa77` and `b9df75b` before it), at which gate 4 above passed and gate 3 above passed. No output of the analysis changed.

- PASS the version that the edited file was made from. Command: `sha256sum` and `pdfinfo` of the three files the owner attached, `cmp` of the files of his zip with those of commit `9c24719`, and a session script that rebuilds the original text of the edited file from its PDF (pdfplumber, red characters with a line through the middle are deletions, with a line under them insertions) and compares it with `pdftotext` of the round5 build by runs of five words. Output: the edited file has 46 pages (Microsoft Office Word, Aspose.Words for Java 23.5.0, created 2026-12-02 17:17:10 UTC, SHA-256 8f692df73ced352b...). The zip holds 67 files, its 65 sources equal those of `9c24719` byte for byte and its main.pdf has SHA-256 f0673b66a7924d4a (round5). The owner's PDF has SHA-256 af8cc26c... and 18,304 words equal to a new build of `9c24719`. Every sentence of the rebuilt original is in the round5 text. The words that differ are page furniture, labels inside the figures, table cells, quotation marks, hyphens and spaces lost at line ends, and the space before the percent sign.
- PASS every tracked edit judged. Command: session scripts that list the 977 clusters of tracked changes with their sentences, and a reading of each against the LaTeX source. Output: 59 applied, 3 partly applied, 8 applied with the owner's yes inside the AI declaration, 3 applied as the approved cut, 904 not applied, each with its reason in the change list. Four comments: one real (the space before the percent sign), three false. Three technical flags, all false: all six figures and five tables are cited in order in the LaTeX, the bibliography has 40 entries for 40 cited keys with no nocite, and Tables 1 to 5 appear in order in the PDF.
- PASS the style rules used. Command: the IEEE Editorial Style Manual for Authors (Google document linked from the IEEE Author Center page of that name) and Merriam-Webster's entries self- and self-test, read in the owner's Chrome on 2026-12-02. Output: Section III.A rule 2 (serial comma), rule 3 (parenthetic expressions between commas), Percentages and Decimals ("Only 2% of the transformers failed the test", the symbol repeated in ranges), Hyphenation Rules (Merriam-Webster first spelling, consistency in an article), That (restrictive) and Which (nonrestrictive). Merriam-Webster has no entry self-test and writes the combining form self- with a hyphen.
- PASS the page budget. Command: session scripts that apply each edit alone, or a set of edits, to a copy of the paper, build it with `scripts/build_paper.sh` and measure the position of the last word of page 19 (`pdftotext -bbox-layout`). Output: before the round, Machinery. at y 699.2 (yMax) on page 19. All fixes gave 20 pages (the end-of-document mark on page 20). The percent sign without space alone saves two lines. Two paragraphs grow by a line: IV-F (edits 423 and 424) and VII (edits 891, 898, 909 and 910). With the cut a, b and c that the owner chose and the AI wording: 19 pages, Machinery. at y 699.2 again (yMin 692.1).
- PASS the change list against the LaTeX. Command: session script that applies `paper/rewrite/paperpal-round-edits.json` (103 exact replacements, each found once) to the files of `9c24719` and compares the result with `b9df75b`. Output: 12 files, all equal byte for byte.
- PASS the paper checks. Command: `scripts/check_paper.sh out/report results.json`. Output: 19 pages, abstract 244 words (a number and its percent sign now count as one word), 9 index terms, 0 overfull lines, 145 claims hold. Eight anchors in `tools/check_claims.py` moved to the new wording, no test changed.
- PASS readiness checks. Command: `pdffonts paper/main.pdf` and pyspellchecker 0.9.1 (installed with `pip install --target /tmp/spell pyspellchecker`) over the words of the built PDF compared with the round5 build. Output: 27 fonts, all embedded. 188 unknown words against 192 before (names, symbols, technical terms), no new unknown word. New words in the text: approval, inspecting, punctuation, self (in self-test), suggested.
- PASS the LaTeX package. Command: `scripts/make_latex_package.sh`. Output: `PASS the package compiles from scratch to the text of paper/main.pdf (Pages: 19)`, 67 files, its sources equal those of `957a108`.

## 2026-12-02 21:31 GMT gate 4: PASS

Run as `scripts/gate.sh 4` at commit `504ebf7`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS paper on the final data: build, prose, acronyms, form, worded claims. Command: `scripts/check_paper.sh out/report results.json`. Output: `paper checks: PASS (0 failing)`
- PASS README results table matches the paper's numbers (rule 5.4). Command: `python3 -I tools/readme_results.py check README.md paper/numbers.tex`. Output: `README results table matches paper/numbers.tex`
- PASS fingerprint of the final data, so every number of the paper traces to this entry (rule 5.4). Command: `final_fingerprint`. Output: `commit 504ebf723eeb, results.json 7ab26a8aeac8bb72, numbers.json 8562b1faae28e058, numbers.tex fc405182d78eeea6, coverage.json 2da0b627d3950338, resolver_selftest.json fc902b004fa23399, projects 83973 repositories 29317 owners 21839 H1 median 0.999 Holm family 11`

## 2026-12-02 23:12 GMT gate 1: PASS

Run as `scripts/gate.sh 1` at commit `dd6eaf1`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS prose style. Command: `scripts/check_prose.sh`. Output: `PASS prose style: no em dash, en dash or semicolon in prose`
- PASS release snapshots pinned. Command: `history_pins`. Output: `release snapshots with a recorded commit: 42`
- PASS catalogue: symbols, evidence quotes and renames proven from official files. Command: `catalogue_checked`. Output: `catalogue items 82, symbols 137, releases scanned 19, failures 0`
- PASS catalogue: decision record reproduces byte for byte. Command: `decision_record_reproduces`. Output: `{"candidates": 744, "decisions": {"included": 124, "hidden": 97, "parameter": 78, "no_security_effect": 445}, "catalogue_items": 82, "catalogue_items_tier1": 74, "catalogue_items_tier2": 8, "catalogue_symbols": 137, "derived_aliases": 8, "catalogue_symbols_not_found_by_keywords": ["APPTRACE_ENABLE",`
- PASS Zephyr reference list reproduces byte for byte. Command: `zephyr_list_reproduces`. Output: `database v4.5.0: rules 70 (base 41, strict only 29), markers 9, entries only in the older database 114, skipped lines 1, rules without symbol ['BT_KEYS_LOG_LEVEL_DBG', 'BT_SMP_LOG_LEVEL_DBG']`
- PASS resolver refuses root. Command: `refuses_root src/idfconf.py`. Output: `exit=1 message=refusing to run as root. Use scripts/as_census.sh`
- PASS resolver selftest: ground truth, negative test, official tool agreement. Command: `scripts/as_census.sh /opt/census-venv/bin/python -I tools/selftest_resolver.py data/kconfig-history/esp-idf out/baselines/esp-idf`. Output: `PASS official tool agreement: cases 180, symbols compared 242579, cases with a difference 0`
- PASS redaction selftest with planted secrets. Command: `scripts/as_census.sh python3 -I tools/selftest_redact.py`. Output: `negative test detects a surviving value: PASS`
- PASS enumerator and collector refuse root. Command: `refuses_root src/fetch.py`. Output: `exit=1 message=refusing to run as root. Use scripts/as_census.sh`
- PASS method parts A and B frozen and committed. Command: `methods_frozen`. Output: `b078c39 2026-12-02T16:42:28+00:00 Describe the three strata by the files that are read (fifth feedback round)`

## 2026-12-02 23:14 GMT gate 2: PASS

Run as `scripts/gate.sh 2` at commit `dd6eaf1`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS prose style. Command: `scripts/check_prose.sh`. Output: `PASS prose style: no em dash, en dash or semicolon in prose`
- PASS all six discovery queries finished. Command: `enumeration_complete`. Output: `queries ['E1', 'E2', 'E3', 'Z1', 'Z2', 'Z3'], not finished []`
- PASS clone retry rule selftest with hand worked cases. Command: `scripts/as_census.sh python3 -I tools/selftest_retry_rule.py`. Output: `negative test detects a wrong expectation: PASS`
- PASS every candidate collected, failures retried on a later day. Command: `collection_complete`. Output: `candidates 39841, without record 0, failed 0, failed without a retry on a later day 0`
- PASS stored files hold no credential (filter applied again, secret patterns). Command: `scripts/as_census.sh python3 -I tools/scan_stored_secrets.py data/census`. Output: `PASS stored secrets: 155270 blobs, 0 of unknown kind, 0 change when filtered again, 0 pattern hits`
- PASS upstream reference sets hold every file of the pinned clones. Command: `upstream_sets_complete`. Output: `reference set sizes: esp-idf 132555, zephyr 275755, sdk-nrf 93054, mcuboot 4346. Files of the pinned clones missing from them: esp-idf 0, zephyr 0`

## 2026-12-02 23:17 GMT gate 3: PASS

Run as `scripts/gate.sh 3` at commit `dd6eaf1`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS prose style. Command: `scripts/check_prose.sh`. Output: `PASS prose style: no em dash, en dash or semicolon in prose`
- PASS upstream reference sets hold every file of the pinned clones. Command: `upstream_sets_complete`. Output: `reference set sizes: esp-idf 132555, zephyr 275755, sdk-nrf 93054, mcuboot 4346. Files of the pinned clones missing from them: esp-idf 0, zephyr 0`
- PASS analysis stages refuse root. Command: `refuses_root src/tables.py`. Output: `exit=1 message=refusing to run as root. Use scripts/as_census.sh`
- PASS resolver selftest: ground truth, negative test, official tool agreement. Command: `scripts/as_census.sh /opt/census-venv/bin/python -I tools/selftest_resolver.py data/kconfig-history/esp-idf out/baselines/esp-idf`. Output: `PASS official tool agreement: cases 180, symbols compared 242579, cases with a difference 0`
- PASS pipeline selftest with planted ground truth, both frameworks. Command: `scripts/as_census.sh python3 -I tools/selftest_pipeline.py data/kconfig-history/esp-idf out/baselines/esp-idf out/catalogue/esp-idf.resolved.json out/catalogue/esp-idf.renames.json out/analysis/release_dates.json /opt/census-venv/bin/python catalogue/zephyr.json`. Output: `pipeline selftest: all planted values came out, clean projects gave no departure`
- PASS statistics code agrees with reference libraries. Command: `scripts/as_census.sh python3 -I tools/selftest_stats.py`. Output: `statistics selftest: all checks passed`
- PASS Zephyr file selection selftest: replacement, merge order, negative test. Command: `scripts/as_census.sh python3 -I tools/selftest_zephyr_files.py`. Output: `zephyr file selection selftest: PASS (0 failing)`
- PASS validation breakdown selftest: direction of a round trip difference, negative test. Command: `scripts/as_census.sh python3 -I tools/explore_validation.py --selftest catalogue/esp-idf.json`. Output: `validation breakdown selftest: PASS (0 failing)`

## 2026-12-02 23:17 GMT gate 4: PASS

Run as `scripts/gate.sh 4` at commit `dd6eaf1`.

- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shell_lint`. Output: ``
- PASS paper on the final data: build, prose, acronyms, form, worded claims. Command: `scripts/check_paper.sh out/report results.json`. Output: `paper checks: PASS (0 failing)`
- PASS README results table matches the paper's numbers (rule 5.4). Command: `python3 -I tools/readme_results.py check README.md paper/numbers.tex`. Output: `README results table matches paper/numbers.tex`
- PASS fingerprint of the final data, so every number of the paper traces to this entry (rule 5.4). Command: `final_fingerprint`. Output: `commit dd6eaf13eecf, results.json 7ab26a8aeac8bb72, numbers.json 8562b1faae28e058, numbers.tex fc405182d78eeea6, coverage.json 2da0b627d3950338, resolver_selftest.json fc902b004fa23399, projects 83973 repositories 29317 owners 21839 H1 median 0.999 Holm family 11`

## 2026-12-02 23:20 GMT gate 0, the checks that a new workspace can run: PASS (two checks not run)

Run by hand at commit `dd6eaf1`. `scripts/gate.sh 0` was not run, because two of its checks need the pilot samples of 29 November, which no backup holds, so the gate would record a failure that the workspace causes. The gate script is unchanged.

- PASS toolchain present. Command: the toolchain line of `scripts/gate.sh`. Output: `Python 3.13.18`, `git version 2.43.0`, `ruff 0.17.6`, shellcheck `version: 0.11.0`, and the imports of kconfiglib, requests, pandas, scipy and statsmodels succeed
- PASS third party pins match local clones and upstream tags. Command: `scripts/as_census.sh scripts/check_pins.sh --remote`. Output: esp-idf v5.5.4 local HEAD and upstream tag `735507283d5b2f9fb363a1901172dbd9e847945d`, zephyr v4.3.0 local HEAD and upstream tag `3568e1b6d5cdd51a6b964a2a1d6d29200fea2056`
- PASS python lint clean. Command: `python3 -m ruff check src tools`. Output: `All checks passed!`
- PASS shell lint clean. Command: `shellcheck scripts/*.sh tools/*.sh`. Output: none, exit 0
- PASS prose style. Command: `scripts/check_prose.sh`. Output: `PASS prose style: no em dash, en dash or semicolon in prose`
- PASS collector refuses root. Command: `python3 -I src/collect.py x x x`. Output: exit 1, `refusing to run as root. Use scripts/as_census.sh`
- PASS analysis refuses root. Command: `python3 -I src/pilot_analyze.py x x x`. Output: exit 1, `refusing to run as root. Use scripts/as_census.sh`
- PASS parser selftest with planted ground truth. Command: `scripts/as_census.sh python3 -I tools/selftest_parser.py`. Output: `planted settings read back exactly: PASS`, `negative test detects a wrong expectation: PASS`
- NOT RUN pilot samples present, 350 repositories each. Reason: `data/pilot_esp` and `data/pilot_zephyr` are in no backup. The pilot is not a result and the paper never quotes it
- NOT RUN pilot counts agree between parser and grep. Reason: the same

## 2026-12-02 23:25 GMT last round before submission, the checks behind its changes: PASS

The sixth revision round, run with Claude Fable 5.2 (`paper/rewrite/submission-round.md` in the private repository). The paper and the code are those of commit `dd6eaf1`, at which gates 1, 2, 3 and 4 above passed. No output of the analysis changed.

- PASS the journal's pages read again. Command: the live pages opened in the owner's browser on 2026-12-02 (submission guidelines, preparing your article, the checklist file, stages of peer review, reviewer guidelines, post acceptance guide, both fee pages, the IEEE Author Center policy page, the IEEE Editorial Style Manual and the IEEE Reference Guide, the help pages of the submission form). Output: nothing changed since 2026-12-01, the LaTeX template of 2026-05-13 is current, and the record with the modification time of each page is in `docs/venue.md` of the private repository
- PASS prior work search repeated. Command: Google Scholar, IEEE Xplore, the ACM Digital Library, the USENIX site, arXiv, DBLP and OpenAlex through the owner's browser, and the lists of papers that cite the seven closest works. Output: no study that resolves the security configuration of the projects built with a microcontroller framework and compares it with the framework's defaults. Every query is in `docs/scope.md` of the private repository
- PASS references. Command: the handle record of each of the 27 DOIs, the Crossref or DataCite record of each, and each of the 13 addresses of the other entries, read on 2026-12-02. Output: all resolve and match the entries, no retraction, one Author Correction (SciPy 1.0, 2020) that changes no result. In the built PDF 40 references, all cited, numbered in the order of first appearance, and Figs. 1 to 6 and Tables 1 to 5 first cited in order
- PASS the reference list in the form of the IEEE Reference Guide. Command: `tools/make_bib.py` with its new rules, and the reference entries of the old and the new PDF side by side. Output: 17 entries changed. The first author and et al. in the six entries with more than six authors, the access date in the guide's form in nine entries, Art. no. in one, the issue number in one, single quotation marks inside two titles, and a path that may break in one. The source of truth keeps every author name
- PASS the paper checks. Command: `scripts/check_paper.sh out/report results.json`. Output: 19 pages, abstract 244 words, 9 index terms, 0 overfull lines, 147 claims hold
- PASS the two new claim tests can fail. Command: each test run against changed inputs. Output: the test of the Zephyr reference list fails when the first release, the last release, the number of skipped lines, the rule of release 4.5 or the last release with the table is changed (six changed inputs), and the test of the equal rates fails when one of the two owner counts is changed
- PASS the built paper is the prototype that the owner approved. Command: `cmp` of the text of `paper/main.pdf` with the text of the prototype sent to him before his answer. Output: equal
- PASS every word difference from the version of the Paperpal round is an approved change or a line break. Command: a word by word comparison of the two PDFs in the order of the page content (`pdftotext -raw`). Output: 45 differences, 35 of them approved changes and 10 the same words with another line break. Pages 1, 5, 10, 12, 18 and 19 differ, the other 13 pages are identical line for line
- PASS the 15 edits of the LaTeX sources. Command: the edits of `paper/rewrite/submission-round-edits.json` applied to the files of commit `bde3233`. Output: the files of this round byte for byte, and no other file under `paper/main.tex` or `paper/sections` changed
- PASS readiness checks. Command: `pdffonts paper/main.pdf`, `pdfinfo`, and pyspellchecker 0.9.1 over the words of the built PDF compared with the version of the Paperpal round. Output: 27 fonts, all embedded, no Type 3. No title, author or XMP metadata and no link annotation. 207 unknown words against 224 before (names, symbols, technical terms), and the only new ones are gmail (in the address) and a word broken at a line end
- PASS the defect of Zephyr's hardening tool in the pinned sources. Command: the table `scripts/kconfig/hardened.csv` and the reader `scripts/kconfig/hardenconfig.py` of every scanned release in `data/kconfig-history/zephyr`. Output: the line `DEBUG_COREDUMP=n` is in all nine scanned release tags from v3.4.0 to v4.4.2 and in none before, the reader of each keeps only rows with more than one field, and v4.5.0 has no such table. The owner made the finding public on 2026-12-02 (`docs/findings.md`)
- PASS the public copy. Command: `scripts/make_showcase.sh` into a scratch folder and a comparison with the public repository. Output: every check of the script passes. Since this round the public copy holds the Zephyr reference tool and list as the private repository does, so four lines of this log (the output of `zephyr_list_reproduces` of 2026-11-29 and 2026-11-30) show the words `, skipped lines 1` in the public copy too, which it had left out until the finding was public

## 2026-12-02 23:29 GMT the version for submission: PASS (the tag of the public copy is still to be set)

The files that the owner submits, built from the paper and code of commit `dd6eaf1` (private head `4c8c3f1` when they were made, public copy at `d75abed`).

- PASS the files. Command: `scripts/make_latex_package.sh` and `sha256sum`. Output: `Secure-by-Default-submission.pdf` (19 pages, 521,165 bytes, SHA-256 `f36f6a5d6331320795ad967658e838d38f793738212c9a13d88d31fa4be1cc8d`) and `Secure-by-Default-submission-latex.zip` (68 files at its top level, 1,756,771 bytes, SHA-256 `91394b5494bcd68966ff495877ed1bee41b61edd477325eaf61ce07b75998900`). The `main.pdf` inside the zip is the PDF byte for byte. Both are far below the journal's limit of 40 MB per file
- PASS the package compiles from scratch. Command: the zip unpacked into two new folders, compiled once with pdflatex, bibtex and pdflatex twice, and once with pdflatex alone and the `main.bbl` of the zip. Output: 19 pages each, and the text of both equals the text of the PDF (`cmp` of the text extractions)
- PASS fresh clones. Command: both repositories cloned into a new folder, `scripts/restore_outputs.sh` and `scripts/check_paper.sh out/report results.json` in the private clone. Output: paper checks PASS with 19 pages and 147 claims, and the text of the PDF built there equals the text of the PDF for submission. The public clone is at `d75abed` and holds no manuscript
- PASS CI. Command: the runs of both repositories read from the GitHub API. Output: success at `4c8c3f1` (private) and at `d75abed` (public)
- PASS release checks (rule 7.10). Command: sizes of the tracked files and of every blob of the history of branch main, a search of the whole history for credential patterns, and the licence files, in both repositories. Output: no tracked file over 5 MB (largest 382,758 bytes in the private repository and 3,050,400 bytes in the public one), no credential pattern in 250 and 19 commits, `LICENSE` and `NOTICE` present in both
- PASS links of the public documents. Command: the eight addresses of the public Markdown and licence files opened in the owner's browser, because the workspace cannot reach these hosts. Output: seven resolve (the two framework repositories, the two licence pages, the DataCite record and both DOI addresses of Potyondy et al.). The DBLP record page answered with a check for automated visitors and was not read
- PASS anonymous view (rule 7.11). Command: the ten files that this round changed in the public copy fetched from raw.githubusercontent.com at `d75abed` without credentials, and seven private paths and the private repository fetched the same way. Output: 200 and the same bytes for all ten, 404 for the manuscript, the plan, the development log, the scope and venue records, the change list, the script that prepares the public copy and the private repository. The pages of the public repository and of `docs/findings.md` answer 200 to a request without credentials from the owner's browser
- PASS no affiliation left. Command: a search of the text and the raw bytes of the PDF, of all 68 files of the package and of the tracked files of both repositories for the former affiliation and the former e-mail address, and the author and committer address of every commit. Output: the PDF and the package name the city of the author in the author line and the place of study and one role in the biography, which the owner chose to keep, and nothing else. The former e-mail address is only on the before side of two change lists in the private repository. Every commit of both repositories carries the owner's personal address
- PASS the journal's submission checklist. Command: its 18 items read again from the live page (modified 2026-11-23) and each checked against the files. Output: every item that applies is met. No supplementary material, no video, no opposed reviewers, and no list of updates because it is a first submission
- OPEN the tag `v1.0` of the public copy. The workspace could not create it: the session's git proxy refused the push of a tag (HTTP 403) and the write through the GitHub API. It is to be set on `d75abed`, the public commit that matches these files, before the paper is submitted, because Section IX and the README name it
- Note on times: the entry above with the checks behind the changes of the round is headed 23:25. It was written at 23:21, as the commit that added it shows, so its heading is four minutes ahead. The checks it lists ran between 23:03 and 23:21

## 2026-12-02 23:53 GMT closing checks of the last round before submission: PASS

Checks made after the files were sent to the owner. Nothing in the paper, the code or the outputs changed after commit `dd6eaf1`.

- PASS the ORCID record. Command: the public record of the author's ORCID iD read in the owner's browser at 23:40. Output: public and filled, and the name on the record is spelled as the paper prints it
- PASS no affiliation left, repeated on the files as sent. Command: the search of the entry above run again at 23:52 on `Secure-by-Default-submission.pdf`, the unpacked zip and the tracked files of both repositories. Output: the same result. In the PDF and the package only the city in the author line and the two sentences of the biography. In the public copy only names of other people's repositories and one publisher name. Every commit of both repositories carries the personal address
- PASS CI. Command: the runs of both repositories read from the GitHub API. Output: success at `3a19724` (private) and at `96527ed` (public), the heads before this entry
- Note on the package: the entry above says that the zip holds 68 files at its top level. Exactly: the zip has no enclosing folder, 53 of its 68 files are at its top level (`main.tex`, `main.bbl` and `main.pdf` among them) and 15 are in the folders `sections` and `figures`
- OPEN, as above: the tag `v1.0` of the public copy on `d75abed`

## 2026-12-03 00:17 GMT the tag v1.0 of the public copy: PASS

The owner created the tag himself and wrote "tag created and pushed" at 00:13. It was the open point of the entries of 2026-12-02 23:29 and 23:53.

- PASS the tag exists and names the right commit. Command: `git ls-remote --tags https://github.com/can-yazicioglu/firmware-hardening-census-showcase` without credentials. Output: `refs/tags/v1.0` is the tag object `6dd6750` and `refs/tags/v1.0^{}` is `d75abed0d5207854692d54cebaad9d5c179f1f1c`, the public commit that matches the files for submission
- PASS the tag object. Command: `git cat-file -p v1.0` after fetching the tag. Output: an annotated tag made on 2026-12-03 at 00:10 GMT with the owner's name and personal address as tagger and the message "v1.0: the version of the artifact that the paper cites"
- PASS the public view by the tag name. Command: `README.md` and `docs/findings.md` fetched from raw.githubusercontent.com with `v1.0` in the address and without credentials. Output: 200 for both, and the same bytes as the files of `d75abed`
- Note: the branch main of the public copy is two commits ahead of the tag (`96527ed` and `52a8d59`). They add entries to this log and change no other file

## 2026-12-03 00:44 GMT completeness of the list of AI statements: PASS for the paper, the list is incomplete

The owner asked whether the list of AI statements made with `tools/ai_statements.py` shows every place that says something about the use of AI in this work.

- PASS the paper. Command: every printed line of `Secure-by-Default-submission.pdf` that holds an AI word, page by page, compared with Part 1 of the list. Output: every such line belongs to a passage of Part 1 (the ten closing lines, IV-H, the hand check, the catalog rating and disagreements, the Reliability paragraph, the Acknowledgment and the references 9 and 10). The only other hit is a company name in the biography
- NOTE places that the list does not show. Command: a session script that searched every tracked file and every commit message of both repositories, the tag, the 68 files of the zip, the PDF, the files prepared for the submission and the GitHub descriptions for AI words, and compared every hit with the list made at `6960669` and `07c8235`, then a reading of each. Output: entries of this log that name the AI systems or the Paperpal round (for example the entry of 2026-12-02 23:25), the fixed text of `tools/ai_statements.py`, five mentions of the independent review of 2026-11-30 that do not say that a Claude agent did it, one commit message and one line of the development log of the private repository, the records of the rounds in `paper/rewrite/`, the check notes of the two AI references, four comment lines of `main.tex` and the second line of the README.txt of the zip. Each agrees with the paper's Acknowledgment. The filters of the tool explain the gaps, and a change of the tool is left for a later chat
- PASS the suggested answer on AI use in the submission kit, corrected. It named the two Claude systems and not Paperpal Preflight, which the Acknowledgment declares. It now names all three, as the Acknowledgment does. The kit is not part of either repository


## 2026-12-04: contribution declaration correction

Contribution correction, 4 December 2026: earlier contribution descriptions in this record are superseded by the corrected [AI use statement](../README.md#ai-use-statement). The author states that he wrote the manuscript text independently, with Figure 1 generated by Claude, reviewed and corrected or rewrote parts of the AI-assisted code, wrote most tests, repeated and checked the analysis, personally applied the Paperpal fixes, and made all commits, chose the licence and created and populated the repositories. This correction concerns attribution only. The earlier text, recorded commands, outputs, counts and technical decisions are preserved as historical records, not current contribution declarations.
