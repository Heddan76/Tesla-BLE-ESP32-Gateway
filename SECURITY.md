# Security

> [!WARNING]
> **Use an isolated test network.** The web interface and HTTP API have no login or transport encryption. Anyone who can reach the gateway can change settings, initiate firmware updates and, after pairing, send vehicle commands. Keep the gateway off the public internet.

The gateway can hold a digital vehicle key. Restrict network access to trusted clients. Host and Origin checks do not authenticate a user. A firmware signature verifies the image, not the person requesting installation. See the [upstream security model](https://github.com/0Bu/tesla-key-esp32/blob/949ba1322f7eb4742fd411f4e596d7711ebbc933/docs/SECURITY.md).

## Local access and updates

Local HTTPS and administrator authentication are [planned](docs/ROADMAP.md). Outbound HTTPS for update downloads does not secure incoming HTTP requests. Do not rely on flash encryption or hardware Secure Boot on the test boards.

Use a separate test board. Verify a recovery path, the trusted signer and the exact board revision before installation. Unsigned build artifacts are for development only. Older devices retain their compiled update source. Follow the [OTA guide](docs/OTA.md).

## Reporting a vulnerability

Use **Security → Report a vulnerability** if available. Otherwise, request a private contact channel without posting details publicly. Include board revision, firmware version, impact and minimal steps using synthetic data.

Never share vehicle keys, signing keys, VINs, credentials, network details, memory dumps or complete logs. This volunteer project cannot guarantee a response time.
