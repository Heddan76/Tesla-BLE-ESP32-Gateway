# Olimex Rev.O updates

**Firmware selects the source at build time.** Older installations may offer generic upstream ESP32 firmware. Do not install that image on Olimex.

## Channels

With `CONFIG_TESLA_ETH_OLIMEX_REV_O=y`, the same UI controls use HTTPS under `raw.githubusercontent.com/Heddan76/Tesla-BLE-ESP32-Gateway/main/`.

| Channel | Directory on main | Version |
| --- | --- | --- |
| Release | `ota/olimex-rev-o/release/` | `X.Y.Z` |
| Development | `ota/olimex-rev-o/dev/` | `X.Y.Z-dev.N` |

Each published directory needs `manifest.json`, `changelog.json` and a signed `olimex-rev-o.bin`. The client chooses file URLs and rejects PR previews, redirects and manifests with the wrong board, filename or ELF identity. Upstream file and signature checks remain in place. Board metadata cannot replace signature verification.

Downloads require anonymous access. A private repository or missing package causes a failed check without falling back to upstream. Never embed a GitHub token. Development accepts local signed uploads offline. Outbound HTTPS does not secure the local HTTP interface. See [security](../SECURITY.md).

## Manual test builds

Automatic builds compile both targets without uploading binaries. In **Actions → ESP32 reference and Olimex build → Run workflow**, leave the upload option unchecked unless you intend to share unsigned bench files with repository readers. If selected, the Olimex job retains its artifact for seven days. The files include the bootloader, partition table and initial OTA data. Only a verified, signed application belongs in a local OTA upload.

## Moving an existing board

Older builds may point to a previous repository name. Redirects are rejected. Use a locally signed upload in Development to migrate and compare ELF hashes even if the version number is unchanged.

1. Use a spare board on an isolated network. Save a working signed app and settings. Verify a local recovery path, board revision and partition table.
2. Build the [Olimex profile](../.github/workflows/esp32-build.yml). Confirm internal EMAC and the board profile. Assign a unique version to each release. The comparison builds report 1.6.16.
3. Sign locally with the key trusted by the device. Verify the signature and ELF identity against the reviewed build. Use direct local upload in Development. Installing a network offer is a separate operation.
4. After reboot, verify the running ELF, `stable` status, Ethernet, BLE, pairing and settings. Restore Release and check the logged URL even if no packages exist yet.
5. Before updating a working installation, run [A7 and A8](FEASIBILITY.md) including both channels, access denial, interruption and recovery. A missing file must never select another source.

## Staging a release

Use Python 3.10+ and Espressif's `espsecure` (tested with 5.1.0). Supply an already signed Olimex app from a verified build, an independently trusted public PEM key and short UTF-8 release notes. The output directory must be new and outside the repository.

```sh
python3 tools/prepare_ota.py release ../signed.bin ../trusted-public.pem ../notes.txt ../ota-review
```

The [tool](../tools/prepare_ota.py) verifies the signature, ESP32 header, version format, endpoints and size. It hashes the signed file with SHA-256. It does not sign or publish. Keep private keys outside Git. Use `dev` for Development.

Check provenance, board, source and licenses before distribution. Review all three files and commit them together in the correct directory on main. Verify anonymous HTTPS 200 responses without redirects and compare the download with the manifest. Abort on inconsistent cached versions. Restore channel files together if needed. Reverting Git does not restore installed firmware.

## Local tests

Run from the repository root after [applying the patch](../README.md). Supply a local cJSON source directory with both source and header for the first test. The second requires OpenSSL and espsecure. Both use local test data.

```sh
sh tests/check-ota.sh upstream ../cJSON
sh tests/check-package.sh
```

## Installing 1.6.17 from 1.6.17-dev.1

On a compatible Rev.O installation with the same trusted signer and this repository's endpoints, click the version to confirm **Release**. Use the download icon next to it, check the offered version and select **Install update**. Keep power and Ethernet connected through reboot. Check the version and compare the running ELF with the [manifest](../ota/olimex-rev-o/release/manifest.json). Wait for `verification` in `/ota/status` to become `stable`. Verify settings and pairing. A different signer requires a separate migration plan.
