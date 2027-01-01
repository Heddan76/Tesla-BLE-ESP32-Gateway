# Instruktioner för Codex och andra utvecklingsagenter

Läs README.md och samtliga dokument i docs/ före arbete. GitHub är gemensam källa för projektstatus. Använd svenska i projektdokumentation.

- Minimera avvikelser från upstream (https://github.com/0Bu/tesla-key-esp32). Behåll fungerande funktioner; välj konfiguration framför kodändring.
- Endast godkända ska-krav för aktuell version får motivera ändringar. Dokumentera varje avsteg, alternativ och underhållskostnad i docs/DECISIONS.md. Begär ägarens godkännande innan implementation.
- Bevara den pinnade källversionen och kontrollera patchen vid ändringar. Flashning och driftsättning kräver separat beslut.
- Skilj dokumenterat, kodverifierat, byggverifierat och hårdvarutestat. Rapportera blockerare; gissa inte API eller pinout.
- Inga bilnycklar, VIN, autentiseringsuppgifter eller privata loggar i Git. Bevara upstreams licens och notices.
- Uppdatera docs/FEASIBILITY.md och docs/STATUS.md efter analys. Lämna föreslagna ändringar för granskning, inte implementation. Använd små granskningsbara commits och undvik att skriva över andras arbete.
