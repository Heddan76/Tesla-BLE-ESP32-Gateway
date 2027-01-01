# Feasibility study

> Historical assessment dated 2026-12-10, with later USB observations and acceptance criteria. See [test status](STATUS.md) for the latest evidence. The owner approved stages 1 and 2. See [build records](BUILD_ESP32.md) for the reference and board changes.

**Recommendation.** Keep tesla-key-esp32 as the leading candidate. Version 1.0 needs a board profile, local telemetry with correct observation times and password protection for administration including OTA. Evaluate flash encryption and Secure Boot on a test board.

## Evidence and scope

- The source review used [0Bu/tesla-key-esp32 b03b78047c1b934c876ea0e4d7ff642b480159aa](https://github.com/0Bu/tesla-key-esp32/tree/b03b78047c1b934c876ea0e4d7ff642b480159aa). The [license](https://github.com/0Bu/tesla-key-esp32/blob/b03b78047c1b934c876ea0e4d7ff642b480159aa/LICENSE) is GNU AGPL v3. Preserve copyright, license and [third-party notices](https://github.com/0Bu/tesla-key-esp32/blob/b03b78047c1b934c876ea0e4d7ff642b480159aa/docs/THIRD_PARTY.md). Observe source availability requirements for distribution and network use of modified versions.
- The build uses CMake, Component Manager, [ESP-IDF 6.1.1 and a pinned container](https://github.com/0Bu/tesla-key-esp32/blob/b03b78047c1b934c876ea0e4d7ff642b480159aa/esp-idf-toolchain.txt), NimBLE and ESP-IDF cryptography. The [manifest](https://github.com/0Bu/tesla-key-esp32/blob/b03b78047c1b934c876ea0e4d7ff642b480159aa/main/idf_component.yml) and [ESP32 lockfile](https://github.com/0Bu/tesla-key-esp32/blob/b03b78047c1b934c876ea0e4d7ff642b480159aa/dependencies.lock.esp32) specify tesla-ble v6.4.0 at `67ec5c7ff8cf14664d76810d9f8e3fb4b499387a` with local patches, mDNS v1.13.1, cJSON 1.7.19&#126;2 and MQTT 1.1.0. Only S3 includes W5500.
- The upstream [ESP32 size budget](https://github.com/0Bu/tesla-key-esp32/blob/b03b78047c1b934c876ea0e4d7ff642b480159aa/scripts/firmware-size-baseline.json#L5-L13) limits the unsigned app to 1,638,400 bytes, static DRAM to 71,272 bytes and IRAM to 116,287 bytes.
- Software findings came from static source review. Board evidence came from manufacturer documents and USB inspection. See [subsequent build measurements](BUILD_ESP32.md).

## Olimex and Ethernet

### USB identification — 2026-12-17

The PCB marking identified Olimex ESP32-POE-ISO-EA-IND Rev.O (2026). Espressif esptool 5.7.0 ran `esptool --port COM4 --no-stub flash-id`. It reported ESP32-D0WD-V3 v3.1, a nominal 40 MHz crystal and 4 MiB flash (JEDEC ID `46:4016`, 3.3 V). It also read the MAC address. The board reset without erasing or writing flash.

Esptool could not measure PSRAM. The [Espressif datasheet](https://documentation.espressif.com/esp32-wroom-32e_esp32-wroom-32ue_datasheet_en.pdf) lists no PSRAM for WROOM-32UE-N4. The processor matches that variant. USB confirmed chip revision and flash capacity. Ethernet, PoE and BLE were outside that inspection.

### Board requirements

Olimex specifies a classic ESP32, WROOM-32UE with external antenna, industrial range −40 to +85 °C and isolated 100 Mbit/s Ethernet with 802.3af PoE. Expect the N4 module with 4 MiB flash, 520 KB SRAM and no PSRAM. Confirm both boards' markings, PCB revision, PHY, flash and chip revision on receipt. Upstream RSA OTA requires ESP32 ECO3/v3.0 or later per the [target configuration](https://github.com/0Bu/tesla-key-esp32/blob/b03b78047c1b934c876ea0e4d7ff642b480159aa/sdkconfig.defaults.esp32#L1-L23). See the [product page](https://www.olimex.com/Products/IoT/ESP32/ESP32-POE-ISO/open-source-hardware) and [module datasheet](https://documentation.espressif.com/esp32-wroom-32e_esp32-wroom-32ue_datasheet_en.pdf).

The WROOM reference uses internal EMAC, LAN8710A and a LAN87xx-compatible driver. MDC is GPIO23, MDIO GPIO18, PHY address 0, 50 MHz RMII clock output GPIO17 and PHY power GPIO12. TXD0/TXD1/TX_EN use GPIO19/22/21 and RXD0/RXD1/CRS_DV use GPIO25/26/27. GPIO12 is a strapping pin. Follow the delivered revision's power circuit. WROVER clock wiring differs. The test PCB was later confirmed as Rev.O.

[Rev.O schematic](https://github.com/OLIMEX/ESP32-POE-ISO/blob/master/HARDWARE/ESP32-PoE-ISO-Rev.O/ESP32-PoE-ISO_Rev_O.pdf) · [WROOM configuration](https://github.com/OLIMEX/ESP32-POE/blob/master/SOFTWARE/ESPHOME/esp32-poe-iso.yaml#L29-L46) · [Olimex ESP-IDF reference](https://github.com/OLIMEX/ESP32-POE/tree/master/SOFTWARE/ESP-IDF/ESP32_PoE_Ethernet_IDFv4.2) · [ESP-IDF Ethernet example](https://github.com/espressif/esp-idf/tree/v6.1.1/examples/ethernet/basic)

Upstream Ethernet targets S3 with an external SPI W5500. Classic ESP32 has a stub startup path. Add Olimex-specific EMAC/PHY initialization inside the existing transport. Reuse netif, DHCP, link events and HTTP. Test GPIO12 at cold start, RMII stability during BLE, DHCP after link loss and the largest free contiguous internal block during BLE and OTA.

[Kconfig](https://github.com/0Bu/tesla-key-esp32/blob/b03b78047c1b934c876ea0e4d7ff642b480159aa/main/Kconfig.projbuild#L132-L149) · [net_start_eth](https://github.com/0Bu/tesla-key-esp32/blob/b03b78047c1b934c876ea0e4d7ff642b480159aa/main/net.cpp#L903-L1035) · [ESP32 stub](https://github.com/0Bu/tesla-key-esp32/blob/b03b78047c1b934c876ea0e4d7ff642b480159aa/main/net.cpp#L1110-L1120) · [Ethernet-first startup](https://github.com/0Bu/tesla-key-esp32/blob/b03b78047c1b934c876ea0e4d7ff642b480159aa/main/main.cpp#L904-L933)

## Local status API

Verify that `GET /status?redact=1` reads the cache without waking the car. Compare `charge_age_s` and `charge_seq` during repeated requests, vehicle absence and return.

## Version 1.0 gap analysis

| Requirement | Existing behavior and proposed work | Tests |
| --- | --- | --- |
| Olimex, Ethernet, PoE | Configure and implement EMAC/PHY within the existing transport. Test on hardware. | A1 |
| One Model Y, local operation | Test pairing and local status with internet access disabled. | A2, A3, A7 |
| BLE pairing and reconnection | Retain [key handling](https://github.com/0Bu/tesla-key-esp32/blob/b03b78047c1b934c876ea0e4d7ff642b480159aa/main/vehicle_pairing.cpp#L580-L609), NVS and [reconnection](https://github.com/0Bu/tesla-key-esp32/blob/b03b78047c1b934c876ea0e4d7ff642b480159aa/main/vehicle_telemetry.cpp#L1849-L1881). Test on hardware. | A2, A5 |
| SoC cache, timestamps and stale data | Retain [cache](https://github.com/0Bu/tesla-key-esp32/blob/b03b78047c1b934c876ea0e4d7ff642b480159aa/main/vehicle_telemetry.cpp#L440-L448) and verify time fields. Cache and age update together. REST sanitizes unreachable vehicle values. The [UI status](https://github.com/0Bu/tesla-key-esp32/blob/b03b78047c1b934c876ea0e4d7ff642b480159aa/main/http_status.cpp#L175-L245) shows age and last known value separately. | A3, A5 |
| Sleep and passive reads | Background VCSEC monitors contact. Infotainment uses recent charging activity or command windows, a one-time refresh and brief follow-up. BLE disconnects when the window closes. NO_WAKE_SKIP skips explicitly sleeping vehicles. UNKNOWN/AWAKE can still cause traffic. Exclude the active foreground read `body_controller_state` from passive SoC checks. Change policy only after measuring a problem. [Background loop](https://github.com/0Bu/tesla-key-esp32/blob/b03b78047c1b934c876ea0e4d7ff642b480159aa/main/vehicle_telemetry.cpp#L1823-L1939) · [VCSEC endpoint](https://github.com/0Bu/tesla-key-esp32/blob/b03b78047c1b934c876ea0e4d7ff642b480159aa/main/http_api.cpp#L360-L388) | A3, A4 |
| Web UI, status, diagnostics and version | Retain [UI](https://github.com/0Bu/tesla-key-esp32/blob/b03b78047c1b934c876ea0e4d7ff642b480159aa/main/www/app.js#L150-L175), `charge_age_s`, sleep and last-known status, diagnostics and [version API](https://github.com/0Bu/tesla-key-esp32/blob/b03b78047c1b934c876ea0e4d7ff642b480159aa/main/http_api.cpp#L391-L399). Add authentication and test on hardware. | A2, A6, A7 |
| Ethernet OTA, persistence and rollback | Reuse signed local uploads and the partition layout. Verify configuration on hardware. [Upload](https://github.com/0Bu/tesla-key-esp32/blob/b03b78047c1b934c876ea0e4d7ff642b480159aa/main/http_ota.cpp#L168-L190) · [Writer](https://github.com/0Bu/tesla-key-esp32/blob/b03b78047c1b934c876ea0e4d7ff642b480159aa/main/ota_writer.cpp#L120-L191) · [Boot checks](https://github.com/0Bu/tesla-key-esp32/blob/b03b78047c1b934c876ea0e4d7ff642b480159aa/main/main.cpp#L336-L444) | A7, A8 |
| Administration, keys and updates | Port 80 lacks TLS and authentication. Host/Origin checks protect browsers. The NVS key is a secret blob without default physical flash protection. Evaluate device authentication or a protected ingress that blocks direct access. Include setup and OTA. Limit unauthenticated reads to approved telemetry. One administrator login covers settings and signed installation. [Security model](https://github.com/0Bu/tesla-key-esp32/blob/b03b78047c1b934c876ea0e4d7ff642b480159aa/docs/SECURITY.md#L7-L45) · [NVS contract](https://github.com/0Bu/tesla-key-esp32/blob/b03b78047c1b934c876ea0e4d7ff642b480159aa/main/logic/nvs_contract.hpp#L86-L105) | A6, A7 |
| Outages, absence and restart | Reuse [link handling](https://github.com/0Bu/tesla-key-esp32/blob/b03b78047c1b934c876ea0e4d7ff642b480159aa/main/net.cpp#L850-L897), BLE monitoring, [sleep windows](https://github.com/0Bu/tesla-key-esp32/blob/b03b78047c1b934c876ea0e4d7ff642b480159aa/main/vehicle_telemetry.cpp#L1840-L1881) and rollback. Verify recovery on hardware. | A1, A5, A8 |

OTA writes the inactive slot. `ota_0` starts at `0x20000` and `ota_1` at `0x210000`. Each spans `0x1f0000` bytes (1,984 KiB). NVS and the two OTA data sectors are separate. Application rollback requires backward-compatible settings and keys. Upstream verifies RSA-3072/PSS signatures and checks network, BLE and heap before accepting a boot. Test flash encryption, hardware Secure Boot and USB recovery together. The standard feed uses external HTTPS URLs. Development supports signed local uploads. Establish authorized access and signing procedures before 1.0.

[Partitions](https://github.com/0Bu/tesla-key-esp32/blob/b03b78047c1b934c876ea0e4d7ff642b480159aa/partitions.csv#L35-L41) · [Configuration](https://github.com/0Bu/tesla-key-esp32/blob/b03b78047c1b934c876ea0e4d7ff642b480159aa/sdkconfig.defaults#L17-L40) · [Signed OTA](https://github.com/0Bu/tesla-key-esp32/blob/b03b78047c1b934c876ea0e4d7ff642b480159aa/docs/SECURITY.md#L49-L65)

## Acceptance tests

1. **A1 — board and network.** Confirm markings and schematic on both boards. Build for `esp32`. Compare padded signed size with slot capacity and check upstream budgets, static RAM/IRAM, minimum contiguous internal heap and stack margin. Boot via PoE without Wi-Fi credentials. Verify DHCP and HTTP under BLE load. Disconnect Ethernet with independent power, reconnect and check lease and API. Separately power-cycle PoE. After cold start and OTA, confirm recovery from the [known startup drop](STATUS.md), functioning API and BLE, and `stable`. Monitor switch port and uptime in normal use and throughout A3. Investigate later drops or failed recovery.
2. **A2 — pairing and local use.** Pair a test vehicle. Check UI, version and diagnostics. Verify local status offline. Exercise valid and invalid VIN cases with anonymized evidence.
3. **A3 — sleep and polling.** Compare repeated parked intervals with the gateway off, on without polling, and on with regular status requests. Timestamp traffic and use independent observation that does not wake the vehicle. Reject automatic wakes or delayed sleep. Test missing, stale, duplicate and future timestamps plus HTTP 408/503. Accept only valid new observations as fresh. Check for automatic `wake_up` calls.
4. **A4 — automatic SoC.** Park and confirm a correct new observation without manual entry. Preserve its timestamp during sleep. Follow SoC through charging and completion.
5. **A5 — absence.** Leave range with Charging as the last state, return and repeat with a separate gateway restart. Old samples must remain stale. Confirm reconnection and new data without pairing again.
6. **A6 — access.** Verify that unauthenticated clients cannot change settings, pair, rotate keys, control the car or start OTA. Test direct and proxied access, administrator operations and permitted status reads. Check flash protection, key protection and sanitized diagnostics. For planned HTTPS, verify certificate trust and renewal, invalid certificate rejection and prevention of unprotected administrative access over HTTP.
7. **A7 — normal OTA.** Exercise both [project channels](OTA.md). Wrong boards, missing files and redirects must never select another source. Upload a correct signed app locally over Ethernet without internet. Reject wrong targets and signatures. Check version, settings, pairing and key identity. Follow startup checks until acceptance.
8. **A8 — interruption and rollback.** In separate tests interrupt networking and power during writing before slot selection. Verify the previous app boots. Use a purpose-built test image that fails startup checks. Confirm automatic rollback, correct version and access to settings and vehicle key.

## Version 1.1

The ESPHome reference schedules one classic ESP32 BLE connection at a time with round-robin selection, connection deadlines and stuck-link recovery. Maintain separate VIN, keys, cache and error budget per vehicle. Verify distinct identities and fairness when one car is absent. Keep 1.0 single-vehicle. [LinkScheduler, commit 037c8587](https://github.com/darek-margas/esphome-tesla-ble-multi/blob/037c8587ecddf6ccde0d88208e6538bfe9cf975b/components/tesla_ble_vehicle/link_scheduler.h)

## Remaining decisions

Use A1–A8 to confirm outstanding board details, automatic SoC, freshness and wake behavior. Select administration and direct-access protections, verify flash encryption, Secure Boot and USB recovery, and establish the OTA trust chain. Review the [decision log](DECISIONS.md) before implementation.

## Upgrade note — 2027-01-01

See the [v1.6.17 decision](DECISIONS.md). Verify the existing signer before planning an OTA migration. Test A7 with the actual Development offer and check that any configured MQTTS connection resumes after the update. A previous board's local upload result does not establish trust on another board.

### A7 partial result — 2027-01-01

[Development network installation](STATUS.md) passed on a paired board after USB signer migration. Release download, rejection cases, MQTTS resumption and A8 recovery still need separate tests.

The Release version comparison in upstream `main/logic/ota_contract.hpp` allows 1.6.17-dev.1 to move to 1.6.17. The owner subsequently completed the web UI upgrade. The running ELF and stable status matched the Release package. Negative tests and rollback remain open. The [Release build record](STATUS.md) distinguishes packaging checks from hardware results.
