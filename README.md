# Tesla BLE ESP32 Gateway för Olimex

En kortanpassning av [tesla-key-esp32](https://github.com/0Bu/tesla-key-esp32) som låter **Olimex ESP32-POE-ISO-EA-IND Rev.O** kommunicera med bilen via Bluetooth och med det lokala nätverket via Ethernet. En enda nätverkskabel ger både ström och nätverk via PoE.

**Experimentellt hobbyprojekt.** Här finns källkod i form av en patch, bygginstruktioner och testresultat. Det finns ännu ingen stabil firmwareutgåva för installation. Bidrag är välkomna i mån av tid. Projektet har ingen garanterad support eller uppdateringstakt.

## Vad fungerar?

| Funktion | Verifiering |
| --- | --- |
| Ethernet och PoE | Testkortet fick 100 Mbit/s full duplex och återkom efter kallstart utan USB. |
| Lokal uppdatering | En testsignerad Olimex-version uppdaterades från 1.5.0 till 1.6.16 över Ethernet. Kortet startade om med bibehållen nyckelidentitet. |
| Egen uppdateringskanal | [Koden](docs/OTA.md) pekar på detta repo. Ingen publik uppdatering finns ännu. Äldre kort kan fortfarande erbjuda originalprojektets firmware. |
| Fler kort och flera bilar | Omfattas inte av de redovisade kortproven. |

[Fullständig teststatus](docs/STATUS.md) · [Byggresultat och hårdvaruprov](docs/BUILD_ESP32.md)

## Så hänger delarna ihop

[Patchen](patches/olimex-rev-o.patch) aktiverar ESP32:s interna Ethernetstyrenhet och kortets LAN8710AI. Originalprojektet står för BLE och det lokala HTTP-API:t.

## Kontrollera patchen lokalt

Kör från rotkatalogen i en ny klon av det här repot. Du behöver Git, Python 3 och en C++-kompilator. Kommandona ändrar bara en lokal kopia av originalkoden och kommunicerar inte med något kort eller någon bil.

```sh
git clone https://github.com/0Bu/tesla-key-esp32.git upstream
git -C upstream checkout --detach 62500d3630760277e1189bfa479925e70b81193a
git -C upstream apply --check ../patches/olimex-rev-o.patch
git -C upstream apply ../patches/olimex-rev-o.patch
git -C upstream diff --check
(cd upstream && python3 test/test_eth_startup_cleanup.py)
```

[Byggflödet](.github/workflows/esp32-build.yml) visar hur referensversionen och Olimex-versionen byggs med ESP-IDF. Byggfilerna är osignerade. Läs [säkerhetsinformationen](SECURITY.md) innan du arbetar med hårdvara.

## Dokumentation

- [Krav](docs/REQUIREMENTS.md) och [versionsplan](docs/ROADMAP.md)
- [Förstudie](docs/FEASIBILITY.md) och [tekniska beslut](docs/DECISIONS.md)
- [Bidra till projektet](CONTRIBUTING.md) och [källor och licenser](docs/SOURCES.md)

## Licens

Projektets egna bidrag omfattas av [GNU Affero General Public License, version 3](LICENSE) (AGPL-3.0). Se [källor och licenser](docs/SOURCES.md) för originalprojektet och tredjepartskomponenter.
