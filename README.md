# Sparlupe

See what your base load is made of, how much of it is still unknown, and when a more efficient device pays off. Solar and battery are included in the calculation. A Home Assistant integration with its own page in the sidebar.

*Deutsch: siehe unten.*

> Beta. The numbers still need to prove themselves in real homes. Please open an issue if something looks wrong.

## What it does

- **Base load:** the power your home draws day and night. Sparlupe finds the four quietest hours of your day by itself.
- **Devices:** every sensor for watts or kWh that Home Assistant keeps a history for can be used. With a single measuring plug you measure one device after the other, old measurements are kept.
- **Replace:** enter the kWh from the energy label and the price of a new device. Sparlupe tells you when it is paid for.
- **Solar and battery:** a saved kWh is worth the full price in winter and only the feed-in rate on sunny days. Sparlupe plays a whole year hour by hour to find out.

## Installation

1. HACS > Custom repositories > `https://github.com/PXLJAKE/ha-sparlupe`, type Integration.
2. Install Sparlupe and restart Home Assistant.
3. Settings > Devices & services > Add integration > Sparlupe. Your electricity meter has to be in the Energy dashboard.

## Good to know

- Everything is calculated on your own Home Assistant. Nothing is sent anywhere.
- Until your solar system has a full year of data, the missing months are estimated from your location and the size of the system.
- Prices are treated as fixed. Charging the battery from the grid is not simulated.
- The daily profile follows the load forecast of [SunCore](https://github.com/PXLJAKE/SunCore).

## Deutsch

Sparlupe zeigt, welche Geräte deine Grundlast ausmachen, wie viel davon noch unbekannt ist und ab wann sich ein sparsameres Gerät bezahlt macht. PV und Akku werden mitgerechnet.

1. HACS > Benutzerdefinierte Repositories > `https://github.com/PXLJAKE/ha-sparlupe`, Typ Integration.
2. Sparlupe installieren und Home Assistant neu starten.
3. Einstellungen > Geräte & Dienste > Integration hinzufügen > Sparlupe. Der Stromzähler muss im Energie-Dashboard eingetragen sein.

## License

Apache-2.0
