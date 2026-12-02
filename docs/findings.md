# Findings reported upstream

One defect in a framework tool was found during this study. It was reported to the project that maintains the tool before it was written down here.

## Zephyr: the hardening tool skips one line of its table (releases 3.4.0 to 4.4.2)

What: in Zephyr releases v3.4.0 to v4.4.2, the file `scripts/kconfig/hardened.csv` holds the line `DEBUG_COREDUMP=n`, with an equals sign instead of a comma. `scripts/kconfig/hardenconfig.py` keeps only rows with more than one field, so the hardening report (`west build -t hardenconfig`) never checks `CONFIG_DEBUG_COREDUMP` in these releases. Release v4.5.0 replaced the table with `hardening.yaml` files and is not affected.

How it was found: the Zephyr reference tool of this study (`tools/zephyr_reference.py`) reads the table of every scanned release and records each line that the table's own reader skips (field `csv_lines_skipped_by_reader` of `catalogue/zephyr.json`). The line is in all nine scanned release tags from v3.4.0 to v4.4.2 and in none before. This was found by reading the source. The hardening tool itself was not run.

Impact: low. A check at build time misses one recommendation. No device is less secure because of it.

Timeline: reported to the Zephyr project through its address for security reports on 30 November 2026. The project confirmed the defect on 1 December 2026 and does not treat it as a security issue, because the tool only reports at build time. On 2 December 2026 the line was still present on the branches `v3.7-branch` and `v4.4-branch`.

Effect on the study: none. The Zephyr results use the hardening database of release 4.5.
