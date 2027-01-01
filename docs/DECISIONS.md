# Decision log

GitHub connects the owner, ChatGPT for requirements and review, and Codex for analysis and implementation. Prefer upstream behavior. Each deviation needs an approved requirement for the current version. Version 1.0 targets one car, local telemetry without unnecessary wake-ups, PoE and Ethernet OTA with rollback. Multiple vehicles belong to 1.1.

## Recording a decision

Record the date, requirement, evidence, alternatives including no change, smallest proposed change, impact on upstream upgrades, tests and owner approval.

## Feasibility review — 2026-12-10

The [study](FEASIBILITY.md) selected tesla-key-esp32 as the leading candidate. Proposals below require approval unless explicitly adopted.

| Requirement | Approach and alternatives | Cost and evidence |
| --- | --- | --- |
| Ethernet and PoE | Add EMAC/RMII startup inside the existing Ethernet lifecycle. Wi-Fi alone misses the requirement. S3/W5500 needs another board. | Isolate board logic. Check pins, DHCP, BLE, heap and recovery in A1/A5. |
| Fresh SoC | Preserve observation time across cache reads. | Verify age and sleep in A2–A5. |
| Sleep | Start with upstream VCSEC and sleep windows. Change only a measured source of wake-ups or delayed sleep. | BLE changes complicate upgrades and require repeated vehicle tests in A3/A4. |
| Administration and keys | Compare on-device authentication with authenticated ingress and blocked direct access. Isolation alone does not meet the requirement. | Device authentication uses RAM and affects the portal. Ingress adds a service. Test key protection and recovery in A6/A7. |
| Local OTA | Retain signed upload and partition layout. Decide signer trust, access and recovery. The standard feed requires external access. | Configure signing first. Replacing OTA adds maintenance and requires new rollback tests. Run A7/A8. |

## Owner decisions — 2026-12-10

- Allow limited local cached telemetry without administrator login. Try configuration before changing code.
- Use one password-protected administrator role for settings, pairing and installing signed firmware. Verify image signatures.
- Protect the private vehicle key with flash encryption and Secure Boot. Test both and USB recovery before stable operation.

## Approved stages

Stages 1 and 2 covered the unchanged classic ESP32 reference and a Rev.O profile using internal MAC and the generic PHY driver. Recheck the pinned patch and both builds on each upstream update. The owner separately approved stage 3 hardware tests. See [build evidence](BUILD_ESP32.md).

## Project OTA source — 2027-01-01

In [1.6.16](https://github.com/0Bu/tesla-key-esp32/blob/62500d3630760277e1189bfa479925e70b81193a/main/ota_update.cpp), `perform_check` and `resolve_firmware_url` select sources by channel and PR. Changing Kconfig defaults alone leaves other routes open. The Olimex profile fixes the URLs, rejects redirects and retains signed local uploads. Other profiles follow upstream.

Direct GitHub downloads need public access. A local HTTPS repository is an alternative for private operation. Recheck URL selection, manifest validation and failure handling on each upgrade. See the [OTA guide](OTA.md).

## Publication preparation — 2027-01-01

The owner approved English documentation, explicit security warnings and manual opt-in for uploading unsigned build files. Automatic builds still compile both profiles. Local HTTPS is planned. The choice of TLS endpoint is open.

## Upstream v1.6.17 and attribution — 2027-01-01

Use [v1.6.17](https://github.com/0Bu/tesla-key-esp32/releases/tag/v1.6.17), the latest stable release at review time. Prefer it over unreleased main commits for a paired board. The Development candidate is 1.6.17-dev.1. Upstream changes include MQTT transport defaults, MQTTS memory handling during OTA and syslog reachability. Recheck MQTT settings, update admission and reconnection on each upgrade.

Rebase the existing six-file patch around the new MQTT include. Keep upstream's MQTTS pause and resume logic intact. Preserve UI credits, upstream license and notices. No new changes to BLE, vehicle commands, HTTP or key handling. For signed builds without an eFuse trust anchor, [the running image determines the OTA signer](https://github.com/0Bu/tesla-key-esp32/blob/62500d3630760277e1189bfa479925e70b81193a/docs/SECURITY.md#ota-self-update). Plan an app-only USB migration if that signing key is unavailable. Do not erase NVS.
