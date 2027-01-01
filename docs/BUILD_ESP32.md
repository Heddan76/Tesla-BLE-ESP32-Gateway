# Reference builds and Olimex Rev.O tests

The initial comparison covers 1.5.0. For 1.6.16 see the [OTA test](#ota-from-150-to-1616-over-ethernet) and [current workflow](../.github/workflows/esp32-build.yml). The owner approved the reference build, Ethernet adaptation and stage 3 tests on a test board.

## Build inputs

The baseline used unmodified [upstream](https://github.com/0Bu/tesla-key-esp32/tree/b03b78047c1b934c876ea0e4d7ff642b480159aa) commit `b03b78047c1b934c876ea0e4d7ff642b480159aa`. The current patch targets 1.6.17. Measurements below describe earlier builds. The original workflow and logs are in the private project backup. Upstream includes source, AGPL v3 and third-party notices. Both builds used classic `esp32`, upstream's digest-pinned ESP-IDF v6.1.1 container and `scripts/idf-docker.sh`. GitHub Actions provided Linux and Docker for the Windows development environment.

## Board adaptation

The [Rev.O schematic](https://github.com/OLIMEX/ESP32-POE-ISO/blob/6717b292c36480a5406bec33404f86564caa254a/HARDWARE/ESP32-PoE-ISO-Rev.O/ESP32-PoE-ISO_Rev_O.kicad_sch) lists WROOM-32UE-N4 and U4 LAN8710AI for EA-IND. The profile uses internal EMAC and ESP-IDF's generic IEEE 802.3 PHY driver. PHY address 0 and active-high power follow the [Olimex WROOM reference](https://github.com/OLIMEX/ESP32-POE/blob/master/SOFTWARE/ESPHOME/esp32-poe-iso.yaml#L29-L46). GPIO12 stays low before power is enabled. GPIO17 supplies the PHY clock. See the [ESP-IDF example](https://github.com/espressif/esp-idf/blob/v6.1.1/examples/ethernet/basic/main/ethernet_example_main.c).

| Signal | GPIO |
| --- | ---: |
| PHY_PWR | 12 |
| 50 MHz REF_CLK output | 17 |
| MDIO / MDC | 18 / 23 |
| TXD0 / TXD1 / TX_EN | 19 / 22 / 21 |
| RXD0 / RXD1 / CRS_DV | 25 / 26 / 27 |

The [patch](../patches/olimex-rev-o.patch) adds an opt-in profile in `main/Kconfig.projbuild`, adds `sdkconfig.olimex-rev-o` and changes `main/net.cpp` for EMAC/PHY startup and cleanup. It reuses netif, DHCP, link events and Wi-Fi fallback. W5500 settings apply to ESP32-S3. The current patch also selects the [OTA source](OTA.md).

[Espressif](https://docs.espressif.com/projects/esp-idf/en/stable/esp32/api-reference/network/esp_eth.html) warns of instability when classic ESP32 outputs the RMII clock while Wi-Fi or Bluetooth is active. Rev.O WROOM uses GPIO17 for this signal. Check PoE startup, DHCP, link recovery and Ethernet under BLE load before deployment.

## Build results

Both builds passed with ESP-IDF 6.1.1. Logs confirmed the Olimex profile and ESP32 EMAC. The upstream host test for Ethernet and portal cleanup passed with the patch. Unsigned binary size includes padding. `idf.py size` reports static use. Runtime heap measurements require hardware.

| Metric (bytes) | Upstream esp32 | Olimex Rev.O | Difference |
| --- | ---: | ---: | ---: |
| App binary | 1,638,400 | 1,703,936 | +65,536 |
| Linked app before padding | 1,601,929 | 1,659,421 | +57,492 |
| Static DRAM | 71,224 | 71,616 | +392 |
| DRAM .data | 22,908 | 23,196 | +288 |
| DRAM .bss | 47,136 | 47,240 | +104 |
| Static IRAM | 116,287 | 118,535 | +2,248 |
| Space left in smallest app slot | 393,216 | 327,680 | −65,536 |

ESP-IDF accepted both sizes and layouts. Both partition tables had SHA-256 `521bd6bd48a9c47269fd713a319645f9d9147038d4243282677aef35f92ba05c`. The last slot ends at `0x400000`, matching the board's 4 MiB flash.

| Partition | Offset | Size |
| --- | ---: | ---: |
| nvs | `0x9000` | 24 KiB |
| otadata | `0xf000` | 8 KiB |
| phy_init | `0x11000` | 4 KiB |
| coredump | `0x12000` | 48 KiB |
| ota_0 | `0x20000` | 1,984 KiB |
| ota_1 | `0x210000` | 1,984 KiB |

The Olimex build left 320 KiB before signing, 52,964 bytes of static DRAM and 12,537 bytes of IRAM. App size, static DRAM and IRAM exceeded the [generic ESP32 budget](https://github.com/0Bu/tesla-key-esp32/blob/b03b78047c1b934c876ea0e4d7ff642b480159aa/scripts/firmware-size-baseline.json). Assess a separate board budget and measure the largest contiguous internal block during simultaneous network and BLE activity. Stages 1 and 2 ran on the build host without device access.

## Stage 3 — initial hardware tests

- USB checks identified the same board on COM4. The partition sector and bootloader header were blank.
- App and partition hashes matched stage 2. A dedicated RSA-3072 test key signed the app locally. Verification passed. Signed size was 1,708,032 bytes.
- Initial installation wrote the bootloader, partition table, otadata and app at the ESP-IDF manifest offsets. Esptool verified every region. ESP-IDF 6.1.1 booted `ota_0`. Secure Boot and flash encryption eFuse fields were off before and after installation.
- EMAC/PHY attached to the network interface. With no link before the deadline, startup entered the setup portal. The largest internal block before networking was 110,592 bytes. Link recovery, DHCP and heap under BLE load required a live link.

### Ethernet, PoE and USB

- Link came up around 3.1 s after reset and DHCP completed at 7.7 s. HTTP started and NimBLE synchronized. After a brief startup drop, the same address returned.
- Status showed 100 Mbit/s full duplex and BLE scanning. All 30 local HTTP version requests succeeded in about 30 s. Scanning ended during the test with no car connected. Minimum free heap since reset was 88,208 bytes. The largest free block was 86,016 bytes at both samples.
- Removing USB disconnected COM4. All five HTTP status checks passed at 100 Mbit/s full duplex. Uptime rose from 249 to 253 s, confirming continuous PoE operation.
- On a PoE-only cold start the board regained its previous address. All ten HTTP checks passed. Uptime rose from 22 to 32 s with the same link speed and duplex. BLE scanning was observed. Paired BLE traffic still needs testing.

### OTA from 1.5.0 to 1.6.16 over Ethernet

- The original board patch applied unchanged to upstream v1.6.16, commit `62500d3630760277e1189bfa479925e70b81193a`. Reference, Olimex and Ethernet host tests passed. The partition table matched the installed layout.
- The same test key signed the 1,708,032-byte app locally. Verification preceded direct Development upload over Ethernet. The board replied `installed; rebooting`.
- The board returned at its fixed address with `1.6.16-esp32`, a new boot ID and the expected ELF hash. Verification moved from `pending_verify` to `stable`. At 98 s the link was 100 Mbit/s full duplex and the largest free block was 86,016 bytes. Key fingerprint and identity state were unchanged. Release was restored. No vehicle was paired.
