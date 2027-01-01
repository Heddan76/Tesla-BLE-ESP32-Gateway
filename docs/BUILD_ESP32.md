# Referensbyggen och prov på Olimex Rev.O

Den första jämförelsen nedan gäller 1.5.0. För 1.6.16, se [OTA-provet](#ota-från-150-till-1616-över-ethernet) och [aktuellt byggflöde](../.github/workflows/esp32-build.yml).

Projektägaren har godkänt referensbygget, Ethernetanpassningen och etapp 3 på testkortet.

## Byggunderlag

Referensen är den oförändrade upstream-commiten `b03b78047c1b934c876ea0e4d7ff642b480159aa`. Nuvarande patch gäller 1.6.16. Det tidigare byggflödet och dess loggar finns i projektets privata arkiv. Upstream-checkouten innehåller källkod, AGPL v3 och tredjepartsnotiser. Båda byggena använder klassisk `esp32`, upstreams ESP-IDF v6.1.1-container med pinnad digest samt upstreams `scripts/idf-docker.sh`. GitHub Actions tillhandahåller Linux och Docker för bygget eftersom de saknas i den lokala Windows-miljön. [Upstream](https://github.com/0Bu/tesla-key-esp32/tree/b03b78047c1b934c876ea0e4d7ff642b480159aa)

## Kortanpassning

Rev.O-schemats variantfält anger WROOM-32UE-N4 och U4 LAN8710AI för EA-IND. Använd ESP32:s interna EMAC och ESP-IDF:s inbyggda generiska IEEE 802.3-PHY-drivrutin. PHY-adress 0 och aktiv hög PHY-matning följer Olimex WROOM-referens. GPIO12 styr matningen och hålls låg före aktivering. GPIO17 ger PHY:n 50 MHz RMII-referens. [Rev.O-schema](https://github.com/OLIMEX/ESP32-POE-ISO/blob/6717b292c36480a5406bec33404f86564caa254a/HARDWARE/ESP32-PoE-ISO-Rev.O/ESP32-PoE-ISO_Rev_O.kicad_sch) · [Olimex WROOM-referens](https://github.com/OLIMEX/ESP32-POE/blob/master/SOFTWARE/ESPHOME/esp32-poe-iso.yaml#L29-L46) · [ESP-IDF:s Ethernet-exempel](https://github.com/espressif/esp-idf/blob/v6.1.1/examples/ethernet/basic/main/ethernet_example_main.c)

| Signal | GPIO |
| --- | ---: |
| PHY_PWR | 12 |
| 50 MHz REF_CLK ut | 17 |
| MDIO / MDC | 18 / 23 |
| TXD0 / TXD1 / TX_EN | 19 / 22 / 21 |
| RXD0 / RXD1 / CRS_DV | 25 / 26 / 27 |

Patchen ändrar `main/Kconfig.projbuild` för den opt-in-styrda kortprofilen, lägger till `sdkconfig.olimex-rev-o` och ändrar `main/net.cpp` för EMAC/PHY, uppstart och felstädning. Den gemensamma vägen för netif, DHCP, länkhändelser och Wi-Fi-reserv återanvänds. W5500-inställningarna gäller ESP32-S3. Detta var den ursprungliga Ethernetanpassningen. Nuvarande patch omfattar också [OTA-källan](OTA.md). [Olimex-patch](../patches/olimex-rev-o.patch)

Espressif varnar för instabilitet när klassisk ESP32 matar ut RMII-klockan samtidigt som Wi-Fi eller Bluetooth används. Rev.O:s WROOM-koppling använder utgången på GPIO17. PoE-start, DHCP, länkåterhämtning och Ethernet under BLE-last behöver därför verifieras på testkortet före ett driftbeslut. [Espressifs Ethernet-dokumentation](https://docs.espressif.com/projects/esp-idf/en/stable/esp32/api-reference/network/esp_eth.html)

## Byggresultat

Båda byggena slutfördes med ESP-IDF 6.1.1. Byggloggen bekräftade att både Olimex-profilen och ESP32 EMAC aktiverades i kortbygget. Upstreams värdtest för Ethernet- och portaluppstartens felstädning passerade med patchen applicerad. Appbinären är osignerad och storleken inkluderar byggsystemets utfyllnad. `idf.py size` mäter statiskt minne från länkningen. Fri sammanhängande heap under drift kräver hårdvaruprov.

| Mätvärde | Upstream esp32 | Olimex Rev.O | Skillnad |
| --- | ---: | ---: | ---: |
| Appbinär, byte | 1 638 400 | 1 703 936 | +65 536 |
| Länkad app före utfyllnad, byte | 1 601 929 | 1 659 421 | +57 492 |
| Statisk DRAM, byte | 71 224 | 71 616 | +392 |
| DRAM .data, byte | 22 908 | 23 196 | +288 |
| DRAM .bss, byte | 47 136 | 47 240 | +104 |
| Statisk IRAM, byte | 116 287 | 118 535 | +2 248 |
| Kvar i minsta appslot, byte | 393 216 | 327 680 | −65 536 |

ESP-IDF godkände appstorlek och partitionstabell för båda byggena. Partitionstabellerna gav samma SHA-256, `521bd6bd48a9c47269fd713a319645f9d9147038d4243282677aef35f92ba05c`. Sista sloten slutar vid `0x400000`, vilket motsvarar testkortets 4 MiB flash.

| Partition | Offset | Storlek |
| --- | ---: | ---: |
| nvs | `0x9000` | 24 KiB |
| otadata | `0xf000` | 8 KiB |
| phy_init | `0x11000` | 4 KiB |
| coredump | `0x12000` | 48 KiB |
| ota_0 | `0x20000` | 1 984 KiB |
| ota_1 | `0x210000` | 1 984 KiB |

Olimex-bygget har 320 KiB ledigt i appslotten före signering, 52 964 byte kvar i statisk DRAM och 12 537 byte kvar i IRAM enligt storleksrapporten. Appbinär, statisk DRAM och IRAM ligger över upstreams granskade maxvärden för generisk ESP32. Kortprofilens minnesbudget behöver därför bedömas separat, inklusive största sammanhängande interna heap under samtidig nätverks- och BLE-drift. [Upstreams storleksbaslinje](https://github.com/0Bu/tesla-key-esp32/blob/b03b78047c1b934c876ea0e4d7ff642b480159aa/scripts/firmware-size-baseline.json)

Byggverifieringen omfattar de två beställda ESP32-byggena och det befintliga värdtestet för Ethernet- och portaluppstart. Etapp 1–2 kördes på byggvärden utan åtkomst till kortet.

## Etapp 3 – första prov på testkortet

- USB-förkontrollen identifierade samma testkort på COM4. Partitionstabellsektorn och bootloaderhuvudet var tomma.
- Byggpaketet matchade etapp 2:s app- och partitionshashar. Appen signerades lokalt med en separat RSA-3072-testnyckel. Signaturverifieringen passerade. Den signerade appen är 1 708 032 byte.
- Första installationen skrev bootloader, partitionstabell, otadata och app till adresserna i ESP-IDF:s byggmanifest. Esptool verifierade varje skrivet område. ESP-IDF 6.1.1 startade appen från `ota_0`. Avlästa eFuse-fält för Secure Boot och flashkryptering var av före och efter installationen.
- EMAC/PHY initierades och anslöts till nätverksgränssnittet. Kortet fick ingen fysisk Ethernet-länk inom startens länkfrist och gick vidare till konfigurationsportalen. Största interna fria heapblock var 110 592 byte före nätstart. PoE-start, Ethernet med DHCP, länkåterhämtning och heap under BLE-last kräver ett prov med aktiv Ethernet-länk.

### Ethernet med PoE och USB anslutna

- Ethernet fick länk efter cirka 3,1 sekunder och DHCP efter 7,7 sekunder från omstart. HTTP-servern startade och NimBLE synkroniserades. Efter ett kort länkavbrott vid uppstart fick kortet tillbaka länken och samma DHCP-adress.
- Status rapporterade 100 Mbit/s full duplex och aktiv BLE-skanning. HTTP-versionen svarade på 30 av 30 lokala anrop under cirka 30 sekunder. BLE-skanningen avslutades under mätningen och ingen bil var ansluten. Under HTTP-provet rapporterade status som lägst 88 208 byte fri heap sedan omstart samt ett största fritt block på 86 016 byte vid båda avläsningarna.
- Efter urkoppling av USB försvann COM4. Kortet svarade på fem av fem HTTP-statusanrop med 100 Mbit/s full duplex. Upptiden ökade från 249 till 253 sekunder, vilket verifierar fortsatt drift med enbart PoE utan omstart vid urkopplingen.
- Vid kallstart återanslöt ägaren PoE-kabeln med USB urkopplad. Kortet återkom på samma nätverksadress. Alla tio HTTP-statusanrop svarade, upptiden ökade från 22 till 32 sekunder och samma länk på 100 Mbit/s full duplex rapporterades genom hela provet. BLE-skanning observerades. Ethernet under BLE-trafik med en parkopplad bil återstår att verifiera.

### OTA från 1.5.0 till 1.6.16 över Ethernet

- Olimex-patchen applicerades utan ändringar på upstream v1.6.16, commit `62500d3630760277e1189bfa479925e70b81193a`. Referens- och Olimex-byggena samt Ethernet-värdtestet passerade. Partitionstabellen matchade den installerade.
- Olimex-appen signerades lokalt med samma testnyckel som första installationen och verifierades före överföringen. Den signerade appen var 1 708 032 byte. En direktuppladdning över Ethernet i Development-kanalen gav `installed; rebooting`.
- Kortet svarade på sin fasta IP efter omstart med `1.6.16-esp32`, nytt uppstarts-ID och exakt ELF-hash från testbygget. Uppstartskontrollen gick från `pending_verify` till `stable`. Status visade 100 Mbit/s full duplex och ett största fritt block på 86 016 byte vid 98 sekunders upptid. Gatewayens nyckelfingeravtryck och identitetsstatus var oförändrade. Uppdateringskanalen återställdes till Release. Bilen var oparkopplad under provet.
