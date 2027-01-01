# Versionsplan

- **Genomfört på testkortet** – referensbygge, kortanpassning, PoE-kallstart och lokal testsignerad OTA. Se [teststatus](STATUS.md).
- **Mål för 1.0** – en bil, stabil Ethernet- och BLE-drift samt verifierat skydd och återställning enligt [kraven](REQUIREMENTS.md).
- **Mål för 1.1** – utvärdera stöd för flera bilar efter stabil 1.0. [Referensprojekt](https://github.com/darek-margas/esphome-tesla-ble-multi).

## Egen OTA-kanal för Olimex

Källkoden hämtar versionsinformation och firmware från projektets egna [OTA-mappar](OTA.md). Nästa steg är ett signerat testbygge, reservkortsprov med omstart, kontrollerad återställning och därefter en första utgåva. Lokal signerad uppladdning ska fungera även utan internet.
