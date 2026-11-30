| Item | Option | 6.1 |
| --- | --- | --- |
| B1 | Hardware secure boot | off (!) |
| B2 | Signed application images without hardware secure boot | off (!) |
| B2a | Bootloader verifies the application signature | n/a |
| B2b | Application signature verified on update | n/a |
| B3 | Insecure secure boot options unlocked | n/a |
| B3a | JTAG left enabled with insecure secure boot or development mode flash encryption | n/a |
| B3b | ROM BASIC interpreter left available | n/a |
| B3c | Unused key digest slots not revoked | n/a |
| B3d | Further eFuse read protection left possible | n/a |
| B3e | Secure boot test mode |  |
| B3f | Aggressive key revocation | n/a |
| B3g | ECDSA secure boot forced on an affected chip | n/a |
| B3h | Write protection of the side channel strength eFuses skipped | n/a |
| B3i | Application partition length not aligned | n/a |
| B3j | Secure boot must already be enabled (test aid) | n/a |
| B4 | Anti-rollback of the application | n/a |
| B4b | Anti-rollback of the bootloader | n/a |
| B5 | Image validation skipped after deep sleep | off |
| B6 | Firmware update over plain HTTP allowed | off |
| B7 | Signed data partition images | n/a |
| B8a | Virtual eFuses (test only) | off |
| B8b | Emulated secure version eFuse (test only) | n/a |
| S1 | Flash encryption | off (!) |
| S2 | Flash encryption mode | n/a |
| S3a | UART bootloader encryption access left enabled | n/a |
| S3b | UART bootloader decryption access left enabled | n/a |
| S3c | UART bootloader flash cache access left enabled | n/a |
| S3e | Write protection of the cache disable eFuses skipped | n/a |
| S3f | PSRAM region exempt from encryption | n/a |
| S3g | Serial reflashing of plaintext firmware disabled (old releases) |  |
| S3h | Flash encryption must already be enabled (test aid) | n/a |
| S4 | NVS encryption | off (!) |
| S5 | Application checks that flash encryption is on | n/a |
| D1 | UART ROM download mode | n/a |
| M1 | Compiler stack protector | none (!) |
| M2 | Memory protection (permission control or PMP) | on |
| M2b | Memory protection settings locked | n/a |
| M3 | IRAM and DRAM split protection with PMP |  |
| M6 | Reserved low power core memory made executable | off |
| N1 | Insecure TLS options unlocked | off |
| N2 | Server certificate verification skipped by default | n/a |
| N3a | Weak certificate verification allowed | off |
| N3b | Certificates with unsupported critical extensions accepted |  |
| N3c | wolfSSL small certificate verification |  |
| N3d | Deprecated root certificates kept in the bundle | off |
| N4 | Certificate expiry check | off (!) |
| N5a | DES and 3DES cipher enabled | off |
| N5b | RC4 cipher |  |
| N5c | SHA-1 enabled | on (!) |
| N5e | MD5 enabled | on (!) |
| N6a | X.509 key usage check |  |
| N6b | X.509 extended key usage check |  |
| N7a | HTTP basic authentication support | off |
| N7b | HTTP digest authentication support | off |
| N8 | Provisioning without security (protocomm security 0) | off |
| N9 | TLS renegotiation supported | on (!) |
| N10 | Deterministic ECDSA | on |
| N11 | TCP initial sequence number randomisation | default |
| L1 | Legacy authentication vendor event (BIAS protection) | n/a |
| L2 | Enhanced access address check in CONNECT_IND | n/a |
| L3 | Specification sample keys used (test only) | n/a |
| L4 | Pairing that weakens an existing bond rejected | n/a |
| L4b | Encryption required before pairing again with a bonded peer | n/a |
| L5 | Predefined debug key pair for pairing | n/a |
| H1 | DPA protection of crypto peripherals at startup | n/a |
| H2a | AES pseudo round function | off (!) |
| H2b | XTS-AES pseudo round function for flash encryption | n/a |
| H3a | ECDSA sign masking countermeasure | n/a |
| H3b | ECDSA sign pseudo constant time countermeasure | n/a |
| H3c | ECC constant time point multiplication forced | off (!) |
| H3d | Constant time prime generation | off (!) |
| I1 | Trusted execution environment (ESP-TEE) | n/a |
| I2 | TEE secure storage mode | n/a |
| I3 | TEE flash regions isolated over SPI1 | n/a |
| T1 | Panic handler behaviour | print_reboot |
| T2 | GDB stub at run time | off |
| T3 | Core dump destination | none |
| T4 | Hardware stack guard | on |
| T5 | FreeRTOS stack overflow check | canary |
| T6 | Watchpoint at the end of the task stack | off (!) |
| T7 | Application tracing module | off |
| T8 | Static passkey support for pairing | n/a |
