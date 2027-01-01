# Teststatus den 1 januari 2027

## Underlag från testkortet

[Protokollet](BUILD_ESP32.md) gäller ESP32-POE-ISO-EA-IND Rev.O med 4 MiB flash och ESP32-D0WD-V3 revision 3.1. Den första byggjämförelsen gäller version 1.5.0. Senaste dokumenterade OTA-prov gäller **Olimex-bygget av 1.6.16**.

- Ethernet fick en adress via DHCP. HTTP svarade under BLE-skanning och efter kallstart med enbart PoE.
- Efter lokal, testsignerad OTA över Ethernet gick uppstartskontrollen från `pending_verify` till `stable`. Nyckelidentiteten fanns kvar. Bilen var inte parkopplad under detta prov.
- Versionsnumret identifierar inte kortprofilen. En erbjuden uppdatering från originalprojektet bekräftar inte att Ethernet stöds.

## Inledande dokumentationsgranskning den 30 december 2026

Patchen gick att applicera utan konflikt på [originalkoden för 1.6.16](https://github.com/0Bu/tesla-key-esp32/tree/62500d3630760277e1189bfa479925e70b81193a). Både Ethernet- och portaltestet i `test/test_eth_startup_cleanup.py` passerade på värddatorn. Dessa tester använder modeller av SDK och klocka. Inga nya kortbyggen eller hårdvaruprov gjordes vid dokumentationsgranskningen.

## Kvar före stabil utgåva

- Mät minnesmarginal och länkstabilitet under samtidig BLE-trafik med parkopplad bil och Ethernet. Den tidiga byggjämförelsen överskred originalprojektets storleksbudget för generisk ESP32.
- Verifiera åtkomstskydd, nyckelskydd, återställning via USB och avbruten OTA enligt [acceptanstesterna](FEASIBILITY.md). Kontrollera att fel kortprofil och fel signatur avvisas.
- Verifiera hämtning och installation via den nya [OTA-källan](OTA.md) på reservkortet, inklusive omstart och kontroll av installerad ELF-identitet.

## Ny OTA-källa den 1 januari 2027

Värdtester har kontrollerat val av Release och Development, nekade PR-versioner och avvisning av felaktiga manifest. Paketeringen har provats med syntetiska data, tillfällig testnyckel, fel kanal och skadad fil. Reservkortet har därefter provat nätkontrollen enligt nedan. Det tidigare lokala OTA-provet gäller en annan uppdateringsväg.

### Byggverifiering

I det privata arkivets byggkörning 7 byggdes både referensen och Olimex-profilen. Båda använder samma partitionstabell. Byggloggen bekräftade `CONFIG_TESLA_ETH_OLIMEX_REV_O=y` och `CONFIG_ETH_USE_ESP32_EMAC=y`.

| Kontroll | Resultat |
| --- | --- |
| Osignerad referensapp | 1 638 400 byte |
| Osignerad Olimex-app | 1 703 936 byte av 2 031 616 byte per OTA-partition |
| SHA-256 för osignerad Olimex-app | `9eadbe463696b458f3ee411ff39c6d18a936a5b94813561c12165c6de44bf8af` |
| Adresser i hämtad Olimex-app | Manifest och app för båda projektkanalerna på GitHub. Originalets OTA-värd saknades. |

Testbygget rapporterar fortfarande 1.6.16. Det är ett jämförelsebygge och ska inte publiceras som en ny signerad utgåva. Signering ändrar filstorlek och kontrollsumma. Se [övergång och återställning](OTA.md).


### Reservkort Rev.O – första start och kontroll av Release

Enligt det lokala testprotokollet startade reservkortet med den signerade appen från körning 7. Versionen var 1.6.16, hela ELF-hashen matchade och uppstartskontrollen visade `stable`. DHCP och 100 Mbit/s full duplex fungerade. BLE-skanning var aktiv utan parkopplad bil.

Två kontroller använde projektets egen Release-adress. Inget anrop till originalprojektets kanal observerades. Båda fick HTTP 404. Vid provet var repot privat och manifestet saknades på `main`. Adressvalet är verifierat. Hämtning av ett giltigt manifest, nedladdning av firmware och uppstart efter nätuppdatering återstår.

Länken gick tillfälligt ned vid start och återkom efter cirka två sekunder. En intermittent klockvarning kvarstår. Upprepa kallstart med enbart PoE och dokumentera exakt varning, tidpunkt och eventuell påverkan på Ethernet samt BLE före driftbeslut.

### Uppföljning av startvarningar

- **USB och kristall.** esptool varnade redan före första flashningen. Vid 115200 baud gav tre av fem anslutningar en varning och vid 57600 gav ingen av tre anslutningar en varning. Uppskattningen varierade med UART-inställningen. Kristallen har inte mätts oberoende. Länkavbrottet förekom även utan varningen.
- **Ethernet.** I två serieloggar kom första rapporten om förlorad länk 6,000 s efter första länken och 1,470 s efter `phy_init`. Nästa rapport visade återställd länk 2,000 s senare. Profilen använder `ETH_DEFAULT_CONFIG` med [2 000 ms kontrollintervall i ESP-IDF 6.1.1](https://github.com/espressif/esp-idf/blob/v6.1.1/components/esp_eth/include/esp_eth_driver.h). Tidsstämplarna visar när ändringen upptäcktes.
- **Oberoende observation.** En switchport vars händelser sammanfaller med kortets DHCP-trafik rapporterade tre korta avbrott. De började 4,59–4,64 s efter första länken och varade 1,69 s enligt switchens monotona tidsstämplar. Detta talar för ett verkligt länkbortfall. Sambandet med radioinitiering är fortfarande en hypotes.

### Känd begränsning vid start – A/B-prov den 1 januari 2027

Switchens monotona klocka visade följande tider från första länk upp till länk ned. Diagnosbygget AB10 väntar tio sekunder före NimBLE. Fördröjningen ingick bara i diagnosbygget.

| Startsekvens | Prov 1 | Prov 2 | Prov 3 | Avbrottets längd |
| --- | ---: | ---: | ---: | ---: |
| Ordinarie | 4,65 s | 4,63 s | 4,59 s | 1,69–1,70 s |
| AB10 | 14,64 s | 14,61 s | 14,62 s | 1,68–1,69 s |

Länken återkom automatiskt i alla sex proven. Avbrottet flyttades i genomsnitt 10,00 s med den fördröjda startsekvensen. Provet isolerar varken NimBLE, senare uppgifter eller [RMII-klockan på GPIO17](https://docs.espressif.com/projects/esp-idf/en/stable/esp32/api-reference/network/esp_eth.html) som orsak.

Det korta startavbrottet hindrar inte i sig publicering av källkoden. Följ upp enligt [A1 och A3](FEASIBILITY.md) om länken bryts under drift eller om återhämtningen uteblir.

### Reservkort Rev.O – återgång från AB10 den 1 januari 2027

Före bytet verifierades reservkortets nätidentitet, 1.6.16-ab.10, full ELF-hash och `stable`. Den lokalt signerade Olimex-appen matchade den osignerade appen från körning 7 fram till signaturblocket. Arkivets SHA-256, kortprofil, båda apparnas signaturer och identiska partitionstabeller kontrollerades. Signerad AB10 och USB-återställningsfiler fanns lokalt.

Lokal OTA i Development installerade enbart appen. **1.6.16** gick från `pending_verify` till `stable` med ELF SHA-256 `408945000fecfc1f0a3ca648300ad902441636150c37af9c43b1b08982c09c7a`. Därefter återställdes Release. Hämtning via nätmanifest ingick inte.

Tre ytterligare USB-omstarter följdes i minst 63 sekunder vardera. Vid varje start verifierades nytt uppstarts-ID, rätt ELF-hash, `stable`, Release, Ethernet 100 Mbit/s full duplex och aktiv BLE-skanning. Webbgränssnittets startsida svarade med HTML och HTTP 200 vid samtliga 30 stickprov från 15 sekunder efter omstart. Nyckelfingeravtryck, identitetsstatus, VIN-fält, parkopplingsstatus, Wi-Fi-status och exponerade konfigurationsflaggor för MQTT, TLS och syslog var oförändrade. Kortet förblev oparkopplat.

Serieloggen visade det kända startavbrottet i alla tre proven. Länken rapporterades ned 6,000 s efter första länken och upp igen 2,000 s senare. Inga ytterligare länkavbrott eller spontana omstarter observerades under mätperioderna.

### OTA efter namnbytet – reservkortet den 1 januari 2027

[Byggkörning 2](https://github.com/Heddan76/Tesla-BLE-ESP32-Gateway/actions/runs/53135297692) för `5e6a71f` klarade referensbygget, Olimex-bygget och Ethernet-testet. Olimex-profilen och intern EMAC var aktiverade. Partitionstabellen matchade den tidigare installationen. Båda kanalernas manifest- och appadresser fanns i binären. Den tidigare reposökvägen saknades.

| Identitet för testbygget 1.6.16 | SHA-256 |
| --- | --- |
| Osignerad app, 1 703 936 byte | `f00de6b9a8f8fe610be15034eb2cf606106dc2119772bd4655f1db1fa6d3719b` |
| Lokalt signerad app, 1 708 032 byte | `2034bdadeff166de1cabb6871b3df228508dbc6634e9573406c498a123b35b8a` |
| ELF enligt både byggfil och körande app | `ca0fd5fa71d331dd4f6f468d7a5745ec3894dba00ac363941d97b1c0be6c38ce` |

Signaturerna för återgångsappen och testappen verifierades före lokal OTA i Development. Kortet startade med ny ELF-identitet trots oförändrat versionsnummer. Uppstartskontrollen gick från `pending_verify` till `stable`, observerat vid 98 sekunders upptid. Ethernet visade 100 Mbit/s full duplex, BLE-skanning var aktiv och webbgränssnittets startsida svarade. Nyckelidentitet och kontrollerade inställningar var oförändrade. Kortet förblev oparkopplat.

Diagnostiken visade [projektets nya sökvägar](OTA.md) för både Development och Release. Ingen annan källa observerades. Båda versionskontrollerna gav `could not reach update server`. Separata anonyma anrop gav HTTP 404 för båda manifesten. Repot var privat utan publicerade kanalpaket. Release återställdes. Adressvalet är verifierat. Hämtning av ett giltigt manifest och installation via nätkanalen återstår.
