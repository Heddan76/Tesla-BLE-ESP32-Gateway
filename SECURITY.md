# Säkerhet

Gatewayen kan ha en digital bilnyckel. Begränsa nätverksåtkomsten till betrodda klienter. Lokal HTTP-trafik är okrypterad. Exponera inte tjänsten mot internet.

## Uppdateringar

Använd ett separat testkort och verifiera hur den tidigare versionen kan återställas innan du provar en ny. Säkerställ att firmware är signerad av en betrodd utgivare och avsedd för rätt kortrevision. Se [OTA-guiden](docs/OTA.md) för kanalval, signering och prov. Äldre installationer använder sin inbyggda uppdateringskälla. Byggflödets osignerade filer är avsedda för utveckling.

## Rapportera en sårbarhet

Använd **Security → Report a vulnerability** om funktionen är aktiverad. Om alternativet saknas, be om en privat kontaktväg utan att publicera detaljer om felet. Skicka aldrig bilnycklar, signeringsnycklar, VIN, nätverksuppgifter, minnesdumpar eller kompletta loggar.

Ange kortrevision, firmwareversion, påverkan och en minimal reproduktion med syntetiska data. Projektet drivs på fritiden och har ingen garanterad svarstid.
