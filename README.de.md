# eBay Preisverlauf per API: Verkaufspreise der letzten 3 Jahre

## Kurze Antwort

Für den Preisverlauf eines Produkts bei eBay fragst du die verkauften Angebote zwischen zwei Daten ab und liest den Median.
`GET https://barcodes.gg/api/v2/prices/sold` nimmt `sold_after` und `sold_before`, bis zu 3 Jahre zurück (1.095 Tage).
Das Skript in diesem Repository macht das pro Monat, Quartal oder Jahr und schreibt eine CSV-Datei und ein Diagramm.

```sh
curl "https://barcodes.gg/api/v2/prices/sold?q=lego%2075192&site=de&condition=new&min_price=400&sold_after=2026-01-01&sold_before=2026-03-31" \
  -H "Authorization: Bearer DEIN_TOKEN" -H "Accept: application/json"
```

Die [API für verkaufte eBay-Angebote](https://barcodes.gg/ebay-sold-listings-api) ist ein Dienst von Barcodes.gg. Er gehört uns, dieses Repository auch. Du brauchst kein eBay-Entwicklerkonto.

## Beispiel: vier Produkte von 2024 bis 2026

Median der Verkaufspreise auf ebay.com, gelesen am 30. Dezember 2026. Alle Zeilen: [data/ebay-price-history-2024-2026.csv](data/ebay-price-history-2024-2026.csv).

| Produkt | Q1 2024 | Q1 2025 | Q1 2026 | Q4 2026 | Änderung |
|---|---|---|---|---|---|
| Glurak (Charizard) ex 199, PSA 10 | 335 $ | 915 $ | 1.675 $ | 1.151,25 $ | +243,7 % |
| LEGO 75192, neu, ab 400 $ | 710 $ | 722,52 $ | 736,67 $ | 850 $ | +19,7 % |
| Nintendo Switch OLED, gebraucht, ab 80 $ | 229 $ | 208,72 $ | 179,99 $ | 184,39 $ | -19,5 % |
| Air Jordan 1 Chicago Lost and Found, neu, ab 80 $ | 395 $ | 349,99 $ | 290 $ | 249 $ | -37,0 % |

![Median der eBay-Verkaufspreise der Karte Charizard ex 199 in PSA 10 pro Quartal](charts/charizard-ex-199-psa-10.svg)

## So geht es

1. Lege ein Konto auf [barcodes.gg](https://barcodes.gg/pricing) an. Ein neues Konto hat 250 Testabfragen für 7 Tage, ohne Zahlungsmittel.
2. Erstelle ein Token mit dem Recht "Resale Prices": `export BARCODES_TOKEN=...`
3. Starte das Skript mit Python 3.8 oder neuer. Es braucht keine Pakete.

```sh
python price_history.py "nintendo switch oled" --site de --condition used --min-price 80
python price_history.py "iphone 15 pro 256gb" --site de --condition used --every month --since 2026-01 --csv verlauf.csv --svg diagramm.svg
```

Ein Zeitraum kostet eine Abfrage: 12 Abfragen für 3 Jahre in Quartalen.

## Welcher Preis zählt bei einem Preisvorschlag

Nimmt der Verkäufer einen Preisvorschlag an, kann die eBay-Seite den alten Preis zeigen. Das Feld `price` dieser API ist der Preis, den der Käufer bezahlt hat.
Beispiel: Die eBay-Seite einer Rolex 16610, verkauft am 28. November 2026, zeigt 6.900 $. Die API liefert 5.865 $ für denselben Verkauf.

## Grenzen

- Der Median nutzt die neuesten 500 verkauften Angebote eines Zeitraums. Bei vielen Verkäufen hilft `--every month`.
- Das Skript markiert Zeiträume mit weniger als 10 Verkäufen.
- Einige Teile und Zubehör bleiben in der Suche. Setze `--min-price`.
- Daten älter als 3 Jahre gibt es nicht. Ein Konto hat 200 Verkaufssuchen am Tag. Bezahlte Pläne beginnen bei 19 EUR im Monat für 6.000 Abfragen.
- Wer bei eBay verkauft und nur wenige Produkte prüft, sieht 3 Jahre auch in der Produktrecherche (Terapeak) im Verkäufer-Cockpit Pro.

Alle Optionen: [README auf Englisch](README.md).
