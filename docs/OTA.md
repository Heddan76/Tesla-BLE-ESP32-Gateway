# Uppdateringar för Olimex Rev.O

**Källan väljs när firmware byggs.** En ändring i GitHub påverkar inte redan installerade kort. Den tidigare versionen kan fortfarande erbjuda originalprojektets generiska ESP32-bygge. Installera inte det på Olimex.

## Kanaler

Kortprofilen `CONFIG_TESLA_ETH_OLIMEX_REV_O=y` hämtar filer över HTTPS från `raw.githubusercontent.com/Heddan76/Tesla-BLE-ESP32-Gateway/main/`. Samma webbknappar används som tidigare.

| Kanal | Katalog på main | Versionsformat |
| --- | --- | --- |
| Release | `ota/olimex-rev-o/release/` | `X.Y.Z` |
| Development | `ota/olimex-rev-o/dev/` | `X.Y.Z-dev.N` |

Varje katalog innehåller `manifest.json`, `changelog.json` och den signerade appen `olimex-rev-o.bin`. Klienten bestämmer filadresserna. Den avvisar PR-förhandsversioner, HTTP-omdirigeringar och manifest utan rätt kortprofil, filnamn eller ELF-identitet. Den behåller originalets kontroller av filer och signaturer. Kortnamnet i manifestet är en extra kontroll av kompatibilitet. Det ersätter inte den betrodda signeringsnyckeln.

Källan måste vara anonymt läsbar. Om repot är privat eller kanalen saknar filer misslyckas nätkontrollen utan att byta till originalprojektet. Lägg aldrig en GitHub-token i firmware. Kortet kan fortfarande ta emot lokala signerade uppladdningar i Development.

## Första övergången

Äldre Olimex-byggen kan peka på ett tidigare reponamn. Eftersom klienten avvisar omdirigeringar behöver dessa kort en lokalt signerad uppdatering via Development för att byta adress. Kontrollera ELF-identiteten även när versionsnumret är oförändrat.

1. Använd reservkortet. Säkra tidigare fungerande signerad app, konfiguration och en verifierad lokal återställningsväg före provet. Kontrollera kortrevision och partitionstabell.
2. Bygg med [Olimex-profilen](../.github/workflows/esp32-build.yml) och kontrollera att både kortprofilen och intern EMAC är aktiverade. Välj ett unikt versionsnummer för varje ny utgåva. Det befintliga jämförelsebygget använder 1.6.16 och ger osignerade filer.
3. Signera Olimex-appen lokalt med den nyckel som det installerade kortet litar på. Kontrollera signaturen och jämför ELF-identiteten med det granskade bygget. Använd den lokala filuppladdningen i Development på ett betrott nät. Förväxla inte uppladdning med att installera en erbjuden nätversion.
4. Kontrollera efter omstart att rätt ELF körs, att status blir `stable` och att Ethernet, BLE, parkoppling och inställningar finns kvar. Välj Release igen. Kontrollera loggad adress, även om servern ännu saknar utgåvor.
5. Prova normal nätuppdatering och avbrott enligt [A7 och A8](FEASIBILITY.md) innan ett driftkort ändras. Kontrollera båda kanalerna, nekad åtkomst och återgång efter fel. En saknad fil får aldrig utlösa hämtning från en annan källa.

## Förbereda en utgåva

Använd Python 3.10+ och ESPTools `espsecure` (provat med 5.1.0). Använd endast en redan signerad app från ett verifierat Olimex-bygge. Ange en separat betrodd publik PEM-nyckel och en kort ändringslogg i UTF-8. Exemplet skapar en ny katalog utanför repot.

```sh
python3 tools/prepare_ota.py release ../signed.bin ../trusted-public.pem ../notes.txt ../ota-review
```

[Verktyget](../tools/prepare_ota.py) kontrollerar signatur, ESP32-apphuvud, versionsformat, kanaladresser och storlek. Det beräknar SHA-256 över den signerade filen. Det varken signerar eller publicerar. Förvara privat nyckel utanför Git. För Development används argumentet `dev`.

Kontrollera byggursprung, kortprofil, källkod och licenser före distribution. Granska alla tre filer och lägg dem i samma commit i rätt kanalkatalog på main. Kontrollera att anonyma HTTPS-anrop får 200 utan omdirigering och att hämtad fil stämmer med manifestet. Vid tillfälligt olika cacheversioner ska installationen avbrytas. Återställ vid behov kanalfilerna tillsammans. Att återställa Git återställer inte installerad firmware.

## Lokala tester

Kör från projektroten efter att [patchen applicerats](../README.md). Det första testet kräver en lokal kopia av cJSON med källkod och header, det andra kräver även OpenSSL och espsecure. Båda använder lokala testdata.

```sh
sh tests/check-ota.sh upstream ../cJSON
sh tests/check-package.sh
```
