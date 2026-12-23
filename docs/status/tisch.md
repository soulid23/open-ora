# Status: tisch

## Ziel
Ein stabiler, nachbaubarer Arbeitstisch 1050 x 1000 mm (ADR 0017) in Schreibtischhöhe, an dem man sitzend arbeitet, mit Platz für
zwei Arme, den Licht- und Sensorrahmen und ein 19"-Rack für Netz, Netzwerk und Schublade.

## Aktueller Stand (2026-12-23)
- **Motedis (Tisch 8080 v2)**: Angebot über 858,82 € liegt vor. Änderungsauftrag am 10.12.2026 an Motedis gesendet
  (u. a. Punkte 9–11 aus der Verbindungsprüfung: Kerngewinde M8 an den Eckstreben 284 mm für die 45°-Verbinder,
  Hammermuttern M8 statt Nutenstein mit Steg, Schraubenlänge am Winkel 80 bestätigen). Aktualisiertes Angebot noch offen.
  Rackschrauben M6 fehlen bei Motedis, woanders kaufen.
- **Makro `tisch_8080_motedis.py`**: Forex ausgeklinkt (`FOREX = False`), gedruckte Winkel eingebaut (`DRUCKTEILE = True`,
  ruft `winkel_n6_n8.py` und `winkel_n6_n8_vorn.py` auf): 26 Druckteile, 0 Kollisionen, 26 Bohrungen M8, 36 Bohrungen M6.
  Jede Verbindung auf Schraube und Gegenstück geprüft. Winkel 40x80 steht noch im Modell und in der Stückliste,
  bestellt sind 2 x Winkel 40 (abgleichen).
- **Setzkasten Gridfinity** (`cad/macros/gridfinity_setzkasten.py`, Raster 42 mm, Kästen 3 u ohne Stapelrand für die Schublade):
  - v1 (10.12.): Kästen und Grundplatte, Passprobe im Modell 0,24 mm Luft. Grundplattenprofil identisch mit der Version
    aus dem Chat vom 14./15.12. (Desktop, Grundplatte 7 x 9 für eine gekaufte Schublade).
  - v2 (20.12.): Stapelrand optional mit 0,25 mm Spiel (Version vom 14./15.12. hatte 0 Spiel und klemmte), Rastrippen am Fuß.
    Probedruck 20.12. (PETG-Rest, 0,20 mm, 4 Rippen, Rastmaß 0,10 / 0,15 / 0,20): alle zu fest, 0,10 am besten.
    Oberfläche rau, vermutlich feuchtes Filament – Ergebnis dadurch unsicher.
  - v3 (20.12., ungetestet): Rippen nur links/rechts, Standard 0,05 mm, Probe `gridfinity_probe2_rast_000/005/010_x.stl`
    (1 u, mit Rand) + `gridfinity_probe_grundplatte_1x1.stl`. Erst nach dem Trocknen des Filaments drucken.
- MobiRack ist seit 20.12. ein eigenes Projekt (`C:\dev\mobirack`, github.com/soulid23/mobirack).

## Stand 2026-12-07
- **Tisch 8080 v2 (ADR 0017, angenommen)**: 1050 x 1000 mm, Platte 970 x 920 mm (Bohrplan neu), Motedis-Teile.
  Vorn wahlweise zwei 19"-Schubladen an einer Mittelstrebe: 1 HE unter der Platte mit Sitzplatz (Standard) oder
  bis zum Boden. Makro `cad/macros/tisch_8080_motedis.py` (`FRONT_MODE`), 0 Kollisionen in allen Modi,
  Stücklisten `bom/tisch_8080_motedis_bom*.csv`, Anfrage an Motedis vorbereitet (`docs/build-guide/anfrage_motedis_tisch_8080.pdf`).

## Stand 2026-11-26
- **Weiterentwicklung Tisch 8080 (ADR 0010, angenommen)**: oberer Rahmen 8080, Tischhöhe 780 mm, feste Querstrebe
  oben 4080 hochkant und unten 4040 bei y = 620, Rackkasten aus Multiplex 15 mm mit Adam-Hall-Schienen 61535,
  Siebdruckplatte 920 x 920 mm mit 29 Schrauben M6 in der inneren Nutreihe (Bohrplan `docs/build-guide/bohrplan_platte_8080.pdf`).
  Makro `cad/macros/tisch_8080.py` prüft Kollisionen und Winkelkontakte (0 Kollisionen, 40 Winkel mit Kontakt) und
  schreibt `bom/tisch_8080_bom.csv`. Einkaufsliste mit Preisen als Claude-Sheet (ca. 777 EUR netto für die Positionen mit Preis).
- Version 1 (4040 oben, 740 mm) bleibt als Stand dokumentiert:
- **Version 1 final**: `cad/frame/OpenORA_Frame22.FCStd` (nicht im Repo), Bild `docs/images/open-oratischV1.png`.
- Makro `cad/macros/frame_4040.py`: 1000 x 1000 mm, Oberkante ESD-Matte 740 mm, Alux 4040, 18-mm-Siebdruckplatte mit
  ESD-Matte, Mittelträger, Eckstreben 45° (`BRACING = "knee"`), Gelenkstellfüße 80 mm, Sitzplatz vorn frei
  (`FRONT_RACK = False`), 19"-Rack 3 HE hinten (Schublade 87556, Blende 872215 mit powerCON IN/OUT und etherCON),
  Rack-Zargen 2020, Forex-Verkleidung 5 mm in der Nut mit Logo (`LOGO_MODE = "druck"`).
- Stücklisten: `bom/frame_bom.csv` (vom Makro), Bestellliste Alux `bom/alux_bestellliste.ods`/`.csv`
  (Preise und Artikelnummern noch auszufüllen).
- Steifigkeit: `cad/analysis/frame_stiffness.py`, Ergebnisse in ADR 0006 (mit Platte als Scheibe ca. 490 N/mm quer,
  f1 ca. 14,6 Hz; Eckstreben, Zargen und Forex noch nicht eingerechnet).

## Entscheidungen (Verweise auf docs/decisions/)
- `0006-tisch-1x1-verstrebung.md` (angenommen, mit Nachträgen bis Version 1)
- `0002`, `0003`, `0004`: Rack, Einbauten, Rahmenprinzip (Maße durch 0006 ersetzt)

## Offene Fragen
- Konflikt Arm-1-Außenmodul mit der hinteren rechten Stütze des Lichtrahmens (offene Frage 5).
- Ort des Prüf-/Tastinterface (offene Frage 6).
- Alux: 2020-Profil mit passender Nut, Einfassprofil 8-12.40 für Forex freigegeben, echte Artikelnummern.
- Echte Maße aus STEP (Verbinder 4040-45, Füße) und aus den Adam-Hall-Zeichnungen.
- Branding mit der Druckerei klären: Druck oder Gravur, sichtbarer Rand in der Nut, Dateiformat.

## Nächste Schritte
1. Aktualisiertes Angebot von Motedis nachhaken (Änderungsauftrag vom 10.12.), dann bestellen.
2. Winkel 40x80 im Modell und in der Stückliste mit der Bestellung (2 x Winkel 40) abgleichen.
3. Filament trocknen, Gridfinity-Probe v3 drucken, Rastmaß und Spiel festlegen.
4. Einkaufsliste Tisch 8080 prüfen: Längenpreise im Alux-Konfigurator, Winkel 4080L/8080L, Rackschiene 61535 am Teil; bestellen.
5. Steifigkeit mit 8080-Rahmen, Eckverbindungen und Eckstreben neu rechnen.
6. Makro auf den Stand von Frame22 bringen, falls dort von Hand geändert wurde.
7. Rahmen montieren, Platte als Scheibe verschrauben (mind. 20 Senkkopfschrauben), Steifigkeit messen (100 N seitlich).

## Abhängigkeiten zu anderen Baustellen
- **Arm 1 (Halter)**: Fuß als Außenmodul an der Ecke hinten rechts (ADR 0007, Nachtrag), ca. 6,5 kg + 1 kg Nutzlast.
- **Sensorik/KI**: Licht- und Sensorrahmen (`light_frame.py` v2): vier Stützen außen, je 2 Verbinder an Y_oben_* und
  Y_unten_* (y 600..640 und 920..960), kein Bodenkontakt; verdecken Teile des Logo-Drucks auf den Seitenplatten (akzeptiert).
  Lasten des Portals gehen damit in die Seitenholme: bei der Steifigkeitsrechnung berücksichtigen.
- **Stromversorgung**: Netzeingang und Netzteile im Rack hinten, Schutzleiter an Rahmen und ESD-Matte (SAFETY.md).
