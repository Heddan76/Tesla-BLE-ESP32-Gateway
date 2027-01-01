# Sources and licenses

The [Olimex patch](../patches/olimex-rev-o.patch) targets [0Bu/tesla-key-esp32 v1.6.17](https://github.com/0Bu/tesla-key-esp32/tree/949ba1322f7eb4742fd411f4e596d7711ebbc933). It changes Ethernet configuration and startup, adds `sdkconfig.olimex-rev-o` and selects the update source in `main/ota_update.cpp`, `main/olimex_ota.hpp` and `main/ota_coordinator.cpp`. The [workflow](../.github/workflows/esp32-build.yml) fetches upstream at build time.

Upstream includes the [GNU AGPL version 3](https://github.com/0Bu/tesla-key-esp32/blob/949ba1322f7eb4742fd411f4e596d7711ebbc933/LICENSE) and [third-party notices for the web installer](https://github.com/0Bu/tesla-key-esp32/blob/949ba1322f7eb4742fd411f4e596d7711ebbc933/docs/THIRD_PARTY.md). Preserve copyright notices and licenses. Check the components of each package before distribution.

Project contributions use [GNU AGPL version 3](../LICENSE). Third-party components retain their respective licenses. Provide the corresponding source revision, patch, build configuration, instructions, licenses and notices with each future firmware release.
