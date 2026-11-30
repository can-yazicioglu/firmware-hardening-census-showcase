"""Pilot analysis. Counts explicit and effective security settings.

usage: pilot_analyze.py <esp|zephyr> <pilot_dir> <out_json>

PILOT ONLY. The sample is not random and these numbers are not results.
"""
import collections
import json
import os
import re
import statistics
import sys

if os.geteuid() == 0:
    sys.exit("refusing to run as root. Use scripts/as_census.sh")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # our own src dir
from kcfg import parse

KIND, D, OUTJ = sys.argv[1], sys.argv[2], sys.argv[3]
VER_RE = re.compile(r"\(ESP-IDF\)\s+v?(\d+)\.(\d+)")


def y(v, *names):
    return any(v.get(n) == "y" for n in names)


def pct(a, b):
    return f"{a}/{b} ({100 * a / b:.1f}%)" if b else "0/0"


def read_jsonl(path):
    with open(path) as fh:
        return [json.loads(line) for line in fh if line.strip()]


repos = read_jsonl(os.path.join(D, "repos.jsonl"))
meta = {}
mp = os.path.join(D, "meta.jsonl")
if os.path.exists(mp):
    meta = {m["repo"]: m for m in read_jsonl(mp)}
usable = [r for r in repos if r["ok"] and r["files"] and not r["is_framework_root"]]
res = {"kind": KIND, "pilot_warning": "non-random pilot sample, not results",
       "repos_sampled": len(repos), "repos_usable": len(usable),
       "framework_root_copies": sum(1 for r in repos if r.get("is_framework_root")),
       "cfg_files_seen": sum(r.get("n_cfg_all", 0) for r in repos),
       "cfg_files_in_vendored_trees": sum(r.get("n_cfg_vendored", 0) for r in repos)}
stars = [meta[r["repo"]]["stars"] for r in usable if r["repo"] in meta]
if stars:
    res["stars_median"] = statistics.median(stars)
    res["stars_ge10"] = sum(s >= 10 for s in stars)
    res["stars_ge100"] = sum(s >= 100 for s in stars)
    res["created_year"] = dict(sorted(collections.Counter(meta[r["repo"]]["created_at"][:4] for r in usable if r["repo"] in meta).items()))

if KIND == "esp":
    FEATURES = {
        "secure_boot": lambda v: y(v, "SECURE_BOOT", "SECURE_BOOT_ENABLED"),
        "flash_encryption": lambda v: y(v, "SECURE_FLASH_ENC_ENABLED", "FLASH_ENCRYPTION_ENABLED"),
        "flash_enc_release_mode": lambda v: y(v, "SECURE_FLASH_ENCRYPTION_MODE_RELEASE"),
        "flash_enc_dev_mode": lambda v: y(v, "SECURE_FLASH_ENCRYPTION_MODE_DEVELOPMENT"),
        "signed_apps_no_secure_boot": lambda v: y(v, "SECURE_SIGNED_APPS_NO_SECURE_BOOT"),
        "nvs_encryption": lambda v: y(v, "NVS_ENCRYPTION"),
        "stack_protector_any": lambda v: y(v, "COMPILER_STACK_CHECK_MODE_NORM", "COMPILER_STACK_CHECK_MODE_STRONG",
                                             "COMPILER_STACK_CHECK_MODE_ALL", "STACK_CHECK_NORM", "STACK_CHECK_STRONG", "STACK_CHECK_ALL"),
        "tls_insecure_unlocked": lambda v: y(v, "ESP_TLS_INSECURE"),
        "tls_skip_server_verify": lambda v: y(v, "ESP_TLS_SKIP_SERVER_CERT_VERIFY"),
        "ota_allow_http": lambda v: y(v, "ESP_HTTPS_OTA_ALLOW_HTTP", "OTA_ALLOW_HTTP"),
        "anti_rollback": lambda v: y(v, "BOOTLOADER_APP_ANTI_ROLLBACK", "APP_ANTI_ROLLBACK"),
        "ota_partition_layout": lambda v: y(v, "PARTITION_TABLE_TWO_OTA", "PARTITION_TABLE_TWO_OTA_LARGE"),
        "custom_partition_table": lambda v: y(v, "PARTITION_TABLE_CUSTOM"),
        "memprot_enabled": lambda v: y(v, "ESP_SYSTEM_MEMPROT_FEATURE"),
        "heap_poisoning_on": lambda v: y(v, "HEAP_POISONING_LIGHT", "HEAP_POISONING_COMPREHENSIVE"),
        "freertos_stack_overflow_check": lambda v: y(v, "FREERTOS_CHECK_STACKOVERFLOW_PTRVAL", "FREERTOS_CHECK_STACKOVERFLOW_CANARY"),
        "wifi_or_bt_used": lambda v: any(k.startswith(("ESP_WIFI_", "ESP32_WIFI_", "BT_ENABLED")) and val == "y" for k, val in v.items()),
    }
    PLACEHOLDER_PW = {"", "mypassword", "password", "myssid", "your_password", "yourpassword", "pass", "12345678",
                      "changeme", "your-password", "wifi_password", "espressif", "none", "xxxxxxxx", "esp32", "test", "n"}
    PW_KEY = re.compile(r"(WIFI|STA|AP|MQTT|BROKER).*(PASSWORD|PASSWD|PASS|PSK)$|^(PASSWORD|WIFI_PASS)$")
    full_by_repo, def_by_repo = collections.defaultdict(list), collections.defaultdict(list)
    versions, targets = collections.Counter(), collections.Counter()
    nonplaceholder_pw_repos, n_full_files, n_def_files = set(), 0, 0
    for r in usable:
        for f in r["files"]:
            vals, head = parse(os.path.join(D, "files", f["local"]))
            base = os.path.basename(f["path"])
            is_full = base == "sdkconfig" and len(vals) > 150
            if is_full:
                n_full_files += 1
                full_by_repo[r["repo"]].append(vals)
                m = VER_RE.search(head)
                versions[f"{m.group(1)}.{m.group(2)}" if m else "pre-4.x or unknown"] += 1
                targets[vals.get("IDF_TARGET", "unknown(old)")] += 1
            else:
                n_def_files += 1
                def_by_repo[r["repo"]].append(vals)
            # count only. Values are never printed or stored.
            if any(PW_KEY.search(k) and str(val).lower() not in PLACEHOLDER_PW and len(str(val)) >= 8 for k, val in vals.items()):
                nonplaceholder_pw_repos.add(r["repo"])
    res.update({"files_full_sdkconfig": n_full_files, "files_defaults_or_partial": n_def_files,
                "repos_with_full_sdkconfig": len(full_by_repo), "repos_with_only_defaults": len(set(def_by_repo) - set(full_by_repo)),
                "idf_version_of_full_files": dict(versions.most_common()), "idf_target_of_full_files": dict(targets.most_common(8)),
                "repos_with_nonplaceholder_credential_like_value": len(nonplaceholder_pw_repos)})
    nf = len(full_by_repo)
    res["effective_repo_level_any_project"] = {k: pct(sum(any(fn(v) for v in vs) for vs in full_by_repo.values()), nf) for k, fn in FEATURES.items()}
    # conditional view: among repos that ship an OTA partition layout, how many have secure boot or signed apps
    ota = [vs for vs in full_by_repo.values() if any(FEATURES["ota_partition_layout"](v) for v in vs)]
    res["among_ota_repos"] = {
        "n": len(ota),
        "secure_boot": pct(sum(any(FEATURES["secure_boot"](v) for v in vs) for vs in ota), len(ota)),
        "signed_apps_or_secure_boot": pct(
            sum(any(FEATURES["secure_boot"](v) or FEATURES["signed_apps_no_secure_boot"](v) for v in vs) for vs in ota), len(ota)),
        "flash_encryption": pct(sum(any(FEATURES["flash_encryption"](v) for v in vs) for vs in ota), len(ota)),
        "anti_rollback": pct(sum(any(FEATURES["anti_rollback"](v) for v in vs) for vs in ota), len(ota)),
    }
    nd = len(def_by_repo)
    res["explicit_in_defaults_repo_level"] = {k: pct(sum(any(fn(v) for v in vs) for vs in def_by_repo.values()), nd)
                                               for k, fn in FEATURES.items() if k != "wifi_or_bt_used"}
else:
    hardened = {}
    hp = sys.argv[4] if len(sys.argv) > 4 else None
    if hp:
        with open(hp) as fh:
            hardened_lines = fh.read().splitlines()
        for raw_line in hardened_lines:
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue
            parts = re.split(r"[,=]", line)
            if len(parts) == 2:
                hardened[parts[0]] = parts[1]
    FEATURES = {
        "stack_canaries": lambda v: y(v, "STACK_CANARIES", "STACK_CANARIES_STRONG", "STACK_CANARIES_ALL", "STACK_CANARIES_EXPLICIT"),
        "hw_stack_protection_on": lambda v: y(v, "HW_STACK_PROTECTION"),
        "hw_stack_protection_explicit_off": lambda v: v.get("HW_STACK_PROTECTION") == "n",
        "userspace": lambda v: y(v, "USERSPACE"),
        "stack_sentinel": lambda v: y(v, "STACK_SENTINEL"),
        "mcuboot": lambda v: y(v, "BOOTLOADER_MCUBOOT"),
        "mcuboot_key_file_set": lambda v: bool(v.get("MCUBOOT_SIGNATURE_KEY_FILE") or v.get("BOOT_SIGNATURE_KEY_FILE")),
        "tfm": lambda v: y(v, "BUILD_WITH_TFM"),
        "test_random_generator": lambda v: y(v, "TEST_RANDOM_GENERATOR"),
        "shell": lambda v: y(v, "SHELL"),
        "log": lambda v: y(v, "LOG"),
        "assert": lambda v: y(v, "ASSERT"),
        "debug": lambda v: y(v, "DEBUG", "DEBUG_OPTIMIZATIONS"),
        "bt": lambda v: y(v, "BT"),
        "bt_smp": lambda v: y(v, "BT_SMP"),
        "bt_smp_sc_only": lambda v: y(v, "BT_SMP_SC_ONLY"),
        "bt_debug_or_fixed_keys": lambda v: y(v, "BT_USE_DEBUG_KEYS", "BT_FIXED_PASSKEY", "BT_STORE_DEBUG_KEYS"),
        "networking": lambda v: y(v, "NETWORKING"),
        "tls_sockets": lambda v: y(v, "NET_SOCKETS_SOCKOPT_TLS", "MBEDTLS", "NRF_SECURITY"),
        "ncs_symbols": lambda v: any(k.startswith(("NRF_", "NCS_", "LTE_", "NRFX_")) for k in v),
    }
    by_repo = collections.defaultdict(list)
    n_files, dev = 0, []
    for r in usable:
        for f in r["files"]:
            vals, _ = parse(os.path.join(D, "files", f["local"]))
            n_files += 1
            by_repo[r["repo"]].append(vals)
            if hardened:
                dev.append(sum(1 for k, rec in hardened.items() if k in vals and vals[k] != rec))
    n = len(by_repo)
    res.update({"prj_conf_files": n_files, "repos": n})
    res["explicit_repo_level_any_app"] = {k: pct(sum(any(fn(v) for v in vs) for vs in by_repo.values()), n) for k, fn in FEATURES.items()}
    bt = [vs for vs in by_repo.values() if any(FEATURES["bt"](v) for v in vs)]
    res["among_bt_repos"] = {"n": len(bt), "bt_smp": pct(sum(any(FEATURES["bt_smp"](v) for v in vs) for vs in bt), len(bt)),
                             "sc_only": pct(sum(any(FEATURES["bt_smp_sc_only"](v) for v in vs) for vs in bt), len(bt))}
    mcu = [vs for vs in by_repo.values() if any(FEATURES["mcuboot"](v) for v in vs)]
    res["among_mcuboot_repos"] = {
        "n": len(mcu),
        "key_file_set_in_prj_conf": pct(sum(any(FEATURES["mcuboot_key_file_set"](v) for v in vs) for vs in mcu), len(mcu))}
    if dev:
        res["hardened_csv_explicit_deviations_per_file"] = {
            "files_with_ge1": pct(sum(d > 0 for d in dev), len(dev)), "median": statistics.median(dev), "max": max(dev)}

with open(OUTJ, "w") as f:
    json.dump(res, f, indent=1)
print(json.dumps(res, indent=1))
