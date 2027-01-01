# Roadmap

The project milestones below describe gateway functionality. Firmware version numbers follow the upstream builds used in testing.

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
