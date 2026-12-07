# 0016: Modulflächen, Lastklassen und Tischverbund mit Fuge

Status: **vorgeschlagen** (Entwurf 2026-12-07, überarbeitet 2026-12-07 auf Makro `tisch_8080_motedis.py` v2).
Entscheidet nur der Nutzer.
Ergänzt 0009 (Modul-Grundsätze) und 0010 (oberer Rahmen 8080). Konkretisiert `docs/interfaces/module.md`
(Abschnitte 2 bis 4) und schlägt eine Lösung für die offenen Fragen 9, 10 und 11 vor.
Zahlenwerte in diesem Entwurf sind **Zielwerte**, keine Nachweise. Sie werden gerechnet (`frame_stiffness.py`)
und am Tisch gemessen, bevor sie in `schnittstellen.md` übernommen werden.

## Kontext
- Werkzeuge sollen auf den Nutschienen oben sitzen. Schwere oder besonders steife Anbauten sollen an die
  seitlichen Nuten. Trotzdem sollen sich die Tische miteinander verbinden lassen.
- Konflikt: Wenn schwere Module an den Seiten sitzen, können zwei Tische dort nicht direkt aneinanderstoßen.
  Das ist dasselbe Problem wie offene Frage 11 (Lichtrahmen-Stützen außen an den Seiten).
- Grundlage ist **Tisch 8080 v2** (`cad/macros/tisch_8080_motedis.py`, Stand 2026-12-07). Breite 1050 mm ist
  noch nicht als ADR beschlossen (Vorschlag ADR 0017 „Tischbreite 1050 für Schubladen vorn“).
  `schnittstellen.md` nennt noch 1000 × 1000. Dieser Entwurf gilt für beide Breiten; Koordinaten unten für 1050.

### Rahmen nach Makro v2 (Koordinaten: x links→rechts, y vorn→hinten, z ab Boden)
| Teil | Lage | für diese ADR wichtig |
|---|---|---|
| 8080 vorn / hinten | x 0..1050, y 0..80 / 920..1000, z 680..760, **durchgehend** | Außenflächen vorn und hinten über die ganze Breite mit zwei Nutreihen |
| 8080 Seitenholme | x 0..80 / 970..1050, **y 80..920** (840 mm), z 680..760 | Außenfläche links/rechts hat Nuten nur bei y 80..920; an den Ecken (y 0..80, 920..1000) liegen die **Stirnflächen** von 8080 vorn/hinten (Stoßverbinder, keine Nut) |
| Nutreihen oben | äußere Reihe 20 mm vom Rand (frei), innere Reihe 60 mm vom Rand (unter der Platte) | Werkzeugschiene = äußere Reihe |
| Nutreihen außen | z 700 und z 740 (40 mm Abstand) | zwei Reihen = Kräftepaar für Konsolen |
| Platte | 970 × 920 × 18, 40 mm eingerückt (x 40..1010, y 40..960) | äußere Reihe bleibt frei |
| Beine 4040 | x 0..40 / 1010..1050, y 0..40 / 960..1000, z 50..680 | Lastpunkte, Kopplungsstellen |
| unterer Rahmen 4040 | z 505,6..545,6, Seiten und hinten (vorn offen) | Abstützung Klasse S (wie Lichtrahmen) |
| Querstrebe | oben 4080 hochkant und unten 4040, y 600..640 | – |
| Rack hinten | 3 HE, Schienen 2040 Nut 6 zwischen den Trägern, Zugang von hinten | Rückseite nicht zustellen |
| Schubladen vorn (`FRONT_MODE` „1HE“/„voll“) | Schienen 2040 Nut 6 **innen** an den vorderen Beinen, Träger 4040 vorn z 594,5..634,5, Blenden bei y −2..0 von ca. x 41 bis 1009 | Front unter z 680 gehört den Schubladen; Innenseiten der vorderen Beine belegt |

## Leitgedanke
Jede Fläche des Rahmens hat **eine** Aufgabe. Die Schnittstelle wird einmal festgelegt, die Module folgen ihr.
Das Grundgestell wird für kein Modul geändert (0008, 0009).

| Fläche | Nutreihen | Aufgabe | Lastklasse |
|---|---|---|---|
| Oberseite 8080, äußere Reihe (alle vier Seiten) | 1 | **Werkzeugschiene**: Halter, Lupen, Klemmen, Kabelführung | L |
| Außenfläche 8080 vorn | 2 | Sitzplatz und Schubladen: nur flache Teile (Ablage, Kabel, Taster), **nichts unter z 680** | L |
| Außenfläche 8080 links, rechts (y 80..920), hinten | 2 | **Anbauseite**: Konsolen, Ausleger, Lampen | M |
| Lastpunkte: Außenfläche 8080 bis 120 mm neben einem Bein, dazu Außennut des Beins | 2 + Bein | schwere und dynamische Module | S |
| Beine, Außennuten unten (z 50..300) | 1 je Seite | **Kopplung** zum Nachbartisch | reserviert |

Die Kopplung bekommt eigene Stellen. Damit konkurrieren Anbau und Verbund nicht mehr um dieselbe Nut.

Lastpunkte konkret (seitlich): y 80..160 und 840..920 an den Seitenholmen, x 0..160 und 890..1050 vorn und hinten.
Die Ecken selbst (Stirnflächen 8080) sind keine Modulfläche.

Nicht Teil der Modul-Schnittstelle: die Schubladen- und Rackschienen 2040 (Nut 6). Sie tragen nur 19"-Einschübe.

## 1. Gemeinsames Raster
- **Raster 40 mm** in beide Richtungen. Es passt zu den Nutabständen oben (20/60 mm) und seitlich (z 700/740).
- **Modul-Adapterplatte** als einziges Bauteil zwischen Modul und Rahmen:
  - Größe n × 40 mm, Langlöcher Ø 9 im 40-mm-Raster, Nutensteine M8, **Nut 8**.
  - Dieselbe Platte passt oben (eine Reihe) und seitlich (zwei Reihen). Ein Modul kann den Ort wechseln,
    ohne dass ein neuer Adapter nötig ist.
  - Verdrehsicherung: mindestens zwei Nutensteine je Platte, auch in Klasse L.
- Werkzeuge bekommen einen Fuß 40 × 80 mm mit zwei Nutensteinen in einer Reihe. So lassen sie sich an jeder Stelle
  der Werkzeugschiene versetzen.
- Nutensteine für die Werkzeugschiene: einschwenkbar (von oben einsetzbar), damit die Platte dafür nicht ab muss.

## 2. Lastklassen (Zielwerte, Nachweis offen)
| Klasse | Wo | Befestigung | Ziel: Masse | Ziel: Moment am Profil | Beispiele |
|---|---|---|---|---|---|
| **L** leicht | Werkzeugschiene oben, Außenfläche vorn | ≥ 2 × M8 in einer Reihe | ≤ 5 kg | ≤ 10 Nm | Platinenhalter, Lupe, Absaugarm, Kabelkanal, Sensorkopf (A8) |
| **M** mittel | Außenfläche links/rechts/hinten | ≥ 4 × M8 in **beiden** Reihen (Adapter ≥ 80 × 80) | ≤ 15 kg | ≤ 30 Nm | Lampe mit Ausleger, Monitorarm, Messgeräte-Konsole, Spulenhalter |
| **S** schwer | Lastpunkt am Bein oder mit eigener Stütze zum unteren Rahmen | Außenfläche 8080 **und** Bein bzw. unterer Rahmen (wie Lichtrahmen) | nach Nachweis | nach Nachweis | Arm 1 (ca. 26 Nm), Lichtrahmen, Sensorarm, Portal |

Begründung:
- Eine Nutreihe nimmt quer zur Reihe kaum Moment auf. Deshalb ist die Werkzeugschiene oben auf Klasse L begrenzt.
- Zwei Reihen mit 40 mm Abstand bilden ein Kräftepaar. Deshalb trägt die Außenfläche Klasse M.
- Dynamik und Hebel verdrehen den Holm zwischen den Beinen. Deshalb leitet Klasse S die Last direkt in die Beine
  oder den unteren Rahmen. Das entspricht 0009 Punkt 3 („Lasten gehen über die Beine in den Boden“).
- Grenzwerte der Nutensteine (Auszug, Querkraft) aus dem Datenblatt von Motedis (I-Typ Nut 8),
  mit Sicherheitsfaktor nach `docs/normen.md`.

## 3. Tischverbund
### Zwei Arten der Verbindung
| Art | Abstand | Wann | Verbindung |
|---|---|---|---|
| **Stoß** | 0 mm | an dieser Seite nur Klasse L | Koppelplatten an den Bein-Außennuten unten, eine Klammer oben in der Werkzeugschiene beider Tische |
| **Fuge** | **80 mm** | an dieser Seite Klasse M oder S, z. B. Lichtrahmen | **Fugenmodul** zwischen den Tischen (siehe unten) |

**Vorschlag: Fuge 80 mm als Regel und Stoß als Ausnahme.**
- Tischraster nebeneinander (x): 1050 + 80 = **1130 mm** (bei Breite 1000: 1080 mm).
- 80 mm sind genau die zweimal 40 mm, die die Lichtrahmen-Stützen links und rechts außen brauchen.
- Die Schubladen vorn öffnen nach vorn und stören den Verbund nebeneinander nicht.

### Fugenmodul
- Ein Fugenmodul verbindet beide Tische an ihren Beinen (Kopplungsstellen) und am oberen Rahmen.
- Die Fuge ist damit **selbst ein Modul**. Je nach Bedarf gibt es:
  - **Fugenleiste**: Abdeckung bündig mit der Arbeitsfläche, oben mit eigener Werkzeugschiene. Die Fläche wirkt
    durchgehend, und es fällt nichts durch.
  - **Fugensäule**: gemeinsame Stütze für zwei Tische. Sie trägt Klasse-S-Module beider Seiten, z. B. eine
    gemeinsame Lichtrahmen-Stütze. Das löst offene Frage 11.
  - **Fugenkanal**: Kabelkanal für powerCON, Ethernet, Bus und PE zwischen den Tischen.
- Höhenausgleich über die Stellfüße (±15 mm, 0006). Das Fugenmodul wird erst nach dem Ausrichten angezogen.

### Rückseite
- Die Rückseite trägt das Rack (3 HE, Zugang von hinten) mit powerCON, etherCON und Bus. Bei **Rücken an Rücken**
  muss das Rack zugänglich bleiben: Abstand mindestens Kabel plus Hand, z. B. 150 mm (zu prüfen), oder nur seitlich koppeln.
- Vorn ist mit `FRONT_MODE` „1HE“ oder „voll“ **keine** Kopplung möglich (Sitzplatz, Schubladen). Verbund also
  nebeneinander oder Rücken an Rücken mit Abstand.
- Kabel zwischen Tischen laufen im Fugenkanal oder unter dem Rackbereich, nicht frei über den Boden.

### Erdung im Verbund
- Eloxal isoliert. Nutensteine allein sind **keine** zuverlässige PE- oder ESD-Verbindung.
- Jeder Tisch hat seinen Erdungspunkt (hinten links). Ein Fugen- oder Koppelmodul aus Metall bekommt eine eigene
  Schutzleiterverbindung zu **beiden** Tischen, z. B. Krallen-Nutenstein oder Erdungsschraube.
  Bewertung und Messung durch Elektrofachkraft (`SAFETY.md`).

## 4. Draufsicht (schematisch, nicht maßstäblich)
```
            hinten (Rack 3 HE)                          hinten (Rack 3 HE)
   +-----------------------------+  +----+  +-----------------------------+
   |P  S  M  M  M  M  M  M  S   P|  |    |  |P  S  M  M  M  M  M  M  S   P|
   |S  . . . Werkzeugschiene . . S|  | F  |  |S  . . . Werkzeugschiene . . S|
   |M  .                       . M|  | u  |  |M  .                       . M|
   |M  .       Platte          . M|  | g  |  |M  .       Platte          . M|
   |M  .     970 x 920         . M|  | e  |  |M  .     970 x 920         . M|
   |S  . . . . . . . . . . . . . S|  |    |  |S  . . . . . . . . . . . . . S|
   |P  L  L  L  L  L  L  L  L   P|  | 80 |  |P  L  L  L  L  L  L  L  L   P|
   +-----------------------------+  +----+  +-----------------------------+
      vorn (Sitzplatz / Schubladen)              vorn (Sitzplatz / Schubladen)
   |<-------- 1050 -------->|<80>|
   P = Bein mit Kopplungsstellen   S = Lastpunkt   M = Anbauseite   L = nur leicht
   . = Werkzeugschiene (äußere Nutreihe oben)
```

## 5. Woran wir messen, ob es modular genug ist
(ergänzt `module.md` Abschnitt 6)
- Jedes Werkzeug passt mit **einem** Adaptertyp an jede Stelle der Werkzeugschiene.
- Ein Klasse-M-Modul lässt sich von links nach rechts oder hinten umsetzen, ohne neue Teile.
- Zwei Tische lassen sich verbinden oder trennen, ohne ein Modul abzubauen, außer dem Fugenmodul selbst.
- Kein Modul belegt eine Kopplungsstelle und keines ragt vor die Schubladen.

## Folgen (Vorschlag, nicht eingetragen)
- `module.md`: Zonen um Werkzeugschiene, Lastpunkte und Kopplungsstellen ergänzen; Koordinaten auf Breite 1050
  umstellen (nach Annahme von ADR 0017); Belegungsplan prüfen.
- **Lichtrahmen** (Baustelle Sensorik, als offene Frage eintragen): `light_frame.py` v2 ist für den Rahmen 4040 mit
  1000 mm Breite gebaut. Am 8080-Rahmen liegt die hintere Stütze (y 920..960) an der Stirnfläche von 8080 hinten,
  dort gibt es keine Seitennut; außerdem verschieben sich die Stützen auf x −40..0 / 1050..1090.
  Vorschlag: hintere Stützen an den Lastpunkt y 840..920 setzen oder an das Bein hinten.
- **Arm 1**: J1-Achse x = 920 und P0 x = 500 sind auf 1000 mm bezogen; bei 1050 neu festlegen (Baustelle Arm 1).
  Der Fuß hinten rechts liegt am Lastpunkt, das passt. Frage 5 (Konflikt mit Lichtrahmen-Stütze) bleibt.
- `schnittstellen.md` (nach Annahme): Raster 40 mm, Adapterplatte, Lastklassen L/M/S, Fuge 80 mm, Tischraster 1130 mm,
  Kopplungsstellen an den Beinen, Sperrbereich vorn unter z 680.
- CAD: Makros `fugenmodul.py` (Leiste, Säule, Kanal) und `adapter_modul.py`; Kollisionsprüfung mit zwei Tischen nebeneinander.
- Rechnung: Torsion des 8080-Seitenholms (840 mm) bei Klasse-M-Last in Feldmitte; Lastpunkt-Grenze 120 mm prüfen.
- Messung (M3): Klasse-L- und M-Zielwerte am gebauten Tisch.

## Offen
- Fuge als Regel oder Stoß als Regel?
- Zielwerte der Lastklassen bestätigen (Datenblatt Nutenstein Motedis I-Typ Nut 8, Rechnung, Messung).
- Mindestabstand Rücken an Rücken (Rackzugang).
- Bauart der Klammer für den Stoß (oben in der Werkzeugschiene).
- Ob die Fugenleiste die ESD-Fläche fortsetzt (dann eigene Ableitung).
- Abhängig von ADR 0017 (Breite 1050).
