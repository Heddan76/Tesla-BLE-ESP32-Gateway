# Källor och licenser

[Olimex-patchen](../patches/olimex-rev-o.patch) ändrar Ethernetkonfiguration och nätverkskod i [0Bu/tesla-key-esp32 v1.6.16](https://github.com/0Bu/tesla-key-esp32/tree/62500d3630760277e1189bfa479925e70b81193a). Den ändrar även uppdateringskällan i `main/ota_update.cpp`, `main/olimex_ota.hpp` och `main/ota_coordinator.cpp`. Den lägger också till `sdkconfig.olimex-rev-o`. [Byggflödet](../.github/workflows/esp32-build.yml) hämtar originalkoden vid bygge.

Originalprojektet innehåller [GNU AGPL version 3](https://github.com/0Bu/tesla-key-esp32/blob/62500d3630760277e1189bfa479925e70b81193a/LICENSE) och [tredjepartsnotiser för webbinstallationsprogrammet](https://github.com/0Bu/tesla-key-esp32/blob/62500d3630760277e1189bfa479925e70b81193a/docs/THIRD_PARTY.md). Bevara ursprungliga upphovsrättsmeddelanden och licenstexter. Kontrollera vilka komponenter som ingår i varje paket före distribution.

Projektets egna bidrag omfattas av [GNU AGPL version 3](../LICENSE). Tredjepartskomponenter behåller sina respektive licenser. För varje framtida firmwareutgåva ska motsvarande källversion, patch, byggkonfiguration och instruktioner finnas tillgängliga tillsammans med tillämpliga licenser och notiser.
