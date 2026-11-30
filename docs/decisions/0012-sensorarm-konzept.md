# 0012: Sensorarm, Konzept (erster Entwurf)

Status: **vorgeschlagen** (Entwurf 2026-11-29, Nachtrag Fuß-Brücke 2026-11-29). Ergänzt `0011` (Sensorkopf, Stufe 3), `0007` (Arm 1) und `0009` (Module).

## Vorgabe des Nutzers (2026-11-29)
- Der **linke Arm wird ein Sensorarm**: Er trägt den Sensorkopf aus ADR 0011.
- **Der Sensorarm hat die höchste Priorität.** Arm 1 (Halter) und der Licht-/Sensorrahmen sind ihm untergeordnet:
  Bei Konflikten um Platz, Befestigung oder Arbeitsraum gibt das andere Modul nach.

## Aufgabe
Der Sensorarm bringt den Sensorkopf (UVC-Kamera, Wärmebild, ToF, optional Laserlinie, ≤ 300 g) in Posen um ein
Objekt in der Präsentationszone (P0 = 500/450, ±100 mm, Oberseite 30 bis 230 mm über der Matte):
- **Draufsicht** (Übersicht, Wärmebild),
- **Schrägsicht** 30 bis 60° aus allen Richtungen außer von vorn (Lötstellen, Bauteilseiten, Gehäuse),
- **Nahaufnahme** mit 150 bis 250 mm Arbeitsabstand,
- **Bahnen für 3D-Scan** (Photogrammetrie mit bekannter Pose je Bild, zusammen mit Drehteller oder Arm 1).

Der Arm berührt nichts. Er muss nicht kräftig sein, aber ruhig stehen und seine Pose genau kennen.
Ziele: Wiederholgenauigkeit ±0,2 mm, absolute Lage des Kopfes nach Hand-Auge-Kalibrierung ±1 mm.

## Entscheidung (Vorschlag)

### 1. Lage: hinten Mitte statt hinten links
`cad/analysis/arm_sensor_sizing.py` prüft 2592 Sensor-Posen (9 Punkte der Zone × 3 Höhen × 4 Neigungen ×
12 Richtungen × 2 Abstände). Posen, bei denen die Kamera vor y = 250 in den Raum der sitzenden Person ragt, zählen nicht:

| Basis | Abstand zu P0 | Glieder 300 + 300 | 350 + 300 | 350 + 350 |
|---|---|---|---|---|
| hinten links (x 80, y 920), Spiegelung Arm 1 | 630 mm | 40 % | 53 % | 65 % |
| **hinten Mitte (x 500, y 960)** | 510 mm | 68 % | 86 % | **93 %** |

Hinten Mitte sieht die Zone symmetrisch von links, rechts und hinten. Von hinten links aus fehlen vor allem die
Ansichten von rechts. Dort stören außerdem der Erdungspunkt (x -3..0, y 974..986, z 607..619) und die hintere
linke Stütze des Lichtrahmens.
**Vorschlag: J1-Achse bei x = 500, y = 960, Glieder 350 + 350 mm.** Bleibt es bei „links“, sind 350 + 350 mm
das Minimum (65 %), und Ansichten von rechts übernimmt Arm 1, indem er das Objekt dreht.
Bild: `docs/images/arm_sensor_arbeitsraum.png`.

Der Kreis der Reichweite endet bei y ≈ 260. Damit kommen weder der Kopf noch der Ellbogen in den Raum der sitzenden Person.

### 2. Kinematik: SCARA mit Hubsäule und 2-Achs-Handgelenk (5 Achsen)
Gleiches Grundprinzip wie Arm 1, aber leichter und ohne J6. Möglichst viele Gleichteile.

| Achse | Funktion | Bereich | Antrieb | Gleichteil Arm 1 |
|---|---|---|---|---|
| J1 | Drehung Säule | ±150° | NEMA17 60 mm, GT2 2-stufig 1:20 | ja |
| Z | Hub | 300 mm (J5 150 bis 450 mm über der Matte) | NEMA17, TR8x2, 2 × MGN12 | ja, längerer Hub |
| J2 | Ellbogen | ±150° | NEMA17 an der Säule, Riemen 1:12 | ja |
| J4 | Gieren | ±200° (Kabel) | NEMA17 kurz, Schnecke 1:30 | ja |
| J5 | Nicken | −10 bis +100° gegen die Senkrechte | NEMA14, Schnecke 1:30 | neu |

- Glieder 350 + 350 mm, Alux 2040 hochkant. Säule 4080.
- Drehung um die Blickachse (J6) entfällt: Das Bild wird in der Software gedreht.
- Z, J4 und J5 sind selbsthemmend. Der Kopf sackt bei Stromausfall nicht ab.
- Sensorkopf an derselben **3-Kugel/3-Nut-Kupplung** wie die Träger von Arm 1. Damit kann später eine Prober-Spitze
  oder ein anderes Werkzeug an den Sensorarm (offen, siehe unten).

### 3. Überschlagsrechnung (Annahmen, `arm_sensor_sizing.py`)
- Masse ca. 5,9 kg ohne Nutzlast; Auslegung Nutzlast 0,5 kg (Kopf 0,3 kg + Kabel + Reserve).
- J5: Lastmoment 0,49 Nm, Antrieb mit Sicherheitsfaktor 2 noch 2,2-fache Reserve.
- J1: 1,1 kgm² ausgestreckt, Motor braucht 0,21 Nm (NEMA17 60 mm nutzbar ca. 0,39 Nm).
- Kippmoment am Fuß ca. 16 Nm (Arm 1: 26 Nm).
- Bildauflösung mit HQ-Sensor und 12-mm-Objektiv: 0,02 mm/px bei 150 mm, 0,03 mm/px bei 250 mm.
- J1-Nachgiebigkeit: Eigenfrequenz ca. 14 Hz, Beruhigung 1 bis 2 s. Deshalb: **anfahren, warten bis ein
  Beschleunigungssensor im Kopf Ruhe meldet, dann kurz belichten** (≤ 2 ms bei hellem LED-Licht).
  Den echten Wert am Aufbau messen.

### 4. Fuß-Modul hinten Mitte
- Deckplatte Alu 12 mm, ca. 200 × 170 mm (x 400..600, y 900..1070), 2 mm über der Matte wie bei Arm 1.
- **Hintere Wange** Alu 10 mm an der Rückseite von X_oben_hinten (8080, beide Nutreihen z 700 und 740),
  dazu senkrechte Schrauben in die äußere Nutreihe der Oberseite (y 980; die Platte endet bei y 960).
  Je M8 mit Nutenstein, von außen abnehmbar (ADR 0009).
- Die Last geht über die Torsion des hinteren 8080-Holms in die Ecken. Rechnung: ca. 0,25 mm am Kopf
  (Torsionsträgheitsmoment angenommen, Alux-Datenblatt prüfen). Falls die Messung mehr zeigt: Stütze 4040 vom Fuß
  zur unteren Rückstrebe (Zone Z8, vor dem Aufbau einplanen).
- J1-Motor **oben** neben dem Lagergehäuse, nicht hinter dem Tisch: Dort liegt die Rack-Blende mit powerCON/etherCON (Z6).

### 5. Elektronik und Daten
- 5 Schrittmotoren mit Absolutgebern am Abtrieb, Endschalter Z und J1, ESP32 wie Arm 1 (ADR 0005).
- Sensorkopf mit USB-Hub (ADR 0011) plus **Beschleunigungssensor** (Ruhe-Erkennung) und ToF (Annäherung).
  Eine USB-3-Leitung und Kleinspannung durch eine Energiekette an Säule und Gliedern.
- Kamera am Arm: **UVC über USB**. Das CSI-Kabel der HQ Camera (300 mm) reicht nicht über den Arm.
  Ein Raspberry Pi am Kopf wäre die Alternative (offen).
- Raspberry Pi 5 am Fuß: Kameras, Bahnplanung, MQTT zu ESP32 und Rechner.

### 6. Kalibrierung und Software
- Referenzfahrt mit Endschaltern und Absolutgebern.
- Hand-Auge-Kalibrierung mit einem ChArUco-Board auf der Platte (OpenCV). Marker auch am Träger von Arm 1.
- Posenbibliothek: Übersicht, Raster für Nahaufnahmen, Orbit (Neigung 30/45/60° × 12 Richtungen) für Photogrammetrie.
  Jedes Bild bekommt die gemessene Pose mit; das macht den 3D-Scan (A12) schneller und genauer.

### 7. Sicherheit (SAFETY.md)
- Not-Aus auf der Motorspannung ist Pflicht, sobald der Arm bewegt wird.
- Geschwindigkeit begrenzen (J1 60°/s, Z 20 mm/s, Kopf ≤ 250 mm/s), Motorstrom begrenzen.
- Kamera-Posen nur hinter y = 250 (Software-Grenze und Achsgrenze J1/J2). ToF im Kopf bremst bei Annäherung.
- Quetschstellen zwischen Säule, Gliedern und Platte abdecken.
- Wärmebild nur an Kleinspannung mit Strombegrenzung (ADR 0011). Sicherheitskonzept nach Maschinenverordnung
  (EU) 2023/1230 vor dem ersten Betrieb.

## Folgen (Vorschläge, Nutzer entscheidet)
- **Lichtrahmen**: Die feste Sensorschiene (z 1393..1413, y 440..460, Kamera-Unterkante z 1358) liegt im
  Arbeitsraum des Arms: Handgelenk bis 450 mm über der Matte plus Glieder darüber ergibt ca. z 1350.
  Vorschlag: Sensorschiene entfällt oder wandert über das LED-Panel; der Sensorkopf sitzt am Arm.
  Bis der Arm läuft, kann der Kopf in M1 auf dem Stativ bleiben. Das LED-Panel (Unterkante z 1423) bleibt.
- **Arm 1**: bleibt hinten rechts, untergeordnet: Der Sensorarm hat in der Präsentationszone Vorrang. Die V2-Aufgabe
  „Sensorkopf-Aufnahme am Arm 1“ geht an den Sensorarm über. Arm 1 mit 350-mm-Gliedern als Gleichteil prüfen.
- **Prober**: bisher gespiegelt hinten links geplant (offene Frage 2). Möglich sind ein Prober-Werkzeug am Sensorarm
  (Werkzeugwechsel über die Kupplung) oder später ein eigener Arm hinten links.
- **Plan**: ADR 0008 hat Arme erst in Version 2. Die höchste Priorität spricht für einen eigenen Meilenstein
  „Sensorarm“ vor Arm 1. Ob er in Version 1 vorgezogen wird, entscheidet der Nutzer.
- **Belegungsplan** (`module.md`): X_oben_hinten außen x 400..600 und Oberseite y 960..1000 für den Sensorarm reservieren.

## Offen
1. Lage bestätigen: hinten Mitte (Vorschlag) oder hinten links.
2. Version: Sensorarm in Version 1 vorziehen oder erster Arm in Version 2.
3. Prober: als Werkzeug am Sensorarm oder eigener Arm.
4. Konkrete USB-Kamera für den Arm (ADR 0011), Kabelführung J4 (±200°).
5. Torsionswert 8080 aus dem Datenblatt, Eckverbindungen; Stütze Z8 ja/nein.
6. Makro `cad/macros/arm_sensor.py` nach dem Muster von `arm_holder.py`: Fuß, Posen, Kollision mit Tisch,
   Lichtrahmen und Arm 1.

## Nachtrag 2026-11-29: Fuß weiter auf den Tisch, durch die Platte in die Querstreben (Prüfung)
Frage des Nutzers: Gewinnt der Arm an Ruhe und Stabilität, wenn er weiter auf den Tisch rückt und durch die
Siebdruckplatte hindurch in die Querstrebe der Rackeinheit verschraubt wird?
Rechnung: `cad/analysis/arm_sensor_lage.py` (Federmodell, Annahmen), Bild `docs/images/arm_sensor_steifigkeit.png`.

| Variante | Posen | Fuß (Kippen) | Kopf gesamt | Eigenfrequenz | Beruhigung |
|---|---|---|---|---|---|
| A außen am hinteren Holm (y 960), 350 + 350 | 93 % | 40 kNm/rad | 149 µm/N | 9 Hz | 1,4 s |
| **B Brücke Querstrebe (y 620) bis hinterer Holm (y 940), J1 bei y 780**, 300 + 300 | **96 %** | 182 kNm/rad | 88 µm/N | 12 Hz | 1,0 s |
| C nur über der Querstrebe (y 620), 300 + 250 | 84 % | 72 kNm/rad | 59 µm/N | 15 Hz | 0,8 s |
| B + Glieder 4040, J2 1:20 | 96 % | 182 kNm/rad | 40 µm/N | 17 Hz | 0,7 s |
| B + 4040 + Klemmung J1/J2 während der Aufnahme | 96 % | 182 kNm/rad | 10 µm/N | 35 Hz | 0,4 s |

Befund:
- **Ja, die Brücke ist besser als außen am Holm**: Der Fuß wird ca. 4-mal steifer, der Kopf insgesamt ca. 40 % steifer,
  und es werden sogar mehr Posen erreicht (96 statt 93 %), weil der Arm näher an der Zone steht.
- **Der Gewinn kommt aber vor allem aus der kürzeren Reichweite** (Glieder 300 statt 350 mm), nicht aus der
  Verschraubung. Der Fuß trägt in allen Varianten nur 1 bis 4 % zur Nachgiebigkeit bei. Es geben vor allem die
  **Antriebe J2 und J1** (Schrittmotor-Haltesteifigkeit über Riemen) und die **Glieder** (2040 hochkant ist waagerecht weich) nach.
- C (nur Querstrebe) ist steifer, sieht aber zu wenig (84 %): Die Säule stünde 170 mm hinter P0 mitten im Bild.
- Korrektur zum Entwurf oben: Mit J2 und den Gliedern liegt Variante A bei ca. 9 Hz, nicht 14 Hz.

Vorschlag (Entwurf):
1. **Fuß als Brücke** auf der Platte über dem Rackkasten: Alu-Grundplatte ca. 200 × 380 mm (x 400..600, y 590..970),
   je 4 × M8 durch die Siebdruckplatte in die obere Nut der Querstrebe 4080 (y 620) und in die innere Nutreihe des
   hinteren 8080 (y 940). Dort bilden Platte, Querstreben, hinterer Holm und die Multiplex-Wände des Rackkastens einen
   geschlossenen Kasten, die steifste Stelle des Tisches.
2. **Alu-Distanzhülsen 18 mm** in den Bohrungen der Platte: Die Grundplatte spannt Metall auf Metall gegen die Profile.
   Das Holz kriecht sonst unter der Vorspannung, die Schrauben verlieren Kraft und der Fuß wird mit der Zeit weicher.
3. **Glieder aus 4040 statt 2040**, J2 mit 1:20 wie J1 (bringt mehr als jede Befestigung).
4. **Klemmung (Bremse) an J1 und J2**, die während der Aufnahme schließt. Erst damit wird der Fuß überhaupt
   maßgeblich und die Brücke zahlt sich voll aus.

Folgen und Konflikte:
- Bohrplan der Platte ändern: Auf der Querstrebe sitzt bei x 500 eine Plattenschraube, am hinteren Holm ebenfalls in
  der inneren Reihe. Die Arm-Schrauben ersetzen dort Plattenschrauben (länger) oder liegen dazwischen.
- Die Platte ist dann nicht mehr ohne Abbau des Arms wechselbar (ADR 0009, Wechselplatte). ESD-Matte bekommt einen
  Ausschnitt um die Grundplatte; die Grundplatte wird mit geerdet.
- Der Arm ist kein Außenmodul mehr (ADR 0009: Arme von außen abnehmbar). Bei Vorrang des Sensorarms vertretbar;
  Abbau bleibt möglich (8 Schrauben von oben).
- Fläche x 400..600, y 590..970 der Arbeitsfläche ist belegt; ein Drucker auf der Platte passt nicht zusammen mit dem Arm.
- Eine Verlängerung der Säule durch den Rackkasten bis zur unteren Querstrebe wäre noch steifer, blockiert aber das Rack.
  Nicht vorgeschlagen.
- Nicht gerechnet: Schwingung des ganzen Tisches. Am Aufbau messen (Beschleunigungssensor im Kopf, Ausschwingen nach einem Stopp).

## Nachtrag 2026-11-30: Analysetisch, Vorgaben des Nutzers und Rechnung
Vorgaben des Nutzers (2026-11-30):
- **Dieser Tisch ist ein Analysetisch.** Er wird hauptsächlich zum Analysieren benutzt; Drucker und andere Werkzeuge
  stehen woanders. **Präzision und gutes Licht** gehen vor Flexibilität. Die Lastfälle Drucker/Werkbank (A2, A5)
  gelten für diesen Tisch nicht.
- **Fuß als Brücke** mit **Distanzhülsen** und **neuem Bohrplan** der Platte: angenommen.
- **Wechselplatte** ist bei diesem Tisch nachrangig.
- **ESD-Matte kleiner**, möglichst ein fertiges Format, das unter den Arbeitsbereich passt.
- Der **Lichtrahmen wird angepasst**, sobald Sensorarm und Objekthalter-Arm (Arm 1) ihre Lage haben.
- Außenmodul: Vielleicht trägt der Lichtrahmen künftig, was außen sitzen soll (zu klären).
- Option: **Säule vor dem Rackkasten**, direkt mit dem Rackkasten verbunden.

### Rechnung (`cad/analysis/arm_sensor_lage.py`, Annahmen)
| Variante | Kopf gesamt | Eigenfrequenz | Beruhigung | Versatz bei 0,5 N (z. B. Kabelzug) |
|---|---|---|---|---|
| A außen am Holm | 149 µm/N | 9 Hz | 1,4 s | 75 µm ≈ 4 px bei 150 mm Abstand |
| B Brücke | 88 µm/N | 12 Hz | 1,0 s | 44 µm ≈ 2 px |
| **D Analysetisch: B + Glieder 4040 + J2 1:20 + Klemmung J1/J2** | **10 µm/N** | **35 Hz** | **0,4 s** | **5 µm ≈ 0,3 px** |
| E wie D + Säule vor dem Rackkasten | 9,6 µm/N | 35 Hz | 0,4 s | 5 µm |

- **Vorschlag: D wird die Grundauslegung des Sensorarms.** Erst damit liegt eine Störung von 0,5 N unter einem Pixel.
- Die **Säule vor dem Rackkasten** macht den Fuß 1,6-mal steifer (182 → 294 kNm/rad), den Kopf aber nur um ca. 4 %.
  In D gibt jetzt die **eigene Säule des Arms** (4080, 450 mm) am meisten nach. Wenn mehr Steifigkeit nötig ist, dort
  ansetzen (8080 oder kürzere Säule), nicht am Fuß. Die Säule vor dem Rackkasten bleibt Option. Wenn sie kommt:
  4040 bei x 500, y 560..600, an Querstrebe oben und unten und an der Kastenfront; als fünfter Fuß mit Justierfuß, erst nach dem
  Ausrichten der vier Tischfüße anziehen. Sie überträgt auch Bodenschwingungen (Schritte) und steht hinten im Knieraum.
- Die Klemmung ist mit 10-facher Steifigkeit gegenüber dem Schrittmotor angenommen. Am Prototyp messen.

### Bohrplan Brücke (Entwurf)
- Grundplatte Alu 15 mm, ca. 200 × 380 mm (x 400..600, y 590..970).
- Je 4 × M8 in die Querstrebe 4080 (y 620) und in die innere Nutreihe des hinteren 8080 (y 940), bei
  **x = 430, 470, 530, 570**. Die vorhandenen Plattenschrauben bei x 500 in beiden Reihen bleiben; die Grundplatte liegt
  darüber (Senkkopf bündig).
- Bohrung in der Siebdruckplatte Ø 14 mm, **Distanzhülse Alu 14 × 8,4 × 18,2 mm** (etwas länger als die Platte, damit
  die Grundplatte auf den Hülsen liegt und nicht auf dem Holz).
- Die 8 Nutensteine M8 **vor dem Auflegen der Platte** einlegen (die Oberseiten sind danach verdeckt).
- Kabeldurchführung für den Arm in der Grundplatte nach hinten (zum Rack).

### ESD-Matte
Fertige ESD-Tischmatten gibt es üblich in 600 × 900 mm (z. B. Weller, Hoffmann, Quadrios), dazu 500 × 650,
550 × 550, 600 × 1200 und Rollenware 610 / 1220 mm breit. DIN-Formate sind unüblich; **600 × 900 entspricht etwa A1**
(594 × 841). A0 (841 × 1189) passt nicht auf die Platte (920 × 920).
- Lage 900 breit × 600 tief: x 50..950, y 40..640. Sie überdeckt die Brücke (y ab 590) um 50 mm.
  **Vorschlag: 600 × 900 mit Ausschnitt ca. 220 × 60 mm hinten in der Mitte** (Messer), oder 550 × 900 von der Rolle.
- Präsentationszone (y 350..550) liegt ganz auf der Matte. Erdung über Druckknopf 10 mm und 1 MΩ an PE (SAFETY.md);
  die Grundplatte des Arms getrennt an PE.

## Nachtrag 2026-11-30: Antriebe und Schwingung (Vorgabe Nutzer), 3D-Modell
- **Vorgabe des Nutzers:** Software gegen Nachschwingen (Input Shaping, Ruhe-Erkennung mit dem Schwingungssensor im Kopf)
  und **Stahlcord-Riemen** an J1/J2 (AT5 16 mm, 1:30, zwei Stufen, große Scheiben am Gelenk).
- **Korrektur:** Die Rechnungen oben (Varianten A bis E) haben die Riemen als ideal steif angenommen. Mit Riemen im Modell
  (`cad/analysis/arm_sensor_vergleich.py`) sind schmale GT2-Riemen das weichste Glied (ca. 1600 µm/N am Kopf);
  mit Stahlcord und 1:30 ca. 37 µm/N, mit Rechteckrohr und Säule 8080 ca. 31 µm/N, mit Klemmung ca. 8 µm/N.
  Vergleichsdokument: https://claude.ai/artifact/3XW21MZFuTRUqzyJa3dhC2
- **3D-Konzeptmodell:** `cad/macros/arm_sensor.py` (baut Tisch 8080 + Brücke, Distanzhülsen, ESD-Matte 600 × 900 mit
  Ausschnitt, Säule 8080, Glieder Rechteckrohr 80 × 40 × 3, Stahlcord-Riemen J1/J2, Handgelenk, Sensorkopf mit IMU,
  Beispielpose über P0); speichert `cad/frame/OpenORA_Sensorarm.FCStd`, Bilder `docs/images/arm_sensor_konzept_*.png`.
  0 Kollisionen mit dem Tisch. Platzhalter, keine Fertigungsmaße.

## Nachtrag 2026-11-30: Variante Zahnrad-Getriebe und gedruckter Arm (Wunsch Nutzer)
- **Modell:** `cad/macros/arm_sensor_zahnrad.py` (startet `arm_sensor.py` mit `DRIVE = "zahnrad"`, `LINKS = "druck"`).
  J1: Getriebekasten auf der Brücke, Stirnräder Modul 1,5 (15/60, 16/120 → 1:30), Motor stehend.
  J2: Getriebekasten auf dem Oberarm am Ellbogen, Modul 1 (15/60, 16/120), Motor kopfüber, Hohlwelle 30 mm in 2 × 6006.
  Glieder 100 × 60 gedruckt (PETG oder PA-CF), Getriebekästen gedruckt. Kaufteile: `bom/arm_sensor_zahnrad_druck_bom.csv`.
  Datei `cad/frame/OpenORA_Sensorarm_zahnrad_druck.FCStd`, Bilder `docs/images/arm_sensor_konzept_zahnrad_druck_*.png`.
- **Rechnung** (`arm_sensor_vergleich.py`, Stufen G1 bis G4): Zahnräder am Gelenk ca. 18 kNm/rad (Motor bestimmt),
  steifer als Stahlcord (J1 13,6 / J2 8,3). Kopf: PETG-Glieder 22 µm/N, PA-CF 19 µm/N, mit Klemmung 9 µm/N.
- **Haken:** Zahnspiel. Bei 0,1 mm Flankenspiel je Eingriff ergibt das am Kopf bis 0,4 mm (J1) + 0,7 mm (J2) Umkehrspiel,
  also 20 bis 55 Pixel. Pflicht: letztes Rad spielarm (verspanntes, geteiltes Rad) oder Vorspannung (Feder),
  dazu Absolutgeber am Abtrieb und Posen immer aus derselben Richtung anfahren.
- Weitere Punkte: Das Stahlrad 120 Z am Ellbogen wiegt massiv ca. 1 kg; ein ausgespartes Rad senkt die Masse am Ellbogen.
  Gedruckte Lagersitze und Achsabstände kriechen und dehnen sich mit der Wärme: Lagersitze mit Passung nacharbeiten oder Alu-Lagerplatten.
  Gedruckte Glieder sind in Schichtrichtung schwächer; Rippen und Druckrichtung beachten.
