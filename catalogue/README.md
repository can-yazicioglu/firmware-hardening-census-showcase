# Option catalogue

The catalogue is the list of build time configuration options that the study measures. It was fixed before any collected project file was analysed. This file states how it was built, so that another person can repeat or challenge every step.

## Files

- `esp-idf.json` is the ESP-IDF catalogue. One entry per item.
- `esp-idf.candidates.tsv` records the decision for every keyword candidate.
- `esp-idf.summary.json` holds the counts of the derivation. No count is typed by hand in any document.
- `zephyr.json` is the Zephyr reference list.
- `second-rater-adjudication.tsv` adjudicates every disagreement between the catalogue and a blind second rater who classified a seeded sample of 80 candidates on 2026-11-30. Two rejected Bluetooth bonding options meet rule A and were missed. The catalogue was not changed, because the data had already been analysed.

## Sources

Only official text is used as evidence: the prompt and help text of a symbol in the Kconfig files of an official release, the security guide of an official release (`docs/en/security` in ESP-IDF, `doc/security` in Zephyr), and the Zephyr hardening database (`scripts/kconfig/hardened.csv`). The release lines that were scanned are listed in `esp-idf.summary.json`.

## Derivation for ESP-IDF

1. Scan. `tools/kconfig_scan.py` reads every Kconfig file of each release line and records each symbol with its prompt, help text, defaults and dependencies. Files under example, test and documentation directories are skipped.
2. Candidates. `tools/kconfig_candidates.py` keeps every symbol whose name, prompt or help text matches a wide keyword pattern in at least one release. The pattern only decides what a person must read. It never decides what is included.
3. Automatic exclusions. A candidate with no prompt in any release is hidden, so a project cannot set it directly. A candidate of integer, hex or string type is a parameter (a size, a level, an identifier or a path).
4. Reading. Every remaining candidate was read and included only if it meets one of the three rules below.
5. Checks. `tools/check_catalogue.py` proves for every item that each symbol exists in an official release, that the quoted evidence text is a literal part of the official prompt or help text, and that the official rename tables agree with the aliases.

## Inclusion rules (tier 1)

A symbol is included when it is a switch or a choice that a project can set and at least one rule holds.

- Rule A, stated security effect. The official text names an attack, an attacker, a vulnerability or a security risk that the setting prevents, mitigates or allows, or it says in so many words that the setting improves or weakens security.
- Rule B, marked insecure. The official text marks the setting as insecure, not secure, test only, debug only, not for production or not recommended, and the setting turns off, bypasses or emulates a security mechanism. A symbol also meets this rule when the framework itself files it under the menu of potentially insecure options, or when it can only be reached through an official switch whose prompt speaks of insecure options or security risks.
- Rule C, documented security feature. The security guide of an official release names the symbol as the switch, a mode, or a lock or bypass option of a platform security feature.

Not included under any rule:

- parameters of a feature, for example a key length, a key source, a signing scheme or a strength level
- switches that only make a protocol or an algorithm available and whose text describes the function only, for example HTTPS support or a pairing method
- settings whose official text gives a reliability, compatibility, size or speed reason only
- settings that are decided at run time by application code, for example the Wi-Fi authentication mode or the TLS settings of one connection

## Tier 2

Tier 2 holds debug access and stack guard options whose ESP-IDF text states no security effect, but which are the direct counterpart of an entry of the Zephyr hardening database. Each tier 2 item names the entry it mirrors. Entries of that database that only reduce diagnostic output or code size, such as logging, assertions and the boot banner, are not mirrored, because the ESP-IDF documentation does not present their counterparts as security settings. Tier 2 results are always reported apart from tier 1.

## Fields of an item

- `id`, `group`, `name`: label and topic.
- `tier`: 1 or 2. `rule`: the rule or rules that justify the item.
- `polarity`: `protection` (the safe state is on) or `weakening` (the safe state is off).
- `kind`: `bool` with `symbols`, or `choice` with `levels` and `secure_levels`. A bool item is on when any of its symbols is set to y. The symbols of one item are the names the same option had in different releases.
- `bool_alias`: an old switch that maps to a level of a choice.
- `derived_switch`: the switch has no prompt and follows from another setting, so it counts as applicable whenever it exists.
- `evidence`: the symbol and the literal official text that justifies the item.
- `given`: the item that must be on for this item to matter. It is a reading aid. The analysis decides applicability from the configuration tree itself.
- `mirrors`: for tier 2, the entry of the Zephyr hardening database.

## Zephyr reference list

Zephyr keeps its own hardening database, so nothing is chosen by hand for this framework. `tools/zephyr_reference.py` writes `zephyr.json` from the database of the newest scanned release (the `hardening.yaml` files, read by the project's `hardenconfig` tool). The database defines two profiles. The base profile is described by the project as the baseline for every production build. The strict profile adds the removal of debugging, tracing and observability features. The file also records, for every rule, the releases in which the symbol exists and the releases in which the older form of the database (`scripts/kconfig/hardened.csv`) listed it, and it lists the symbols that select the official `NOT_SECURE` marker.

The base profile plays the role of tier 1 and the strict only rules play the role of tier 2. The two frameworks are never compared item by item. They are compared on how far projects move away from the defaults that their framework ships.

## Limits

The candidates were classified in a single pass. A blind second rater (the owner) classified a seeded sample of 80 candidates on 2026-11-30 with a sheet that held the three inclusion rules but not the exclusions or the tier 2 rule above, so the agreement of that exercise mixes differences of rules with differences of judgement (`second-rater-adjudication.tsv`). The second rater classified inclusion only, not polarity or applicability. Two Bluetooth bonding options meet rule A and were missed. The catalogue stays as frozen, and `tools/explore_validation.py` bounds what adding them could change (2026-12-01). This file is the full rule book: the inclusion rules, the exclusions, the tier 2 rule, and the fields that set polarity and applicability. The rules were written to keep judgement small, and the full decision record is published so that each decision can be disputed. A weak or missing setting in a source tree is not proof of an exploitable device.
