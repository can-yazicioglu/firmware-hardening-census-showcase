"""Selftest with planted ground truth.

Deliberate fault injection for the measurement pipeline. A synthetic
configuration with known settings must be read back exactly. A second,
deliberately wrong expectation must be detected as wrong, which proves the
check can fail. Exit code 0 only when both parts behave as intended.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
from kcfg import parse_text

PLANTED = (
    "#\r\n"
    "# Automatically generated file. DO NOT EDIT.\r\n"
    "# Espressif IoT Development Framework (ESP-IDF) 5.3.1 Project Configuration\r\n"
    "#\r\n"
    "CONFIG_SECURE_BOOT=y\r\n"
    "# CONFIG_SECURE_FLASH_ENC_ENABLED is not set\n"
    "  CONFIG_ESP_TLS_INSECURE = y  \n"
    'CONFIG_PARTITION_TABLE_CUSTOM_FILENAME="partitions.csv"\n'
    "CONFIG_FREERTOS_HZ=100\n"
    "CONFIG_NVS_ENCRYPTION=y\n"
    "CONFIG_NVS_ENCRYPTION=n\n"          # the last assignment wins
    "#CONFIG_COMMENTED_OUT=y\n"          # a commented assignment is not a setting
    "# CONFIG_BT_ENABLED is not set # trailing text makes this a plain comment\n"
    "CONFIG_EMPTY_STRING=\"\"\n"
)
TRUTH = {
    "SECURE_BOOT": "y",
    "SECURE_FLASH_ENC_ENABLED": "n",
    "ESP_TLS_INSECURE": "y",
    "PARTITION_TABLE_CUSTOM_FILENAME": "partitions.csv",
    "FREERTOS_HZ": "100",
    "NVS_ENCRYPTION": "n",
    "EMPTY_STRING": "",
}


def matches(expected):
    vals, head = parse_text(PLANTED)
    return vals == expected and "(ESP-IDF) 5.3.1" in head


def main():
    ok_positive = matches(TRUTH)
    wrong = dict(TRUTH, SECURE_BOOT="n")       # planted fault in the expectation
    ok_negative = not matches(wrong)
    print(f"planted settings read back exactly: {'PASS' if ok_positive else 'FAIL'}")
    print(f"negative test detects a wrong expectation: {'PASS' if ok_negative else 'FAIL'}")
    return 0 if (ok_positive and ok_negative) else 1


if __name__ == "__main__":
    sys.exit(main())
