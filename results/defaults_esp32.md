| Item | Option | 2.0 | 2.1 | 3.0 | 3.1 | 3.2 | 3.3 | 4.0 | 4.1 | 4.2 | 4.3 | 4.4 | 5.0 | 5.1 | 5.2 | 5.3 | 5.4 | 5.5 | 6.0 | 6.1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| B1 | Hardware secure boot | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) |
| B2 | Signed application images without hardware secure boot |  |  |  | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) |
| B2a | Bootloader verifies the application signature |  |  |  | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| B2b | Application signature verified on update |  |  |  | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| B3 | Insecure secure boot options unlocked | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| B3a | JTAG left enabled with insecure secure boot or development mode flash encryption | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| B3b | ROM BASIC interpreter left available | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| B3c | Unused key digest slots not revoked |  |  |  |  |  |  |  |  |  |  | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| B3d | Further eFuse read protection left possible |  |  |  |  |  |  |  | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| B3e | Secure boot test mode | n/a | n/a | n/a | n/a | n/a |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| B3f | Aggressive key revocation |  |  |  |  |  |  |  |  |  | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| B3g | ECDSA secure boot forced on an affected chip |  |  |  |  |  |  |  |  |  |  |  |  |  | n/a | n/a | n/a | n/a | n/a | n/a |
| B3h | Write protection of the side channel strength eFuses skipped |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | n/a | n/a | n/a |
| B3i | Application partition length not aligned |  |  |  | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| B3j | Secure boot must already be enabled (test aid) |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | n/a |
| B4 | Anti-rollback of the application |  |  |  |  |  | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| B4b | Anti-rollback of the bootloader |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | n/a | n/a | n/a |
| B5 | Image validation skipped after deep sleep |  |  |  |  |  |  |  | off | off | off | off | off | off | off | off | off | off | off | off |
| B6 | Firmware update over plain HTTP allowed |  |  |  |  |  | off | off | off | off | off | off | off | off | off | off | off | off | off | off |
| B7 | Signed data partition images |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | n/a | n/a |
| B8a | Virtual eFuses (test only) |  |  |  |  |  | off | off | off | off | off | off | off | off | off | off | off | off | off | off |
| B8b | Emulated secure version eFuse (test only) |  |  |  |  |  | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| S1 | Flash encryption | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) |
| S2 | Flash encryption mode | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| S3a | UART bootloader encryption access left enabled | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| S3b | UART bootloader decryption access left enabled | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| S3c | UART bootloader flash cache access left enabled | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| S3e | Write protection of the cache disable eFuses skipped |  |  |  |  |  |  |  |  |  |  |  |  | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| S3f | PSRAM region exempt from encryption |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | n/a | n/a | n/a |
| S3g | Serial reflashing of plaintext firmware disabled (old releases) |  |  | n/a | n/a | n/a | n/a |  |  |  |  |  |  |  |  |  |  |  |  |  |
| S3h | Flash encryption must already be enabled (test aid) |  |  |  |  |  |  | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| S4 | NVS encryption |  |  |  | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| S5 | Application checks that flash encryption is on |  |  |  |  |  |  |  |  |  |  | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| D1 | UART ROM download mode |  |  |  |  |  | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| M1 | Compiler stack protector |  |  | none (!) | none (!) | none (!) | none (!) | none (!) | none (!) | none (!) | none (!) | none (!) | none (!) | none (!) | none (!) | none (!) | none (!) | none (!) | none (!) | none (!) |
| M2 | Memory protection (permission control or PMP) |  |  |  |  |  |  |  |  |  | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| M2b | Memory protection settings locked |  |  |  |  |  |  |  |  |  | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| M3 | IRAM and DRAM split protection with PMP |  |  |  |  |  |  |  |  |  |  |  | n/a | n/a | n/a | n/a | n/a | n/a |  |  |
| M6 | Reserved low power core memory made executable |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | n/a | n/a | n/a | n/a |
| N1 | Insecure TLS options unlocked |  |  |  |  |  |  |  |  |  | off | off | off | off | off | off | off | off | off | off |
| N2 | Server certificate verification skipped by default |  |  |  |  |  |  |  |  |  | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| N3a | Weak certificate verification allowed |  |  |  |  |  |  |  |  |  |  |  | off | off | off | off | off | off | off | off |
| N3b | Certificates with unsupported critical extensions accepted |  |  |  |  |  |  |  | n/a | n/a | n/a | n/a |  |  |  |  |  |  |  |  |
| N3c | wolfSSL small certificate verification |  |  |  |  |  |  |  | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |  |  |  |  |
| N3d | Deprecated root certificates kept in the bundle |  |  |  |  |  |  |  |  |  |  |  |  |  |  | off | off | off | off | off |
| N4 | Certificate expiry check | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) |
| N5a | DES and 3DES cipher enabled |  |  | off | off | off | off | off | off | off | off | off | off | off | off | off | off | off | off | off |
| N5b | RC4 cipher |  |  | disabled | disabled | disabled | disabled | disabled | disabled | disabled | disabled | disabled |  |  |  |  |  |  |  |  |
| N5c | SHA-1 enabled |  |  |  |  |  |  |  |  |  |  |  |  |  |  | on (!) | on (!) | on (!) | on (!) | on (!) |
| N5e | MD5 enabled |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | on (!) | on (!) |
| N6a | X.509 key usage check |  |  |  |  |  |  |  |  |  | on | on |  |  |  |  |  |  |  |  |
| N6b | X.509 extended key usage check |  |  |  |  |  |  |  |  |  | on | on |  |  |  |  |  |  |  |  |
| N7a | HTTP basic authentication support |  |  |  |  |  | off | off | off | off | off | off | off | off | off | off | off | off | off | off |
| N7b | HTTP digest authentication support |  |  |  |  |  |  |  |  |  |  | on (!) | off | off | off | off | off | off | off | off |
| N8 | Provisioning without security (protocomm security 0) |  |  |  |  |  |  |  |  |  |  |  | on (!) | on (!) | on (!) | on (!) | on (!) | on (!) | off | off |
| N9 | TLS renegotiation supported |  |  | on (!) | on (!) | on (!) | on (!) | on (!) | on (!) | on (!) | on (!) | on (!) | on (!) | on (!) | on (!) | on (!) | on (!) | on (!) | on (!) | on (!) |
| N10 | Deterministic ECDSA |  |  |  |  |  |  |  |  | on | on | on | on | on | on | on | on | on | on | on |
| N11 | TCP initial sequence number randomisation |  |  |  |  |  | default | default | default | default | default | default | default | default | default | default | default | default | default | default |
| L1 | Legacy authentication vendor event (BIAS protection) |  |  |  |  | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| L2 | Enhanced access address check in CONNECT_IND |  |  |  |  |  |  |  |  |  |  |  | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| L3 | Specification sample keys used (test only) |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | n/a |
| L4 | Pairing that weakens an existing bond rejected |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | n/a | n/a |  | n/a |
| L4b | Encryption required before pairing again with a bonded peer |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | n/a | n/a |  | n/a |
| L5 | Predefined debug key pair for pairing |  |  |  |  |  | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| H1 | DPA protection of crypto peripherals at startup |  |  |  |  |  |  |  |  |  |  |  |  | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| H2a | AES pseudo round function |  |  |  |  |  |  |  |  |  |  |  |  | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| H2b | XTS-AES pseudo round function for flash encryption |  |  |  |  |  |  |  |  |  |  |  |  | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| H3a | ECDSA sign masking countermeasure |  |  |  |  |  |  |  |  |  |  |  |  | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| H3b | ECDSA sign pseudo constant time countermeasure |  |  |  |  |  |  |  |  |  |  |  |  | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| H3c | ECC constant time point multiplication forced |  |  |  |  |  |  |  |  |  |  |  |  | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| H3d | Constant time prime generation |  |  |  |  |  |  |  |  |  |  |  |  |  | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) |
| I1 | Trusted execution environment (ESP-TEE) |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | n/a | n/a | n/a |
| I2 | TEE secure storage mode |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | n/a | n/a | n/a |
| I3 | TEE flash regions isolated over SPI1 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | n/a | n/a | n/a |
| T1 | Panic handler behaviour | print_reboot | print_reboot | print_reboot | print_reboot | print_reboot | print_reboot | print_reboot | print_reboot | print_reboot | print_reboot | print_reboot | print_reboot | print_reboot | print_reboot | print_reboot | print_reboot | print_reboot | print_reboot | print_reboot |
| T2 | GDB stub at run time |  |  |  |  |  |  |  |  |  |  | off | off | off | off | off | off | off | off | off |
| T3 | Core dump destination | none | none | none | none | none | none | none | none | none | none | none | none | none | none | none | none | none | none | none |
| T4 | Hardware stack guard |  |  |  |  |  |  |  |  |  |  |  |  |  | n/a | n/a | n/a | n/a | n/a | n/a |
| T5 | FreeRTOS stack overflow check | canary | canary | canary | canary | canary | canary | canary | canary | canary | canary | canary | canary | canary | canary | canary | canary | canary | canary | canary |
| T6 | Watchpoint at the end of the task stack | n/a | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) | off (!) |
| T7 | Application tracing module |  | off | off | off | off | off | off | off | off | off | off | off | off | off | off | off | off | off | off |
| T8 | Static passkey support for pairing |  |  |  |  |  |  |  |  |  |  |  |  |  | n/a | n/a | n/a | n/a | n/a | n/a |
