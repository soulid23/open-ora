# 0016: Modulflächen, Lastklassen und Tischverbund mit Fuge

Status: **vorgeschlagen** (Entwurf 2026-12-07, überarbeitet 2026-12-07 auf Makro `tisch_8080_motedis.py` v2;
Nachtrag 2026-12-07 abends: Fuge oben offen statt durchgehendem Fugenträger, Vorgabe Julian, siehe Abschnitt 3 und 6).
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
  seit 2026-12-07 beschlossen (ADR 0017), `schnittstellen.md` ist angepasst. Koordinaten unten für 1050.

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

### Fuge oben offen (Nachtrag 2026-12-07)
- **Vorgabe:** In der Fuge muss z. B. ein Lampenarm montiert werden können, der an die Seitenflächen der Tische
  geschraubt wird. Ein durchgehender Fugenträger 80x80 (erster Entwurf) deckt beide Seitenflächen über die ganze Länge
  ab und entfällt deshalb.
- Die Seitenflächen der 8080-Seitenholme (y 80..920, Nutreihen z 700 und 740) bleiben in der Fuge **frei**.
  Verbunden wird nur an Stellen, die keine Seitenfläche belegen: Fugensäulen vorn und hinten an den Beinen,
  Beinlaschen oder Spannklammern an den Stirnseiten der Beine, oben flache Laschen über die Fuge.
- **80 mm reichen** für ein Teil, das an beide Seitenflächen geschraubt wird: 2 × 8 mm Schenkel + 8 mm Schraubenkopf
  + ca. 35 mm für den kurzen Schenkel des Innensechskants SW 6 = ca. 60 mm; 20 mm Reserve. 60 mm Fuge wären zu eng.
- **Fugenkonsole** (U-Bügel 80 × 80, Schenkel 8 mm, Steg 12 mm unter z 680) mit senkrechter Hülse für einen
  Lampen-, Lupen- oder Monitorarm (Zapfen Ø 12, Maß am Arm prüfen). Je 4 × M8 in beiden Nutreihen an Tisch A und B,
  verschraubt von innen. Sie hängt an zwei Tischen und ist damit steifer als ein Anbau an einer Seite.
  Sie lässt sich an jede Stelle der Fuge setzen, außer unter die Laschen oben (y 100..140, 480..520, 860..900).
- **Gedruckte Fugenkonsole** (Standard im Makro, `KONSOLE_MAT = "druck"`): Schenkel 12 mm, Steg 16 mm, Hülse Ø 36,
  Rippe über den Steg; STL `cad/stl/tischverbund_fugenkonsole.stl`, gedruckt wie eingebaut (Steg auf dem Bett),
  PETG-CF oder PA-CF. Schrauben sitzen 14 mm von den Enden, damit der Schlüssel an der Hülse vorbeikommt
  (im Makro geprüft). Budget gedruckt: 2 × 12 + 8 + 35 = 67 mm < 80 mm. Zapfen des Arms als `ZAPFEN_D` (Standard 12, am Arm messen).

### Fugenmodul
- Ein Fugenmodul verbindet beide Tische an ihren Beinen (Kopplungsstellen) und am oberen Rahmen.
- Die Fuge ist damit **selbst ein Modul**. Je nach Bedarf gibt es:
  - **Fugenkonsole**: Halter für Arme und Leuchten (siehe oben).
  - **Fugenleiste**: Abdeckstücke bündig mit der Arbeitsfläche, mit Ausschnitt dort, wo eine Fugenkonsole sitzt.
    Die Fläche wirkt durchgehend, und es fällt nichts durch.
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

## 6. Verbinder (Entwurf 2026-12-07, Makro `cad/macros/tischverbund.py`)
Grundregel: Zwei Tische werden **nie zwischen aneinanderliegenden Flächen** verschraubt (dort kommt kein Werkzeug hin),
sondern mit **Flachverbindern über eine dritte Fläche**: oben über die Werkzeugschienen, vorn und hinten über die
Stirnseiten der Beine. Alle Löcher im 40-mm-Raster, M8 mit einschwenkbaren Nutensteinen Nut 8, Langlöcher 9 × 14
quer zur Fuge (±2,5 mm Ausgleich).

**Keine Laschen von unten:** In der unteren äußeren Nut der 8080-Seitenholme (20 mm vom Rand) steckt die
Forex-Seitenwand (`tisch_8080_motedis.py`). Eine Lasche unter dem Rahmen würde sie durchschneiden.

| Teil | Maß | Löcher | Stoß | Fuge | sitzt auf |
|---|---|---|---|---|---|
| Lasche oben, 2 Loch | 80 × 40 × 6, Alu | 2 | 3 | – | äußere Nutreihe oben A und B, y 120 / 500 / 880 |
| Lasche oben, 2 Loch lang | 160 × 40 × 6, Alu | 2 | – | 3 | A und B, über die offene Fuge (v4) |
| Beinlasche, 4 Loch | 76 × 120 × 8, Alu | 4 | 4 | – | Stirnseite Bein A und B, vorn und hinten, z 140..260 und 560..680 |
| Beinlasche, 8 Loch | 156 × 120 × 8, Alu | 8 | – | 4 | Bein A, Fugensäule (2 Reihen), Bein B |
| ~~Fugenträger~~ | entfällt (v4) | – | – | – | deckte die Seitenflächen ab; Fuge bleibt oben offen |
| Fugenkonsole | U-Bügel 80 × 80, Schenkel 8, Steg 12, Hülse Ø 30 / 12,5 | 8 | – | nach Bedarf | Seitenflächen A und B, z 700/740; Schlüsselraum SW 6 im Makro geprüft |
| Fugensäule | 4080 × 710 (z 50..760), y 0..40 und 960..1000, mit 2 Stellfüßen | – | – | 2 | steht frei, gehalten von den Beinlaschen oder Klammern; hinten bis 1410 lang als gemeinsame Lichtrahmen-Stütze (`SAEULE_HINTEN_H = 1460`) |

- Laschen oben liegen bei z 760..766, also unter der Plattenoberkante (780), und füllen genau den Raum zwischen den
  Platten (Stoß 80 mm, Fuge 160 mm). Bei der Fuge überbrücken sie die offenen 80 mm mit je einem Loch in A und B.
- Beinlaschen enden 2 mm neben den Schubladenblenden (x ≤ 1008,85); Schubladen samt Auszug bleiben frei.
- Prüfung im Makro (v4): **0 Kollisionen** mit Rahmen, Platte, Forex, Schubladen und Auszugsraum, dazu der
  Schlüsselraum SW 6 an allen 8 Schrauben der Fugenkonsole; **alle Löcher auf einer Nutmitte** einer Längsfläche
  (Stoß 22, Fuge 46 mit Laschen, 16 mit Klammern). Rahmen dort vereinfacht als Quader.
  Bilder: `docs/images/tischverbund_fugenkonsole{,_nah}.png`.
- Stücklisten: `bom/tischverbund_stoss_bom.csv`, `bom/tischverbund_fuge_bom.csv`.
  Bilder: `docs/images/tischverbund_{stoss,fuge}{,_vorn,_hinten}.png`.
- Erdung: Laschen sind wegen Eloxal keine Schutzleiterverbindung; eigene PE-Verbindung A–B (Elektrofachkraft).
- Die hintere Fugensäule sitzt bei y 960..1000 (nicht 920..960 wie `light_frame.py` v2). Das umgeht die Stirnfläche
  des hinteren 8080 (Abschnitt Folgen, Lichtrahmen).

### 6b. Gedruckte Spannklammer (Entwurf 2026-12-07, `VERBINDER = "klammer"`)
Prinzip wie Podestverbinder im Bühnenbau: zwei Backen und eine Schraube. Schraubenkopf und Mutter liegen versenkt
in den Backen (Stand v3, 2026-12-07): nichts steht über, nichts hakt an Kleidung oder Kabeln.
Die Backe ist **neu für Nut 8 (Motedis I-Typ)** entwickelt, Maße aus `P40L_N8_I.stp`
(Nutöffnung 8,0, Lippe ca. 4,5, Hohlraum 20 breit bis ca. 8 tief).

- **Backe** 34 × 24 × 60 mm, Außenkanten gerundet R 3 (Anlagefläche bleibt plan), mit **Hakensteg**: Steg 4,5 mm breit, 5 mm tief, Haken 3 mm hinter der Lippe der
  Nachbarseite. Einsetzen: gerade in die Nut stecken (um 3,5 mm zur Gegenseite versetzt), dann zur Nachbarseite
  schieben. Der Zug der Stange wirkt genau in diese Richtung, die Backe kann unter Spannung nicht herausrutschen.
  Ohne Spannung zurückschieben und abnehmen. Backe A und B sind **dasselbe Teil** (um 180° gedreht).
- **Sechskanttasche** SW 13,3, 13 mm tief, auf der Außenseite jeder Backe, Spitze nach oben (druckt ohne Stützen).
  In Backe B hält sie die Mutter ISO 4032 M8 verdrehsicher, in Backe A liegt darin der Kopf der Zylinderschraube
  DIN 912 M8 (Ø 13). Anziehen mit Innensechskant SW 6 von der Seite von Backe A.
- **Sitz:** Stirnseiten der Beine, vorn und hinten, je zwei Klammern (Unterkante z 150 und 540; oben unter dem
  Schubladen-Auszug ab z 634,5). Bei `FRONT_MODE = "voll"` nur hinten.
- **Eine Backe für alle Spaltbreiten**, nur die Distanz und die Stangenlänge ändern sich:
  | Spalt | Distanz zwischen den Beinen | Zugstange |
  |---|---|---|
  | 0 mm (Stoß) | keine | DIN 912 M8 × 60 |
  | 10 mm (Schmalfuge) | gedrucktes Distanzstück 10 × 40 × 60 | DIN 912 M8 × 70 |
  | 80 mm (Fuge) | Fugensäule 4080 | DIN 912 M8 × 140 |

  Das Schraubenende steht 1,5 bis 6 mm über die Mutter, bleibt aber in der Tasche.
- Ohne Scheibe drücken Kopf und Mutter direkt auf den Kunststoff (ca. 70 bzw. 90 mm²). Deshalb nur **handfest,
  ca. 2 Nm** (ca. 1,3 kN, Flächenpressung ca. 15 bis 20 MPa). Mehr Moment drückt den Kunststoff ein.
  Werkzeuglos geht es mit einer Sterngriffschraube M8 statt DIN 912; deren Griff steht dann über.
- **Druck:** PA-CF (ASA für Muster), Druckrichtung z = Steglänge, Steg und Haken voll gefüllt.
  STL: `cad/stl/tischverbund_backe_nut8.stl`, `cad/stl/tischverbund_distanz_10.stl`.
- **Prüfung im Makro** gegen den echten Nutquerschnitt: 0 Kollisionen in allen drei Spaltbreiten;
  Einsetzweg frei; in Endlage greift der Haken nach ca. 0,6 mm Auszug hinter die Lippe.
- **Grenzen:** Die Klammer zieht zusammen und richtet seitlich aus. Höhenversatz und Verdrehen hält sie nur über
  Reibung (Steg gleitet in der senkrechten Nut). Für Tische mit Arm, Drucker oder anderen bewegten Modulen
  zusätzlich die Laschen oben oder eine Beinlasche je Seite. Kunststoff kriecht: nach einigen Tagen nachziehen.
- Rechnung (Überschlag, PA-CF): Haken bei 1,5 kN Zug ca. 20 MPa Biegespannung, Steg ca. 22 MPa. ASA nur für Muster.
- Stücklisten: `bom/tischverbund_{stoss,schmal,fuge}_klammer_bom.csv`.
  Bilder: `docs/images/tischverbund_klammer_*.png`.

### 6c. Schmalfuge 10 mm
- Last ändert den Spalt praktisch nicht (Torsion Seitenholm ca. 0,03 mm bei 30 Nm, seitlich ca. 0,1 mm bei 50 N).
- 1 mm ist nicht einstellbar (Toleranzen Zuschnitt, Rahmen, Stellfüße) und lässt keinen Anbau zu.
- 10 mm: flache Winkel bis 8 mm mit Senkschrauben DIN 7991 für Geräte, die **über die Arbeitsfläche** ragen
  (Lampe, Monitorarm, Lupe). Nicht für Lichtrahmen (Flachstahl 8 × 40 seitlich ca. 54-mal weicher als 4040).
- Gedruckte Laschen und Streifen sind möglich (Lochabstand über die Schmalfuge 50 mm). An der Arbeitsfläche nur
  ESD-fähiges Filament.

### 6d. Rack-Fuge 19" (Vorschlag 2026-12-08, Makro `cad/macros/tischverbund_rackfuge.py`, nicht entschieden)

Dritte Fugenbreite neben Stoß/Schmalfuge und Fuge 80: zwischen zwei Tischen entsteht ein vollwertiges 19"-Fach.

- An die Außenseiten der Beine auf der Verbindungsseite kommen Schienen 2040 (Nut 6, 20-mm-Fläche nach vorn bzw. hinten),
  wie bei den Schubladen vorn (ADR 0017). Lochmitten bei x = W + 10 (Tisch A) und X_B − 10 (Tisch B).
- **Fuge zwischen den Beinen 485,1 mm**, Lochabstand 465,1 mm (EIA-310), lichte Weite 445,1 mm (gleiche Schubladen wie vorn),
  nutzbar 12 HE von der unteren Querstrebe bis unter den oberen Rahmen. Gesamtbreite zwei Tische: 2585 mm.
- Verbindung: oben je ein 8080 vorn und hinten über die Fuge (setzt den oberen Rahmen fort, Winkel 80; Anschluss im Detail
  noch offen, im Modell vereinfacht), unten je ein 4040 vorn und hinten unter den Schienen. Die 19"-Blenden vorn und hinten
  wirken zusätzlich als Scheiben (Flucht, Abstand), sind aber nicht die einzige Verbindung.
- Platte im Spalt 565,1 × 920, bündig mit den Tischplatten: eine durchgehende Arbeitsfläche.
- Belegung frei: Schubladen, Fachböden, Geräte, Anschlussblenden (powerCON/etherCON, D-Format) – die Fuge wird zur
  Strom- und Datenverbindung zwischen den Tischen (vgl. Fugenkanal OO-VB-031; Netzseite nur durch Elektrofachkraft).
- Nachteil: oben geschlossen, kein Platz für Lampenarme in der Fuge (dafür Fuge 80 oder Seitenflächen).
- Prüfung im Modell (08.12.): 0 Kollisionen gegen beide Tische (Tisch 8080 v2, FRONT_MODE "1HE"). Bilder
  `docs/images/rackfuge_iso.png`, `rackfuge_hinten.png`.

### 6e. Stoß mit 19"-Blenden (Idee Julian 2026-12-08, Makro `cad/macros/tischverbund_blende.py`, nicht entschieden)

Tische direkt aneinander (Abstand 0); 19"-Normblenden übernehmen die Verbindung vorn und hinten.

- **Verbinder innen (Standard ab 08.12. abends, `BEIN = "innen"`), Vorgabe Julian: von außen nicht sichtbar, Front frei.**
  Drei Motedis-Verbinderplatten 78 × 156 × 5 (8-Loch 40er) je Stoß:
  - vorn: auf der Rückseite der beiden Vorderbeine (y 40..45), z 304..460 – zwischen Eckstrebe (bis 294,5) und
    Winkel der Querstrebe Y_unten (ab 469,6); Löcher x = W ± 20 in den Beinnuten. Von vorn durch die Beine verdeckt.
  - hinten: gespiegelt auf der Vorderseite der Hinterbeine (y 955..960).
  - oben: unter beiden Querholmen 8080 (z 675..680), mittig y 422..578, Löcher x = W ± 20 in den Bodennuten.
    In genau diesen Nuten sitzen die Forex-Seitenwände → **am Stoß entfallen die Forex-Seitenwände** (innen ohnehin unsichtbar).
  - Bewertung: drei Anschlusspunkte, nicht auf einer Linie (vorn unten, hinten unten, oben Mitte), je Tisch 12 × M8.
    Beide Tische stehen auf eigenen Beinen direkt am Stoß; die Verbindung hält nur Lage und Bündigkeit. Abschätzung:
    Rutschlast je M8 mit Nutenstein ≥ 1 kN → ≥ 12 kN je Tischseite gegen wenige 100 N Gebrauchslast. Reicht.
    Platten vorn/hinten halten die Höhe an den Beinen, die obere hält Querversatz vorn/hinten und die Mitte bündig.
  - Prüfung im Modell: 0 Kollisionen. Schema `docs/images/stoss_innen_schema.png`.
  - Folge: Laschen oben (OO-VB-001) und U-Blende vorn sind nicht mehr nötig, U-Blende bleibt reine Optik-Option.
- **Beine außen (Option, `BEIN = "platte"`):** je Seite zwei **Motedis „Verbinderplatte Alu gelasert 78x156x5 8-Loch 40er“**
  (ab 3,70 € netto, Shop-Kategorie Verbinderplatten), mittig auf dem Stoß x = W ± 39, vorn auf y −5..0, hinten auf D..D+5.
  Lochbild 2 × 4 im 40er-Raster: x = W − 20 / W + 20 trifft genau die Frontnuten beider Beine, z im Abstand 40.
  Obere Platte z 469..625 (unter dem Träger der Schubladen), untere z 140..296. Je Platte 8 × M8 (DIN 912 + Nutenstein),
  zusammen 4 Platten / 32 Schrauben je Stoß. **Kein Bohren**, Kaufteil, ersetzt Beinlaschen und 2-HE-Blende.
  Lochdurchmesser im Modell Ø 8,5 angenommen – am Datenblatt prüfen.
- **Beine (Optik-Option, `BEIN = "blende2he"`):** 2-HE-Blende (88,1 × 482,6, Stahl 2 mm) hochkant auf die Fronten beider Beine am Stoß (zusammen 80 mm breit),
  z 142,4..625 (unter dem Träger der Schubladen). Je Blende 6 × M8 in die Nuten der Beine, x = W − 20 / W + 20 (40 mm),
  z 151,1 / 383,7 / 616,2. Die Normlöcher einer 2-HE-Blende (Abstand 76,2) passen nicht → **Löcher Ø 8,5 selbst bohren**
  (gedruckte Bohrlehre als Montagehilfe) oder Blende ohne Löcher bzw. Flachstahl 88 × 482. Ersetzt die Beinlaschen.
- **Oben:** 1-HE-U-Blende Adam Hall RACK U PAN 01 (87221STL, 483 × 44,5, Stahl 1,5, U 10 tief) **liegend quer über den
  Stoß** auf der Front der 8080, vorn und hinten. Lochbild laut Adam-Hall-Zeichnung: je Ohr **zwei Langlöcher 10 × 6,5**,
  31,8 übereinander, links/rechts 466 auseinander. Die Nutreihen der 8080-Front liegen 40 auseinander (z 700/740), daher
  trifft **nur ein Loch je Ohr** eine Nut: obere Löcher auf z = 740 (233 mm links/rechts vom Stoß, M6, ohne Bohren),
  Blende z 701,85..746,35 ganz auf der 8080-Front, untere Löcher bleiben frei. Einbau mit den U-Schenkeln nach außen
  (flache Seite liegt auf), sonst 8-mm-Distanzscheiben unter den Ohren. Nur 2 Schrauben je Blende: ergänzt die Laschen
  oben (bündige Platte), ersetzt sie nicht.
- Hochkant ist eine 1-HE-Blende ungeeignet: 44,5 breit deckt nur ein Bein, Lochabstand 31,8 passt nicht auf die 40 mm
  zwischen den Beinnuten.
- Prüfung im Modell (08.12.): 0 Kollisionen; U-Blende berührt nur die beiden 8080. Bilder `docs/images/stoss_blende_*.png`.
- Prüfung Verbinderplatten (08.12.): 0 Kollisionen, Platten liegen nur auf den Beinfronten (x 1011..1089 bei W = 1050),
  frei von Schubladenträger (bis x 1014 liegt er hinter der Beinfront) und Eckstreben. Bild `docs/images/stoss_platten_iso.png`.
- Offen: Lochdurchmesser der Motedis-Platte; Lage der U-Schenkel und Ohrbreite an der Adam-Hall-Zeichnung prüfen; Kraft je Schraube rechnen.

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
- CAD: Verbinder für Stoß und Fuge in `cad/macros/tischverbund.py` (Abschnitt 6). Offen: Fugenkanal, bündige Abdeckleiste, `adapter_modul.py`; Prüfung gegen das volle Makro `tisch_8080_motedis.py` (Winkel, Eckstreben).
- Rechnung: Torsion des 8080-Seitenholms (840 mm) bei Klasse-M-Last in Feldmitte; Lastpunkt-Grenze 120 mm prüfen.
- Messung (M3): Klasse-L- und M-Zielwerte am gebauten Tisch.

## Offen
- Fuge als Regel oder Stoß als Regel? (Mit offener Fuge spricht mehr für die Fuge: dort sitzen Arme und Leuchten.)
- Zielwerte der Lastklassen bestätigen (Datenblatt Nutenstein Motedis I-Typ Nut 8, Rechnung, Messung).
- Mindestabstand Rücken an Rücken (Rackzugang).
- Verbinder (Abschnitt 6): Blechstärken und Schraubenlängen am Teil prüfen; einschwenkbarer Nutenstein Motedis Nut 8 auswählen; Lasten der Laschen rechnen.
- Ob die Fugenleiste die ESD-Fläche fortsetzt (dann eigene Ableitung).
- Abhängig von ADR 0017 (Breite 1050).
