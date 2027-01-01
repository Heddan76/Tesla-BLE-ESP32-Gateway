#include "olimex_ota.hpp"
#include "logic/ota_changelog_range.hpp"
#include <cassert>
#include <iostream>

using tk::OtaChannel;

static bool accepts(const std::string& text) {
    auto* root = cJSON_Parse(text.c_str());
    tk::OtaManifestImage image{};
    bool ok = tk::inspect_ota_manifest(root).status == tk::OtaManifestInspectStatus::Valid &&
              tk::olimex::inspect(root, image);
    cJSON_Delete(root);
    return ok;
}

int main() {
    const std::string base = "https://raw.githubusercontent.com/Heddan76/Tesla-BLE-ESP32-Gateway/main/ota/olimex-rev-o/";
    for (auto ch : {OtaChannel::Release, OtaChannel::Dev}) {
        const auto* f = tk::olimex::feed(0, ch);
        const auto path = base + (ch == OtaChannel::Dev ? "dev/" : "release/");
        assert(f && path + "manifest.json" == f->manifest && path + "olimex-rev-o.bin" == f->image);
        assert(!tk::olimex::feed(42, ch));
        char notes[256]{};
        assert(tk::ota_manifest_sibling_url(f->manifest, "changelog.json", notes, sizeof(notes)));
        assert(path + "changelog.json" == notes);
    }
    assert(!tk::olimex::feed(0, static_cast<OtaChannel>(3)));
    assert(tk::is_ota_update_available("1.6.17", "1.6.16"));
    assert(!tk::is_ota_update_available("1.6.16", "1.6.16"));
    assert(!tk::is_ota_update_available("1.6.17-dev.1", "1.6.16"));
    assert(tk::is_ota_update_available("1.6.17-dev.1", "1.6.16", 0, OtaChannel::Dev));
    const std::string valid = R"({"board":"olimex-esp32-poe-iso-ea-ind-rev-o","version":"1.6.17","builds":[{"parts":[{"path":"olimex-rev-o.bin","offset":131072,"size":8192,"sha256":")"
        + std::string(64, 'a') + R"(","elf_sha256":")" + std::string(64, 'b') + R"("}]}]})";
    assert(accepts(valid));
    auto reject = [&](std::string key, std::string value) {
        auto changed = valid;
        changed.replace(valid.find(key), key.size(), value);
        assert(!accepts(changed));
    };
    reject("board", "missing");
    reject("rev-o", "rev-x");
    reject("version", R"(board":"other","version)");
    reject("olimex-rev-o.bin", "tesla-key-esp32.bin");
    reject("olimex-rev-o.bin", "https://example.invalid/olimex-rev-o.bin");
    reject("131072", "0");
    reject("elf_sha256", "no_elf");
    reject(std::string(64, 'b'), std::string(64, '0'));
    reject(std::string(64, 'a'), "bad");
    std::cout << "Olimex OTA channel and manifest checks passed\n";
}
