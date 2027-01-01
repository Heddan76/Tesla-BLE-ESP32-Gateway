# Tesla BLE ESP32 Gateway for Olimex

Connect a Tesla over Bluetooth Low Energy (BLE) to a wired network using an **Olimex ESP32-POE-ISO-EA-IND Rev.O**. One Ethernet cable supplies both data and power over Ethernet (PoE). The [board patch](patches/olimex-rev-o.patch) adds support for the ESP32 Ethernet controller and LAN8710AI PHY to [tesla-key-esp32](https://github.com/0Bu/tesla-key-esp32). Upstream provides the BLE client and local HTTP API.

> [!WARNING]
> **Use an isolated test network.** The web interface and HTTP API have no login or transport encryption. Anyone who can reach the gateway can change settings, initiate firmware updates and, after pairing, send vehicle commands. Keep the gateway off the public internet.

[**Olimex firmware 1.6.17**](https://github.com/Heddan76/Tesla-BLE-ESP32-Gateway/releases/tag/v1.6.17) is available on the Release channel. On a compatible installation that trusts this project's signer, select **Release**, click the download icon beside the version and confirm **1.6.17** before installing. The signed app is for OTA only. It cannot provision a blank board.

This hobby project remains experimental. Read the [security notes](SECURITY.md) before connecting hardware.

## Credits and acknowledgements

Thank you to [0Bu](https://github.com/0Bu) and everyone who contributes to [tesla-key-esp32](https://github.com/0Bu/tesla-key-esp32). Their work provides vehicle pairing, BLE communication, telemetry, the web interface and the OTA update system. This independent adaptation adds Ethernet support for the Olimex PoE board and selects board-specific update channels. See [NOTICE](NOTICE) and [sources and licenses](docs/SOURCES.md).

## What has been tested?

| Feature | Evidence and limits |
| --- | --- |
| Ethernet and PoE | DHCP and 100 Mbit/s full duplex, including a PoE-only cold start. A brief link drop during startup recovered automatically. |
| Local updates | Signed uploads over Ethernet worked, including a return from a diagnostic build. The gateway retained its key identity. |
| Project update channels | The spare board requested the correct Release and Development URLs. A paired board installed 1.6.17-dev.1 over Ethernet. The same board then updated to Release 1.6.17 through the web UI and retained its pairing. Older builds may point to a previous repository or offer generic upstream firmware. |
| Vehicle telemetry | A paired board retained its key and reconnected over BLE after Development OTA. State of charge through charging completion and vehicle sleep still need testing. |

See the [test record](docs/STATUS.md) and [build measurements](docs/BUILD_ESP32.md).

## Check the patch locally

From the root of a fresh clone, use Git, Python 3 and a C++ compiler. These commands work on a local copy of upstream without contacting a board or vehicle.

```sh
git clone https://github.com/0Bu/tesla-key-esp32.git upstream
git -C upstream checkout --detach 949ba1322f7eb4742fd411f4e596d7711ebbc933
git -C upstream apply --check ../patches/olimex-rev-o.patch
git -C upstream apply ../patches/olimex-rev-o.patch
git -C upstream diff --check
(cd upstream && python3 test/test_eth_startup_cleanup.py)
```

The [build workflow](.github/workflows/esp32-build.yml) compiles both targets using ESP-IDF. Automatic builds do not upload firmware. See [OTA and manual test builds](docs/OTA.md) for the opt-in upload and signing procedure.

## Project documents

- [Requirements](docs/REQUIREMENTS.md) and [roadmap](docs/ROADMAP.md)
- [Feasibility study](docs/FEASIBILITY.md) and [decisions](docs/DECISIONS.md)
- [How to contribute](CONTRIBUTING.md) and [sources and licenses](docs/SOURCES.md)

## License

Project contributions use the [GNU Affero General Public License, version 3](LICENSE) (AGPL-3.0). See [third-party notices](docs/SOURCES.md).
