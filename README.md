# Parkzonen Berlin

Karte aller Berliner Parkzonen mit Gebühren, Bewirtschaftungszeiten und Straßensuche – ähnlich Parkopedia.

**App:** https://mwiemi-dotcom.github.io/parkzonen-berlin/

## Datenquelle
- Zonen, Gebühren (€/h), Zeiten: [Geoportal Berlin – Parkraumbewirtschaftung](https://gdi.berlin.de/geonetwork/srv/api/records/71cac7d1-3ff7-3944-9d4c-e1748e97986b) (Datenlizenz Deutschland Zero 2.0)
- Täglicher Abruf per GitHub Action (`.github/workflows/update.yml` → `scripts/fetch_zones.py`) nach `parkzonen.geojson`
- Karte: © OpenStreetMap-Mitwirkende, © CARTO · Suche: Photon (komoot) / Nominatim

Angaben ohne Gewähr – vor Ort gilt die Beschilderung.
