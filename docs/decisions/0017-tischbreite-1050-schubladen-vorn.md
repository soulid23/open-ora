# 0017: Tischbreite 1050 mm, Schubladen vorn optional

Status: angenommen (2026-12-07, Vorgabe Julian: „der Tisch soll in aktueller Größe 1050 mm gebaut werden").
Ändert die Breite aus 0006 (1000 x 1000) und 0010 (oberer Rahmen 8080, Platte 920 x 920). Alles andere aus 0006 und 0010 gilt weiter.
Makro: `cad/macros/tisch_8080_motedis.py` v2 (Parameter `FRONT_MODE`), Bohrplan `docs/build-guide/bohrplan_platte_8080.pdf`.

## Kontext
Vorn, wo man sitzt, sollen wahlweise zwei 19"-Schubladen nebeneinander passen, verschraubt an einer gemeinsamen
Mittelstrebe. Bei 1000 mm Breite fehlen dafür rechnerisch etwa 12 mm: Zwei Blenden (2 x 482,6 mm) passen, aber die
Korpusse (je bis 449 mm nach EIA-310) stoßen an die Beine (lichte Weite 920 mm).

## Entscheidung
- **Tisch 1050 x 1000 mm** (Breite x Tiefe), Höhe weiter 780 mm. Der Grundrahmen ist auch ohne Schubladen 1050 breit,
  damit beide Optionen ohne neuen Rahmen nachrüstbar sind.
- **Platte 970 x 920 mm**, 29 Bohrungen, Teilung vorn/hinten gleichmäßig 155 mm (Bohrplan neu, 2026-12-07).
- **Schubladen vorn** (Makro `FRONT_MODE`):
  - `"aus"`: vorn offen, Sitzplatz wie bisher.
  - `"1HE"` (**Standard, Option 1**): je eine 1-HE-Schublade links und rechts unter der Platte, Träger 4040 darunter
    bei z 594,5 bis 634,5 mm. Beinfreiheit 594 mm, Sitzen bleibt möglich.
  - `"voll"` (Option 2, Ausbaustufe): Option 1 und darunter 10 HE bis zu einer Bodenstrebe vorn (z 100 bis 140 mm),
    Aufteilung frei (`LOWER_HE`, Beispiel 4 + 3 + 3). Kein Sitzplatz.
- **Befestigung**: Schienen 20x40 Nut 6 innen an den Beinen (Nutmitte x = 50 / 1000), Mittelstrebe 20x40 liegend
  mit der 40-mm-Fläche nach vorn (Nuten x = 515 / 535), beide Schubladen an ihr verschraubt. Lochabstand 465,0 mm
  (Soll 465,1, Langlöcher der Blenden gleichen aus), lichte Weite je Fach 445 mm (wie das Rack hinten), Fuge
  zwischen den Blenden 2,5 mm, Einbautiefe bis ca. 590 mm (Forex-Wand bei y = 620).

## Folgen
- Zuschnitte: 8080 vorn/hinten 1050, Querstrebe oben 4080 890, Querträger 4040 970 statt 920; neu: Träger vorn 4040
  970 und 3 Stück 20x40 45,5 mm (Option 1), dazu Bodenstrebe vorn 4040 970 und 3 Stück 20x40 454,5 mm (Option 2).
- Profilmasse 43,8 kg mit Option 1 (Grundtisch 42,1 kg, Option 2 45,5 kg). Durchbiegung 500 N Mitte höchstens 0,15 mm.
- Geprüft im Makro für alle drei Modi: 0 Kollisionen, alle Winkel mit Kontakt.
- Stücklisten `bom/tisch_8080_motedis_bom.csv` (Option 1) und `bom/tisch_8080_motedis_bom_voll.csv` (Option 2),
  Motedis-Anfrage `docs/build-guide/anfrage_motedis_tisch_8080.pdf`.
- Der leichte Tisch (`tisch_4080_motedis.py`) und die Alux-Makros bleiben auf 1000 mm, bis sie gebraucht werden.
- Schubladen hinten abstützen, wenn sie schwer beladen werden; 1-HE-Schubladen sind innen nur etwa 3 bis 3,5 cm hoch.
