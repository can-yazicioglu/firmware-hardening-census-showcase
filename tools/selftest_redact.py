"""Selftest for the redaction filter with planted values.

Planted secrets must never survive. Settings that the study measures must
survive unchanged. A negative test proves the check can fail.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
from redact import filter_config

PLANTED = b"""#
# Automatically generated file. DO NOT EDIT.
# Espressif IoT Development Framework (ESP-IDF) 5.3.1 Project Configuration
#
# my wifi is HomeNet and the password is hunter2hunter2
CONFIG_ESP_WIFI_SSID="HomeNet-5G"
CONFIG_ESP_WIFI_PASSWORD="hunter2hunter2"
CONFIG_EXAMPLE_WIFI_PASS="another-secret-9"
CONFIG_BROKER_URL="mqtts://alice:s3cr3tpw@broker.example.org:8883"
CONFIG_BLYNK_AUTH="Zx81kQpLm20aaBcDeFgHiJkL"
CONFIG_SOME_ODD_SETTING="A1b2C3d4E5f6G7h8I9j0K1l2M3"
CONFIG_SECURE_BOOT=y
# CONFIG_SECURE_FLASH_ENC_ENABLED is not set
CONFIG_ESP_WIFI_AUTH_WPA2_PSK=y
CONFIG_PARTITION_TABLE_CUSTOM_FILENAME="partitions_two_ota_custom.csv"
CONFIG_MCUBOOT_SIGNATURE_KEY_FILE="bootloader/mcuboot/root-rsa-2048.pem"
CONFIG_FREERTOS_HZ=100
random free text line with token=abcdef0123456789
"""
SECRETS = [b"HomeNet", b"hunter2", b"another-secret", b"s3cr3tpw", b"alice", b"Zx81kQpLm20", b"A1b2C3d4E5f6", b"abcdef0123456789"]
MUST_KEEP = [b"CONFIG_SECURE_BOOT=y", b"# CONFIG_SECURE_FLASH_ENC_ENABLED is not set", b"CONFIG_ESP_WIFI_AUTH_WPA2_PSK=y",
             b'CONFIG_PARTITION_TABLE_CUSTOM_FILENAME="partitions_two_ota_custom.csv"',
             b'CONFIG_MCUBOOT_SIGNATURE_KEY_FILE="bootloader/mcuboot/root-rsa-2048.pem"', b"CONFIG_FREERTOS_HZ=100", b"(ESP-IDF) 5.3.1",
             b'CONFIG_BROKER_URL="mqtts://broker.example.org:8883"']


def check(secrets):
    out, n_cfg, n_red = filter_config(PLANTED)
    leaked = [s for s in secrets if s in out]
    lost = [k for k in MUST_KEEP if k not in out]
    return (not leaked and not lost), leaked, lost, n_cfg, n_red


def main():
    ok, leaked, lost, n_cfg, n_red = check(SECRETS)
    print(f"no planted secret survives and every measured setting survives: {'PASS' if ok else 'FAIL'} "
          f"(config lines {n_cfg}, redacted {n_red}, leaked {leaked}, lost {lost})")
    neg_ok = not check([*SECRETS, b"CONFIG_FREERTOS_HZ"])[0]       # a value that is kept must be reported as a leak
    print(f"negative test detects a surviving value: {'PASS' if neg_ok else 'FAIL'}")
    return 0 if (ok and neg_ok) else 1


if __name__ == "__main__":
    sys.exit(main())
