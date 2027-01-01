# Beslutslogg
- GitHub är brygga mellan ägaren, ChatGPT (krav/granskning) och Codex (analys/implementation).
- Minimera avvikelser från upstream; återanvänd befintlig kod. Varje avvikelse måste motiveras av ska-krav för aktuell version och godkännas innan implementation.
- 1.0 avgränsas till en bil; multibil är ska-krav för 1.1, inte första versionen.
- Ethernet/PoE och lokal telemetri utan molnberoende. Ingen onödig väckning eller förhindrad vila.
- OTA över Ethernet med rollback är ska-krav.
- Huvudkandidat tesla-key-esp32; slutligt tekniskt val beroende av förstudien.
## Mall för nya beslut
Datum, krav, alternativ (inklusive ingen ändring), evidens, föreslagen minsta avvikelse, påverkan på upstream-uppdateringar, test, ägarens godkännande.

## Förslag från förstudien 2026-12-10

Beslutad åtkomst och nyckelskydd framgår nedan. Övriga förslag väntar på ägarens godkännande. Evidens och prov finns i [förstudien](FEASIBILITY.md).

| Krav | Föreslagen minsta avvikelse och alternativ | Underhåll och verifiering |
| --- | --- | --- |
| Olimex/PoE | Lägg till kortets EMAC/RMII-initiering och återanvänd Ethernet-livscykeln. Oförändrad upstream och Wi-Fi uppfyller ej kortkravet. S3/W5500 kräver annat kort. | Håll kortskillnaden i nätstarten. Verifiera pinout, DHCP, BLE-samtidighet, heap och återhämtning med A1/A5. |
| Färsk SoC | Behåll mätningens ålder när samma värde läses ur cache. | Kontrollera ålder och vilobeteende i A2–A5. |
| Vila | Behåll upstreams VCSEC och vilofönster som startpunkt. Justera endast den verifierade källa till väckning eller fördröjd vila som A3/A4 påvisar. | En BLE-policyändring fördyrar upstreamuppdateringar och behöver återkommande bilprov. |
| Admin, API och nycklar | Jämför autentisering i gatewayen med autentiserad lokal ingress och spärrad direktåtkomst. Nätisolering utan autentisering täcker ej admin-kravet. Verifiera flashkryptering, Secure Boot och USB-återställning på testkortet före stabil drift. | Gatewayauth påverkar HTTP/portal och RAM, ingress tillför en driftkomponent. Följ A6 och A7. |
| Lokal signerad OTA | Behåll partitionsschema och återanvänd lokal signerad uppladdning. Fastställ behörig signerare, åtkomst och återställning. Standardfeed kräver extern åtkomst. Ny OTA-mekanism ökar underhåll och behöver återverifiera rollback. | Konfiguration och hantering av signeringskedjan före kodändring. Kör A7–A8. |

## Ägarens beslut 2026-12-10

- Lokal cachad telemetri ska kunna läsas utan administratörsinloggning. Pröva konfiguration före kodändring.
- Samma lösenordsskyddade administratörsroll hanterar inställningar, parkoppling och installation av signerad firmware. Verifiering av firmwarebildens signatur ingår i OTA.
- Skydda den privata bilnyckeln med flashkryptering och Secure Boot. Verifiera båda skydden och USB-återställning på testkortet före stabil drift.

## Ägarens godkännande för etapp 1 och 2

Projektägaren har godkänt ett oförändrat referensbygge för klassisk ESP32 och en avgränsad Ethernetanpassning för Olimex Rev.O. Kortprofilen aktiverar befintlig Ethernet-livscykel med ESP32:s interna MAC och den inbyggda generiska PHY-drivrutinen. En fastlåst patch håller ändringen överskådlig vid framtida upstreamuppdateringar. Varje ny upstreambas behöver en ny kontroll av patchen och motsvarande referens- och kortbyggen. Fortsatt Wi-Fi uppfyller ej PoE-kravet och en extern W5500 kräver annan hårdvara. [Byggunderlag och prov](BUILD_ESP32.md)

Godkännandet gäller kompilering och kortets Ethernetkod. Ägaren godkänner etapp 3 separat innan flashning eller hårdvaruprov.

## 2027-01-01 – projektspecifik källa för Olimex

Ägaren vill att uppdateringar ska komma från det egna repot. I [1.6.16](https://github.com/0Bu/tesla-key-esp32/blob/62500d3630760277e1189bfa479925e70b81193a/main/ota_update.cpp) väljer `perform_check` och `resolve_firmware_url` olika källor beroende på kanal och PR. Enbart ändrade standardadresser i Kconfig skulle lämna andra vägar öppna. Vi väljer därför fasta adresser i Olimex-profilen, inga omdirigeringar och bevarad lokal signerad uppladdning. Övriga profiler behåller originalets beteende.

Direktläsning från GitHub kräver offentlig åtkomst men ingen ny lokal tjänst. Ett lokalt HTTPS-arkiv är ett alternativ vid fortsatt privat drift. Kontrollera URL-val, manifestformat och felhantering vid varje byte av originalversion. Se [OTA-guiden](OTA.md).
