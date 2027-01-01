# Krav
## 1.0 – ska-krav
- Olimex ESP32-POE-ISO-EA-IND, trådbundet Ethernet och PoE.
- En Tesla i första versionen. Läs lokalt lagrad laddnivå, laddstatus och mätningens ålder via originalprojektets API utan beroende av en molntjänst.
- Befintlig BLE-parkoppling, automatisk återanslutning, SoC-cache och tidsstämpel. Inaktuella värden får inte presenteras som färska.
- Automatisk telemetri får inte väcka sovande bil eller hindra naturlig vila. Läs gärna när bilen redan är vaken om detta inte påverkar vilan. Avläsning av lokalt lagrade värden ska inte starta en BLE-förfrågan.
- Behåll befintligt webbgränssnitt för konfiguration, parkoppling, anslutningsstatus och diagnostik. Visa aktuell/senast känd status tydligt.
- OTA via Ethernet från projektets egna kanaler eller genom lokal signerad uppladdning, bibehållen konfiguration och digitala nycklar, versionsvisning, skydd mot avbrott och automatisk rollback vid misslyckad uppstart. USB endast för första installation eller katastrofåterställning.
- Skydda den lagrade privata bilnyckeln med flashkryptering och Secure Boot. Verifiera skydd och USB-återställning på testkortet före stabil drift. Lösenordsautentisering ska skydda administration och OTA även vid direkta anrop. Samma administratörsbehörighet ger rätt att installera signerad firmware.
- Stabilitet: återhämtning efter nätverksavbrott, bilens frånvaro och omstart. Testa verkligt vilobeteende.
## 1.1 – ska-krav för slutprodukt
Flera Teslor på en ESP32; separata VIN, nycklar, cache, status och felhantering. En bil får inte blockera andra. Utvärdera sekventiell BLE-schemaläggning och samma IP med olika VIN. Anpassa befintligt webbgränssnitt.
## Nice-to-have
Utökad statistik, grafer, förbättrad design, export/import, automatisk versionskontroll. Behåll sådant som redan finns utan ombyggnad. Nya funktioner kräver godkännande.
