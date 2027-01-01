# Roadmap

The project milestones below describe gateway functionality. Firmware version numbers follow the upstream builds used in testing.

## Next release: support four-part firmware versions

The owner selected `MAJOR.MINOR.PATCH` (the three upstream numbers) plus an Olimex revision. For example, local changes to 1.6.17 would progress through 1.6.17.1, 1.6.17.2 and 1.6.17.3. Reset the revision for each new upstream version, e.g. 1.6.18.0 then 1.6.18.1.

- [ ] Ship support through a three-part bridge version that existing 1.6.17 clients accept. Keep a documented upgrade path available for devices that miss the bridge. Do not serve four-part offers to incompatible clients.
- [ ] Accept legacy versions as revision zero, compare all four numbers numerically and retain Development channel rules. Review OTA parsing, display, changelog selection, workflow and package validation. Keep signer and board checks unchanged.
- [ ] Test upgrade from 1.6.17, same-base revisions including 9 to 10, upstream rollover, rejection of malformed versions and rollback. Record the supported migration path before switching the feed.

## Completed on the bench

Reference and board builds, PoE cold start, local signed OTA, return from a diagnostic build and selection of both [OTA channels](OTA.md). See [test status](STATUS.md).

## Before a stable single-vehicle release (1.0)

- [ ] Add **HTTPS for the local web interface and API**, including administration, pairing and local OTA. Evaluate TLS on the ESP32 versus an authenticated reverse proxy with direct access blocked. Plan certificate provisioning, trust and renewal. Test invalid certificates, HTTP bypasses, client compatibility and memory under simultaneous Ethernet and BLE traffic.
- [ ] Add password-protected administration. Keep unauthenticated access limited to approved cached telemetry.
- [ ] Test Secure Boot, flash encryption, key protection and USB recovery on a spare board.
- [ ] Verify paired BLE traffic, charging updates through completion, sleep behavior and link recovery. Investigate link drops during normal operation.
- [ ] Test signed network delivery, interrupted updates and automatic rollback. Keep local signed upload available offline.

See [requirements](REQUIREMENTS.md) and [acceptance tests](FEASIBILITY.md).

## Multiple vehicles (1.1)

Evaluate sequential BLE scheduling after 1.0 is stable. See the [multi-vehicle reference](https://github.com/darek-margas/esphome-tesla-ble-multi).
