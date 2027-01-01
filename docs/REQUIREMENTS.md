# Requirements

## 1.0 — one vehicle

These are targets. See [test status](STATUS.md) for what works today.

- Use the Olimex ESP32-POE-ISO-EA-IND with wired Ethernet and PoE.
- Support one Tesla. Expose locally cached state of charge (SoC), charging status and sample age through the upstream API without a cloud service. Track SoC on arrival, during charging and at completion.
- Preserve BLE pairing, automatic reconnection, cache and observation times. Never display stale values as fresh.
- Automatic telemetry must neither wake the car nor delay sleep. Read from an awake car only when sleep is unaffected. Cache reads must not initiate BLE requests.
- Retain the web interface for settings, pairing, connection status and diagnostics. Distinguish current and last-known status.
- Support signed OTA over Ethernet via project channels or local upload. Preserve settings and digital keys, show versions, handle interruptions and roll back automatically after failed startup. Reserve USB for initial installation and disaster recovery.
- Protect stored vehicle keys with flash encryption and Secure Boot. Verify both and USB recovery before stable use.
- Require the same password-protected administrator role for settings, pairing and signed updates, including direct API calls. Plan HTTPS for the local UI and API as detailed in the [roadmap](ROADMAP.md).
- Recover after network interruptions, vehicle absence and restarts. Measure real sleep behavior.

## 1.1 — multiple vehicles

Support multiple Teslas on one ESP32 with separate VINs, keys, caches, status and error handling. A missing vehicle must not block others. Evaluate sequential BLE and multiple VINs at one IP. Extend the existing UI.

## Optional

Statistics, charts, UI refinements, export/import and automatic version checks. Retain existing features when possible. New features require approval.
