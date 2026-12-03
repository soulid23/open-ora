# Offene Fragen (baustellenübergreifend)

| Nr. | Frage | betrifft | Status |
|---|---|---|---|
| 1 | Höhe und Lage des Kameraportals: Die Säule von Arm 1 ragt ca. 400 mm über die Matte (Version 2) | Sensorik, Arm 1 | offen |
| 2 | Montageort und Bauart des Probers (gespiegelt als Außenmodul hinten links?), Aufteilung der Präsentationszone (Version 2) | Arm 2, Arm 1 | offen |
| 3 | Eckausschnitt 170 x 170 mm hinten rechts in Platte und Matte | Tisch, Arm 1 | erledigt (Außenmodul, ADR 0007 Nachtrag) |
| 4 | README nennt noch 500 x 600 mm, Stand ist 1000 x 1000 (0006) | Doku | erledigt (2026-11-25) |
| 5 | Hintere rechte Stütze des Lichtrahmens (x 1000..1040, y 920..960, seit v2 z 505,6..1460, an Y_oben/Y_unten rechts) sitzt an der Stelle der rechten Wange des Arm-1-Fußes: Stütze versetzen oder gemeinsames Eckmodul. Betrifft erst Version 2 (ADR 0008) | Tisch, Arm 1, Sensorik | offen |
| 6 | Ort des Prüf-/Tastinterface (vorn entfällt das Rack): seitliches Rack außerhalb der Knieräume oder auf der Platte | Tisch, Elektronik, Sicherheit | offen |
| 7 | Welche Normen und Richtlinien gelten für Version 1 (Selbstbau) und später für Bausätze/Geräte? Abgleich der Normenlandkarte mit einer Fachstelle | Sicherheit, alle | offen |
| 8 | Lastannahmen für andere Anwendungen (Anwendungsliste in `docs/interfaces/module.md`): 3D-Drucker, Werkbank, Trockeneinheiten, Schubladen/Schrank (Masse, Wechsel- und Stoßlast, Schwingung, Wärme) | Tisch, Sicherheit | offen |
| 9 | Modul-Schnittstelle des Tisches: Zonen, Belegungsplan, Raster der Befestigungspunkte, zulässige Last je Punkt, Kabelführung, Erdung der Module (Entwurf `docs/interfaces/module.md`) | Tisch, alle Module | offen |
| 10 | Tischverbund: mehrere Tische physisch (Pfosten-Verbinder), elektrisch (powerCON durchschleifen, Absicherung, PE, ESD-Potenzial) und datentechnisch (Ethernet; RS485 oder CAN über RJ45, unverwechselbar zu Ethernet) verbinden | Tisch, Stromversorgung, Elektronik, Sicherheit | offen |
| 11 | Lichtrahmen-Stützen sitzen außen an den Seiten (x -40..0 / 1000..1040): Tische mit Lichtrahmen lassen sich so nicht direkt nebeneinander koppeln. Verbund nur Rücken an Rücken, gemeinsame Stütze oder Stütze als Verbindungsstück? | Tisch, Sensorik | offen |
| 12 | Wechselplatte: Grundsatz festgelegt (ADR 0009, Nachtrag: verschraubt oder Schnellspannsystem; 8 Nutensteine je oberem Holm für bis zu 4 Streben). Offen: Bauart Schnellspanner und Nachweis der Scheibenwirkung, Lage und Profil des Mittelträgers, Plattenstärke für Max4 und Werkbank, Erdungsanschluss der ESD-Platte | Tisch, Sicherheit | teilweise geklärt |
| 13 | Unterbau-Rack-Modul mit 19"-Schubladen: Lage (vorn statt Knieraum, seitlich), Höhe in HE, Kippen bei ausgezogenen Schubladen | Tisch, Sicherheit | offen |
| 14 | Sensorarm (ADR 0012, höchste Priorität): Fuß als Brücke Querstrebe–hinterer Holm mit Distanzhülsen und neuem Bohrplan (Nutzer 2026-11-30). Offen: Lage von Arm 1 (Objekthalter); danach Lichtrahmen anpassen (Sensorschiene im Arbeitsraum); Säule vor dem Rackkasten als Option | Arm Sensor, Arm 1, Sensorik, Tisch | teilweise geklärt |
| 15 | Sensorarm in Version 1 vorziehen (Änderung ADR 0008) oder erster Arm in Version 2? Prober als Werkzeug am Sensorarm oder eigener Arm? | Plan, Arm Sensor, Arm 2 | offen |
| 16 | Sensorarm: SCARA (ADR 0012), Sensorbogen mit festem Zielpunkt (ADR 0013) oder Licht- und Sensorportal XYZ mit RCM-Kopf (ADR 0014)? Rechnung `cad/analysis/bewegung_praezision.py`: Portal 99,5 % der Ansichten eines ATX-Boards, Bogen am steifsten, mit Passmarken alle ca. 6 µm Bildlage | Arm Sensor, Arm 1, Sensorik, Tisch | offen |
| 17 | Alle drei Sensorarm-Varianten (ADR 0012 bis 0014) und der Drehteller (M4b) sind angetriebene Maschinen. Kommen sie in Version 1, gelten Risikobeurteilung, Not-Halt und Steuerungssicherheit (`docs/normen.md` N22 bis N26) schon dort; Maschinenverordnung (EU) 2023/1230 ab 20.01.2027. Not-Halt dann in M5 einplanen? Gilt das für privaten Selbstbau (Fachstelle, Frage 7)? | Sicherheit, Arm Sensor, Sensorik, Stromversorgung, Plan | offen |
| 18 | Produktname für Bausätze und Geräte (ADR 0015): „ORA“ ist in den Klassen 9 und 37 mehrfach als Marke eingetragen (TMview 2026-12-03, u. a. Great Wall Motor, Black & Decker). open-ora bleibt Projektname; Produktname vor dem ersten Verkauf wählen und prüfen (DPMAregister, TMview, ggf. Markenanwalt) | Plan, Sicherheit, Webseite | offen |
| 19 | Lizenzdateien fehlen im Repo: README nennt CERN-OHL-W v2 und Apache-2.0, es gibt aber keine LICENSE-Dateien; auf der Webseite ist die Lizenz nicht genannt | Doku, alle | offen |
