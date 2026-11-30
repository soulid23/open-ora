# 0013: Sensorbogen statt Gelenkarm (Entwurf)

Status: **vorgeschlagen** (Entwurf 2026-11-30). Alternative zu ADR 0012 (Sensorarm als SCARA). Gesetzt sind nur der Tisch
8080 (ADR 0010) mit seiner Steifigkeit und die vorhandene Tischplatte; alle übrigen Annahmen sind neu gedacht
(Auftrag des Nutzers: „entwickle den Arm, den du brauchst, um arbeiten zu können“).

## Was ich zum Arbeiten brauche
Die Auswertung (Bilder, Wärmebild, 3D aus vielen Ansichten) braucht weniger einen beweglichen Arm als einen
**genau bekannten Blick auf einen Punkt**:
1. Ansichten eines Objekts aus vielen Richtungen: von oben, schräg 30 bis 80°, ringsum außer von vorn (Sitzplatz).
2. Für jedes Bild die **genaue Pose** der Kamera, ohne Rechnen über fünf Gelenke. Dann lassen sich Ansichten
   überlagern, Wärmebild und Foto verbinden und 3D-Modelle direkt rechnen.
3. **Ruhe**: Der Kopf steht nach einem Stopp in einem Bruchteil einer Sekunde unter einem Pixel (0,02 mm bei 150 mm).
4. **Gleiches Licht** in jeder Pose: Ringlicht am Objektiv (kreuzpolarisiert gegen Spiegelungen auf Lötstellen),
   dazu das Raumlicht von oben, das der Arm nicht verdecken soll.
5. Nahaufnahmen mit 150 bis 250 mm Abstand und Fokus-Stapel für Bauteildetails.
6. Sicherheit vor der sitzenden Person: kleine bewegte Massen, keine Bewegung im Raum vor dem Objekt.

## Entscheidung (Vorschlag): Sensorbogen
Ein Kugelkoordinaten-Roboter mit festem Zielpunkt (Remote Center of Motion), wie ein Goniometer:

| Achse | Bauart | Bereich | Antrieb und Messung |
|---|---|---|---|
| A Azimut | Wagen mit Stahl-V-Rollen auf einem **C-Ring** (Alu 12 mm, Radius 360 bis 440, um die Tischmitte), vorn 90° offen | 270° | Stahlcord-Riemen AT5 als Omega-Antrieb, Magnetband auf dem Ring |
| E Elevation | Wagen auf einem **Viertelbogen** (Radius 420, Kastenprofil aus zwei Alu-Blechen) | 0 bis 80° gegen die Senkrechte | Stahlcord-Riemen als Omega-Antrieb, Magnetband am Bogen |
| R Abstand | Linearachse zum Zielpunkt hin | 150 bis 250 mm | Trapezspindel (selbsthemmend); zugleich Fokus |

- **Der Kopf zeigt durch die Geometrie immer auf den Zielpunkt.** Die Pose folgt direkt aus (A, E, R); keine inverse Kinematik.
- **Antrieb und Messung am großen Radius:** Riemen und Magnetband liegen bei 400 mm Radius, der Kopf sitzt näher an der Achse.
  Fehler und Nachgiebigkeit des Antriebs werden dadurch am Kopf kleiner statt größer (beim SCARA umgekehrt: 30-mm-Scheibe, 360-mm-Hebel).
  1 µm Auflösung des Magnetbands am Ring sind 2,5 µrad, am Kopf ca. 0,5 µm.
- **Kein Zahnspiel:** Omega-Riemen sind spielfrei.
- Zielpunkt in der Tischmitte (x 500, y 500), 100 mm über der Matte; das Objekt kommt mit dem Objekthalter (Arm 1) oder
  einem Ständer dorthin. Weitere Punkte auf dem Objekt über das Bildfeld (ca. 130 mm bei 250 mm Abstand) oder indem
  der Objekthalter das Objekt verschiebt.
- Ring auf 7 Distanzhülsen 20 mm über der Platte (durch die ESD-Matte), mit der Platte verschraubt; Bogenscheitel
  540 mm über der Matte, unter dem Lichtrahmen-Panel (683 mm).

## Rechnung (`cad/analysis/sensor_bogen.py`, Annahmen)
| | Sensorbogen | SCARA Riemen (S4) | SCARA Zahnrad (G2) |
|---|---|---|---|
| Nachgiebigkeit am Kopf | 3 µm/N (45°), 9 µm/N (von oben) | 31 µm/N | 19 µm/N |
| Eigenfrequenz | 53 bis 90 Hz | 20 Hz | 21 Hz |
| Beruhigung mit Input Shaping | ca. 0,14 s | 0,38 s | 0,36 s |
| Umkehrspiel | keins (Riemen) | keins | bis 1,1 mm ohne Gegenmaßnahme |
| Pose aus | 3 Achsen direkt | 5 Gelenke | 5 Gelenke |

Schwächste Stelle ist der Bogen beim Blick von oben (Wagen am Scheitel, langer Hebel): 7 µm/N. Abhilfe bei Bedarf:
breiteres Kastenprofil oder ein Gegenbogen.

## Was der Sensorbogen nicht kann
- Er schaut nur auf **einen** Punkt. Freie Bahnen (unter eine angehobene Platine, in ein Gehäuse hinein) gehen nicht.
  Der Objekthalter wendet und kippt das Objekt; zusammen decken beide das ab.
- Der Ring belegt einen Streifen (r 360 bis 440) auf der Platte; vorn bleibt 90° offen für Hände und Werkzeug.
- Der Objekthalter muss in den Ring greifen, ohne den Bogen zu treffen: Sperrsektor für den Bogen, wo Arm 1 einfährt,
  oder Arm 1 setzt das Objekt auf einen Ständer und zieht sich zurück.
- Kabel über 270° Azimut: Schleppkette außen am Ring oder Kabelspirale.

## Folgen
- ADR 0012 (SCARA) bleibt als Alternative stehen, bis der Nutzer entscheidet.
- Lichtrahmen: Panel bleibt oben, die Sensorschiene entfällt (der Kopf sitzt am Bogen).
- Modell: `cad/macros/sensor_bogen.py` → `cad/frame/OpenORA_Sensorbogen.FCStd`, Bilder `docs/images/sensor_bogen_*.png`.

## Offen
- Entscheidung Sensorbogen oder SCARA (offene Frage 16).
- V-Rollen-Bahn: Alu-Laserteil mit Fase oder gekaufte Ringsegmente (z. B. Kreisführungen); Zuschnitt Ring Ø 880 in Teilen.
- Zusammenspiel mit Arm 1 (Sperrsektor, Ständer).
- Prototyp: Bogen und Elevationswagen zuerst, Steifigkeit und Ausschwingen messen.
