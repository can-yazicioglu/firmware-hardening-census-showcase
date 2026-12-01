| Item | Option | Applicable projects | Owners | Safe state, % [95% interval] | Unweighted, % | Repositories with a safe project | Default is safe, % | Hardened, % | Weakened, % |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| B1 | Hardware secure boot | 83895 | 21828 | 0.1 [0.1, 0.1] | 0.14 | 86 of 29290 | 0.0 | 0.10 | 0.00 |
| B2 | Signed application images without hardware secure boot | 83030 | 21557 | 0.2 [0.2, 0.3] | 0.11 | 77 of 28845 | 0.0 | 0.22 | 0.00 |
| B2a | Bootloader verifies the application signature | 24 | 18 | 3 of 24 projects | n/a | n/a | n/a | n/a | n/a |
| B2b | Application signature verified on update | 91 | 74 | 99.2 (no interval, owners with the event 73 of 74: 98.6 [92.7, 100.0]) | 98.90 | 76 of 77 | 100.0 | 0.00 | 0.78 |
| B3 | Insecure secure boot options unlocked | 115 | 72 | 84.2 [71.0, 95.8] | 93.04 | 80 of 86 | 100.0 | 0.00 | 15.76 |
| B3a | JTAG left enabled with insecure secure boot or development mode flash encryption | 126 | 101 | 75.6 [58.2, 88.8] | 33.33 | 37 of 110 | 100.0 | 0.00 | 24.38 |
| B3b | ROM BASIC interpreter left available | 105 | 83 | 83.9 [63.4, 93.8] | 26.67 | 24 of 92 | 100.0 | 0.00 | 16.09 |
| B3c | Unused key digest slots not revoked | 4 | 4 | 2 of 4 projects | n/a | n/a | n/a | n/a | n/a |
| B3d | Further eFuse read protection left possible | 85 | 54 | 88.6 (no interval, owners with the event 52 of 54: 96.3 [87.3, 99.5]) | 97.65 | 62 of 64 | 100.0 | 0.00 | 11.45 |
| B3f | Aggressive key revocation | 40 | 23 | 0 of 40 projects | n/a | n/a | n/a | n/a | n/a |
| B3g | ECDSA secure boot forced on an affected chip | 1 | 1 | 1 of 1 projects | n/a | n/a | n/a | n/a | n/a |
| B3h | Write protection of the side channel strength eFuses skipped | 7 | 7 | 7 of 7 projects | n/a | n/a | n/a | n/a | n/a |
| B3i | Application partition length not aligned | 95 | 76 | 100.0 (no interval, owners with the event 76 of 76: 100.0 [95.3, 100.0]) | 100.00 | 79 of 79 | 100.0 | 0.00 | 0.00 |
| B3j | Secure boot must already be enabled (test aid) | 3 | 3 | 3 of 3 projects | n/a | n/a | n/a | n/a | n/a |
| B4 | Anti-rollback of the application | 2242 | 1642 | 1.1 [0.5, 1.8] | 0.94 | 20 of 1846 | 0.0 | 1.05 | 0.00 |
| B5 | Image validation skipped after deep sleep | 81446 | 21040 | 98.3 [98.1, 98.4] | 99.04 | 27589 of 28039 | 98.8 | 0.00 | 0.51 |
| B6 | Firmware update over plain HTTP allowed | 80945 | 20950 | 99.1 [99.0, 99.2] | 99.54 | 27687 of 27909 | 100.0 | 0.00 | 0.89 |
| B7 | Signed data partition images | 117 | 74 | 0.0 (no interval, owners with the event 0 of 74: 0.0 [0.0, 4.9]) | 0.00 | 0 of 86 | 0.0 | 0.00 | 0.00 |
| B8a | Virtual eFuses (test only) | 82426 | 21363 | 100.0 (no interval, owners with the event 21361 of 21363: 100.0 [100.0, 100.0]) | 99.92 | 28534 of 28540 | 100.0 | 0.00 | 0.04 |
| B8b | Emulated secure version eFuse (test only) | 21 | 17 | 19 of 21 projects | n/a | n/a | n/a | n/a | n/a |
| S1 | Flash encryption | 83937 | 21834 | 0.1 [0.1, 0.2] | 0.18 | 125 of 29307 | 0.0 | 0.12 | 0.00 |
| S2 | Flash encryption mode | 149 | 115 | 33.0 [18.7, 49.4] | 18.12 | 21 of 125 | 1.9 | 31.15 | 0.00 |
| S3a | UART bootloader encryption access left enabled | 121 | 98 | 0.0 (no interval, owners with the event 0 of 98: 0.0 [0.0, 3.7]) | 0.00 | 0 of 107 | 0.0 | 0.00 | 0.00 |
| S3b | UART bootloader decryption access left enabled | 102 | 82 | 83.3 [60.4, 93.7] | 24.51 | 23 of 91 | 100.0 | 0.00 | 16.71 |
| S3c | UART bootloader flash cache access left enabled | 118 | 95 | 79.8 [61.2, 92.8] | 33.05 | 34 of 104 | 100.0 | 0.00 | 20.20 |
| S3e | Write protection of the cache disable eFuses skipped | 109 | 88 | 5.2 (no interval, owners with the event 1 of 88: 1.1 [0.0, 6.2]) | 0.92 | 1 of 96 | 5.1 | 0.00 | 0.00 |
| S3f | PSRAM region exempt from encryption | 1606 | 569 | 100.0 (no interval, owners with the event 569 of 569: 100.0 [99.4, 100.0]) | 100.00 | 709 of 709 | 100.0 | 0.00 | 0.00 |
| S3h | Flash encryption must already be enabled (test aid) | 121 | 98 | 91.3 [80.0, 96.8] | 36.36 | 39 of 107 | 100.0 | 0.00 | 8.69 |
| S4 | NVS encryption | 18505 | 7350 | 0.7 [0.5, 0.9] | 1.05 | 143 of 9054 | 0.4 | 0.30 | 0.02 |
| S5 | Application checks that flash encryption is on | 144 | 112 | 98.0 (no interval, owners with the event 109 of 112: 97.3 [92.4, 99.4]) | 97.92 | 119 of 122 | 100.0 | 0.00 | 1.98 |
| D1 | UART ROM download mode | 107 | 71 | 25.6 [13.1, 40.8] | 30.84 | 19 of 81 | 31.9 | 0.00 | 7.56 |
| M1 | Compiler stack protector | 83534 | 21709 | 1.5 [1.3, 1.7] | 2.62 | 692 of 29095 | 0.0 | 1.53 | 0.00 |
| M2 | Memory protection (permission control or PMP) | 18225 | 7273 | 99.4 [99.2, 99.6] | 99.32 | 8888 of 8936 | 100.0 | 0.00 | 0.62 |
| M2b | Memory protection settings locked | 15207 | 6544 | 99.9 (no interval, owners with the event 6541 of 6544: 100.0 [99.9, 100.0]) | 99.95 | 7931 of 7937 | 100.0 | 0.00 | 0.09 |
| M3 | IRAM and DRAM split protection with PMP | 2989 | 1267 | 99.4 [99.0, 99.8] | 99.53 | 1498 of 1508 | 100.0 | 0.00 | 0.59 |
| M6 | Reserved low power core memory made executable | 4793 | 1710 | 100.0 (no interval, owners with the event 1710 of 1710: 100.0 [99.8, 100.0]) | 99.90 | 2096 of 2096 | 100.0 | 0.00 | 0.02 |
| N1 | Insecure TLS options unlocked | 78529 | 20222 | 98.7 [98.5, 98.8] | 98.55 | 26475 of 26790 | 100.0 | 0.00 | 1.35 |
| N2 | Server certificate verification skipped by default | 1138 | 427 | 4.4 [2.4, 6.7] | 2.11 | 19 of 482 | 100.0 | 0.00 | 95.57 |
| N3a | Weak certificate verification allowed | 64861 | 16517 | 100.0 (no interval, owners with the event 16516 of 16517: 100.0 [100.0, 100.0]) | 100.00 | 21401 of 21403 | 100.0 | 0.00 | 0.01 |
| N3b | Certificates with unsupported critical extensions accepted | 10 | 8 | 7 of 10 projects | n/a | n/a | n/a | n/a | n/a |
| N3c | wolfSSL small certificate verification | 1 | 1 | 0 of 1 projects | n/a | n/a | n/a | n/a | n/a |
| N3d | Deprecated root certificates kept in the bundle | 63928 | 16654 | 100.0 (no interval, owners with the event 16653 of 16654: 100.0 [100.0, 100.0]) | 99.99 | 21599 of 21601 | 100.0 | 0.00 | 0.01 |
| N4 | Certificate expiry check | 83861 | 21816 | 0.3 [0.2, 0.4] | 0.16 | 115 of 29261 | 0.0 | 0.29 | 0.00 |
| N5a | DES and 3DES cipher enabled | 83577 | 21736 | 99.9 [99.9, 100.0] | 99.96 | 29115 of 29133 | 100.0 | 0.00 | 0.07 |
| N5b | RC4 cipher | 8509 | 2989 | 100.0 (no interval, owners with the event 2989 of 2989: 100.0 [99.9, 100.0]) | 99.96 | 3900 of 3900 | 100.0 | 0.00 | 0.02 |
| N5c | SHA-1 enabled | 59658 | 15262 | 0.0 [0.0, 0.1] | 0.02 | 7 of 19666 | 0.0 | 0.03 | 0.00 |
| N5e | MD5 enabled | 33118 | 8446 | 0.0 (no interval, owners with the event 4 of 8446: 0.0 [0.0, 0.1]) | 0.02 | 5 of 10446 | 0.0 | 0.05 | 0.00 |
| N6a | X.509 key usage check | 4400 | 1504 | 100.0 (no interval, owners with the event 1504 of 1504: 100.0 [99.8, 100.0]) | 100.00 | 1835 of 1835 | 100.0 | 0.00 | 0.00 |
| N6b | X.509 extended key usage check | 4400 | 1504 | 100.0 (no interval, owners with the event 1504 of 1504: 100.0 [99.8, 100.0]) | 100.00 | 1835 of 1835 | 100.0 | 0.00 | 0.00 |
| N7a | HTTP basic authentication support | 80971 | 20968 | 99.6 [99.5, 99.7] | 99.76 | 27813 of 27910 | 100.0 | 0.00 | 0.39 |
| N7b | HTTP digest authentication support | 77587 | 19909 | 93.9 [93.6, 94.3] | 94.62 | 24800 of 26305 | 94.8 | 0.24 | 0.99 |
| N8 | Provisioning without security (protocomm security 0) | 73592 | 18942 | 39.5 [38.5, 40.4] | 44.25 | 10153 of 24844 | 39.8 | 0.15 | 0.94 |
| N9 | TLS renegotiation supported | 83553 | 21727 | 1.0 [0.9, 1.2] | 0.45 | 355 of 29118 | 0.0 | 1.04 | 0.00 |
| N10 | Deterministic ECDSA | 80975 | 20847 | 99.9 [99.8, 99.9] | 99.94 | 27742 of 27766 | 100.0 | 0.00 | 0.10 |
| N11 | TCP initial sequence number randomisation | 80320 | 20777 | 100.0 (no interval, owners with the event 20773 of 20777: 100.0 [100.0, 100.0]) | 99.99 | 27612 of 27617 | 100.0 | 0.00 | 0.02 |
| L1 | Legacy authentication vendor event (BIAS protection) | 932 | 650 | 99.3 (no interval, owners with the event 646 of 650: 99.4 [98.4, 99.8]) | 99.57 | 705 of 709 | 100.0 | 0.00 | 0.73 |
| L2 | Enhanced access address check in CONNECT_IND | 5292 | 2788 | 0.1 (no interval, owners with the event 4 of 2788: 0.1 [0.0, 0.4]) | 0.08 | 4 of 3155 | 0.0 | 0.14 | 0.00 |
| L4 | Pairing that weakens an existing bond rejected | 2683 | 1278 | 100.0 (no interval, owners with the event 1278 of 1278: 100.0 [99.7, 100.0]) | 100.00 | 1422 of 1422 | 100.0 | 0.00 | 0.00 |
| L4b | Encryption required before pairing again with a bonded peer | 2115 | 1006 | 0.0 (no interval, owners with the event 0 of 1006: 0.0 [0.0, 0.4]) | 0.00 | 0 of 1125 | 0.0 | 0.00 | 0.00 |
| L5 | Predefined debug key pair for pairing | 4279 | 2251 | 100.0 (no interval, owners with the event 2251 of 2251: 100.0 [99.8, 100.0]) | 99.95 | 2529 of 2529 | 100.0 | 0.00 | 0.01 |
| H1 | DPA protection of crypto peripherals at startup | 2551 | 1243 | 100.0 (no interval, owners with the event 1243 of 1243: 100.0 [99.7, 100.0]) | 99.96 | 1433 of 1433 | 100.0 | 0.00 | 0.02 |
| H2a | AES pseudo round function | 3266 | 1045 | 0.0 (no interval, owners with the event 0 of 1045: 0.0 [0.0, 0.4]) | 0.00 | 0 of 1302 | 0.0 | 0.00 | 0.00 |
| H2b | XTS-AES pseudo round function for flash encryption | 9 | 8 | 6 of 9 projects | n/a | n/a | n/a | n/a | n/a |
| H3a | ECDSA sign masking countermeasure | 1744 | 859 | 0.0 (no interval, owners with the event 0 of 859: 0.0 [0.0, 0.4]) | 0.00 | 0 of 971 | 0.0 | 0.00 | 0.00 |
| H3c | ECC constant time point multiplication forced | 3188 | 1033 | 0.0 (no interval, owners with the event 0 of 1033: 0.0 [0.0, 0.4]) | 0.00 | 0 of 1290 | 0.0 | 0.00 | 0.00 |
| H3d | Constant time prime generation | 55056 | 13645 | 0.1 [0.1, 0.1] | 0.06 | 16 of 17346 | 0.0 | 0.09 | 0.00 |
| I1 | Trusted execution environment (ESP-TEE) | 1425 | 753 | 0.2 (no interval, owners with the event 2 of 753: 0.3 [0.0, 1.0]) | 0.14 | 2 of 849 | 0.0 | 0.24 | 0.00 |
| I2 | TEE secure storage mode | 2 | 2 | 0 of 2 projects | n/a | n/a | n/a | n/a | n/a |
| I3 | TEE flash regions isolated over SPI1 | 2 | 2 | 0 of 2 projects | n/a | n/a | n/a | n/a | n/a |
