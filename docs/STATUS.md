# Test status — 2027-01-01

## Scope

The [bench record](BUILD_ESP32.md) covers ESP32-POE-ISO-EA-IND Rev.O, 4 MiB flash and ESP32-D0WD-V3 revision 3.1. Initial comparisons used 1.5.0. The latest local OTA test used **Olimex 1.6.16**.

- Ethernet acquired DHCP. HTTP responded during BLE scanning and after a PoE-only cold start.
- Local signed uploads reached `stable` from `pending_verify` with the same key identity. No vehicle was paired.
- Several builds report 1.6.16. Check the ELF hash and board profile. An upstream update offer does not establish Ethernet compatibility.

## Open work before the single-vehicle milestone

- Measure memory and link stability under concurrent Ethernet and paired BLE traffic. The initial board build exceeded the generic ESP32 size budget.
- Test local HTTPS, authentication, key protection, USB recovery, interrupted updates and rejection of incorrect boards and signatures. See [acceptance tests](FEASIBILITY.md).
- Test [network OTA](OTA.md) interruption and rollback on a spare board.

## Initial review — 2026-12-30

The patch applied cleanly to [upstream 1.6.16](https://github.com/0Bu/tesla-key-esp32/tree/62500d3630760277e1189bfa479925e70b81193a). Both Ethernet and portal tests in `test/test_eth_startup_cleanup.py` passed using host models of SDK behavior and time. This review involved no new hardware tests or board builds.

## Project OTA source — 2027-01-01

Host tests covered Release and Development selection, PR rejection and malformed manifests. Package tests used synthetic data, a temporary key, a mismatched channel and a corrupted file. Local upload and online update checks follow separate paths.

### Original project archive, run 7

The reference and Olimex builds used the same partition layout. Logs confirmed `CONFIG_TESLA_ETH_OLIMEX_REV_O=y` and `CONFIG_ETH_USE_ESP32_EMAC=y`.

| Check | Result |
| --- | --- |
| Unsigned reference | 1,638,400 bytes |
| Unsigned Olimex | 1,703,936 of 2,031,616 bytes per OTA slot |
| Unsigned Olimex SHA-256 | `9eadbe463696b458f3ee411ff39c6d18a936a5b94813561c12165c6de44bf8af` |
| Compiled endpoints | Both project channels included manifest and app URLs. The upstream OTA host was absent. |

This comparison build reports 1.6.16. Do not publish it as a new release. Signing changes size and checksum. See [migration and recovery](OTA.md).

### Spare Rev.O board

The signed run 7 app booted with 1.6.16, matching ELF and `stable`. DHCP, 100 Mbit/s full duplex and BLE scanning worked without pairing. Two Release checks used the project address with no observed upstream request. Both returned HTTP 404 while the repository was private and main lacked a manifest.

The link dropped briefly during startup and recovered after about two seconds. Repeat PoE-only cold starts and record warnings and their timing relative to Ethernet and BLE before deployment.

### Startup warnings

- **USB and crystal.** Esptool warned before first flash. The warning appeared on three of five connections at 115200 baud and none of three at 57600. The estimate varied with UART settings. The crystal was not measured independently. The link also dropped without the warning.
- **Ethernet.** Two serial logs showed a link-down event 6.000 s after first link and 1.470 s after `phy_init`. Link-up followed 2.000 s later. `ETH_DEFAULT_CONFIG` uses a [2,000 ms polling interval in ESP-IDF 6.1.1](https://github.com/espressif/esp-idf/blob/v6.1.1/components/esp_eth/include/esp_eth_driver.h). These are detection times.
- **Independent observation.** A switch port whose events coincided with board DHCP traffic reported three drops starting 4.59–4.64 s after initial link and lasting 1.69 s on the switch's monotonic clock. A physical interruption is likely. Radio initialization remains a hypothesis.

### Known startup issue — A/B test

AB10 delayed NimBLE by ten seconds on the diagnostic build only. Switch measurements below use time from first link to link loss.

| Sequence | Trial 1 | Trial 2 | Trial 3 | Drop duration |
| --- | ---: | ---: | ---: | ---: |
| Standard | 4.65 s | 4.63 s | 4.59 s | 1.69–1.70 s |
| AB10 | 14.64 s | 14.61 s | 14.62 s | 1.68–1.69 s |

All six links recovered automatically. The drop moved by 10.00 s on average. This test cannot distinguish NimBLE from later tasks or the [RMII clock on GPIO17](https://docs.espressif.com/projects/esp-idf/en/stable/esp32/api-reference/network/esp_eth.html). The short startup drop alone need not block source publication. Investigate failure to recover or drops in operation under [A1 and A3](FEASIBILITY.md).

### Local return from AB10

Before installation the spare board's network identity, 1.6.16-ab.10, full ELF hash and `stable` matched expectations. The signed app matched run 7 up to the signature block. Checks covered the archive SHA-256, board profile, both signatures and identical partition tables. Signed AB10 and USB recovery files were available locally.

Development uploaded only the application. Version 1.6.16 went from `pending_verify` to `stable` with ELF SHA-256 `408945000fecfc1f0a3ca648300ad902441636150c37af9c43b1b08982c09c7a`. Release was restored. This test did not use a network manifest.

Each of three additional USB resets was observed for at least 63 s. Each had a new boot ID, expected ELF, `stable`, Release, 100 Mbit/s full duplex and BLE scanning. All 30 web requests from 15 s after reset returned HTML and HTTP 200. Key fingerprint, identity, VIN field, pairing status, Wi-Fi status and exposed MQTT, TLS and syslog settings were unchanged. The board remained unpaired.

All three serial logs reported link loss 6.000 s after first link and recovery 2.000 s later. No further drops or spontaneous restarts were observed.

### New repository address — current project, run 2

[Run 2](https://github.com/Heddan76/Tesla-BLE-ESP32-Gateway/actions/runs/53135297692) at `5e6a71f` passed reference, Olimex and Ethernet checks. Internal EMAC and the Olimex profile were active. The partition table matched the installed one. Both channels had the new manifest and app paths. The old repository path was absent.

| Test build 1.6.16 | SHA-256 |
| --- | --- |
| Unsigned app, 1,703,936 bytes | `f00de6b9a8f8fe610be15034eb2cf606106dc2119772bd4655f1db1fa6d3719b` |
| Locally signed app, 1,708,032 bytes | `2034bdadeff166de1cabb6871b3df228508dbc6634e9573406c498a123b35b8a` |
| ELF in app and running device | `ca0fd5fa71d331dd4f6f468d7a5745ec3894dba00ac363941d97b1c0be6c38ce` |

Both the fallback and test app signatures passed verification before local Development OTA. Despite the unchanged version, the board booted with the new ELF. Verification went from `pending_verify` to `stable`, observed at 98 s. Ethernet reported 100 Mbit/s full duplex, BLE scanning was active and the web page responded. Key identity and checked settings persisted. The board remained unpaired.

Diagnostics showed the [new paths](OTA.md) in both channels with no other source observed. Both checks returned `could not reach update server`. Anonymous requests returned HTTP 404 for both manifests while the repository was private with no published packages. Release was restored. Endpoint selection is verified. Download and installation through a valid network manifest remain untested.

## Candidate based on upstream v1.6.17

The [pinned source](SOURCES.md) is now v1.6.17. The rebased patch applies cleanly and retains the same added and removed code lines. Earlier hardware results above are for 1.6.16 or earlier. Both reference and Olimex jobs passed in runs 4 and [5](https://github.com/Heddan76/Tesla-BLE-ESP32-Gateway/actions/runs/53146781449) at `5b226bb`. The two unsigned Olimex apps matched.

### Development network OTA on a paired Rev.O — 2027-01-01

The owner approved USB migration and a public Development test. The previous installation used a different signer. We saved the old signed app and checked its embedded signature. After checking the bootloader, partition table and device identity, we wrote the signed run 2 app to ota_0 and verified it before clearing the OTA selector. No NVS, partition table, bootloader or eFuse writes were requested. The first HTTP probe timed out during startup. The next confirmed the run 2 ELF and stable status.

The temporary unsigned artifact was removed after verification. All three [Development files](../ota/olimex-rev-o/dev/) downloaded anonymously and matched the staged files. The device offered the expected version, size and hashes. We accepted the offer over Ethernet. Relative to update start, download reached 98% at 49 s, the rebooted board reported pending_verify at 63 s and stable at 154 s.

| 1.6.17-dev.1 | SHA-256 |
| --- | --- |
| Unsigned | `2d0e72464049a9355136ca29faa03092de91689b48975fdbe9fd35f3f7661d57` |
| Signed, 1,708,032 bytes | `47cc86e191fb29b922ed09731a7a8158b3dc505fcbc1e90f531c01cf94ad1d97` |
| Offered and running ELF | `8951aa350a5cd98153d103a6f3c3f4b402c8de7837542434fe83008b5d242a5c` |

The web page responded, Ethernet reported 100 Mbit/s full duplex and BLE was connected. Pairing, vehicle identity, key fingerprint and creation and pairing timestamps matched. Release was selected again. The installed app remains a Development build. No Release package was published during that test. MQTT was unconfigured. Charging telemetry and long-term stability remain untested.

## Olimex firmware 1.6.17 - Release channel

The owner approved publication only. The Release workflow changed the version string from 1.6.17-dev.1 to 1.6.17 with the same upstream revision and patch. [Build 6](https://github.com/Heddan76/Tesla-BLE-ESP32-Gateway/actions/runs/53148524826) passed both jobs. We checked the artifact digest, build log, board profile, partition hash, OTA addresses and local RSA signature. The temporary unsigned artifact was removed.

| Identity | SHA-256 |
| --- | --- |
| Unsigned app | `1dcc0018017bad20a30be7d7f32505d969a414c6a7d36c7e313fa33614cc894e` |
| Signed OTA app (1,708,032 bytes) | `5f1194398d52a3fd33622821b55490624a546f295932ac0487c457c17fe53541` |
| ELF | `811ae6dc975778693603390520d29cea599f6f40e6f7db2691b1dc90b517954c` |

No device was updated during publication.

### Post-publication verification

The owner installed 1.6.17 from 1.6.17-dev.1 via the web UI. A subsequent read-only check on the same board confirmed the exact Release ELF above, idle OTA state, `stable` verification and Release selected. Ethernet reported 100 Mbit/s full duplex, the web page responded and BLE was connected. Vehicle identity, pairing and key fingerprint matched the pre-migration record. The installation itself was not timed. Charging telemetry and long-term stability remain open.
