# Status: sicherheit

## Ziel
Der Aufbau ist sicher zu bauen und zu benutzen und erfüllt die einschlägigen Normen mit Reserve. Konstruktion,
Prüfung und Dokumentation sind so angelegt, dass eine Konformitätsbewertung (CE) später möglich ist (ADR 0008).

## Aktueller Stand (2026-12-03)
- Grundregeln in `SAFETY.md`: Netzseite nur durch Elektrofachkraft, Netzspannung nur hinten im Rack,
  Prüfinterface nur Kleinspannung, Schutzleiter an allen leitenden Teilen, ESD-Matte über 1 MΩ an Erde.
- Grundsatz „Normen von Anfang an“ beschlossen (ADR 0008).
- **Normenlandkarte `docs/normen.md` angelegt (Entwurf)**: Rechtsrahmen je Fall (Selbstbau, Antrieb, Bausatz, Gerät),
  27 Anforderungen N01 bis N27 mit Quelle und Ausgabe, Grenzwert, Zielwert (Vorschlag), Nachweis und Meilenstein,
  Fragenliste für die Fachstelle.
- Ausgaben geprüft: ESD-Norm jetzt DIN EN IEC 61340-5-1:2025-06; DIN VDE 0701-0702 ist zurückgezogen
  (ersetzt durch DIN EN 50678 / VDE 0701 und DIN EN 50699 / VDE 0702), `SAFETY.md` angepasst.
- Befund: Jede Variante des Sensorarms (ADR 0012 bis 0014) und der Drehteller (M4b) sind angetriebene Maschinen.
  Kommen sie in Version 1, greifen Risikobeurteilung, Not-Halt und Steuerungssicherheit schon dort
  (Maschinenverordnung (EU) 2023/1230 ab 20.01.2027). Neue offene Frage 17.
- Grenzwerte, die nur im Normtext stehen (EN 527-2, EN 1730, EN 12464-1), sind noch nicht eingetragen.

## Entscheidungen (Verweise auf docs/decisions/)
- `0008-version1-modularer-tisch-normen.md` (angenommen, Grundsätze). Die Vorgabentabelle dort nennt noch
  DIN VDE 0701-0702; maßgeblich ist jetzt `docs/normen.md`.

## Offene Fragen
- Welche Vorgaben gelten für Version 1 als Selbstbau und welche erst für Bausätze oder Geräte (offene Frage 7)?
  Fragenliste in `docs/normen.md`, Abschnitt 4.
- Not-Halt schon in Version 1? Hängt an offener Frage 17 (Antriebe in Version 1).
- Wärme im Unterbau (Trockeneinheiten, Netzteile) gegen Forex und Elektronik (offene Frage 8), Zielwert N18.
- Zielwerte N01, N04, N09, N18 bestätigen (Nutzer).

## Nächste Schritte
1. Normtexte EN 527-2:2016+A1:2019, EN 1730:2012 und EN 12464-1:2021 einsehen (Bibliothek, Normen-Auslegestelle)
   und Grenzwerte in `docs/normen.md` eintragen; vor M3 nötig.
2. Prüfungen für M3 als Prüfliste schreiben (N01 bis N07, N09, N10): Aufbau, Gewichte, Kraftmesser, Messgerät für Rg.
3. Fachstelle wählen und Fragen aus `docs/normen.md` Abschnitt 4 stellen (offene Frage 7).
4. Sobald offene Fragen 15/16 entschieden sind: Risikobeurteilung für das gewählte Sensorarm-Konzept beginnen (N22).

## Abhängigkeiten zu anderen Baustellen
- **Tisch**: Standsicherheit, Festigkeit, ESD, Lastannahmen für weitere Anwendungen (N01 bis N11).
- **Stromversorgung**: Netzseite, Schutzleiter, RCD, Abnahme durch Elektrofachkraft (N12 bis N17, N23, N25).
- **Sensorik/KI**: Licht, photobiologische Sicherheit, Laser, Kopffreiheit, Antriebe des Portals (N08, N19 bis N26).
- **Elektronik**: Not-Halt-Kreis und sicherheitsbezogene Steuerung (N23, N24).
- **Arm 1 / Arm 2** (Version 2): Maschinenverordnung (EU) 2023/1230, Not-Halt, Geschwindigkeit, Quetschstellen (N22 bis N26).
