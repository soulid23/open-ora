# Normenlandkarte open-ora

Baustelle: **Sicherheit**. Status: **Entwurf** (2026-12-03), Informationsstand `0aa05a5`.
Grundlage: ADR 0008, Abschnitt 3 „Normen von Anfang an“. Abgleich mit einer Fachstelle steht aus (offene Frage 7).

> **Kein Rechtsrat.** Welche Vorgaben im Einzelfall gelten, hängt davon ab, ob und wie etwas in Verkehr gebracht wird
> (Selbstbau für den eigenen Gebrauch, Bausatz, fertiges Gerät). Das klärt eine fachkundige Stelle.
> Zielwerte in dieser Datei sind **Vorschläge** der Baustelle Sicherheit, bis der Nutzer sie bestätigt.

## Aufbau dieser Datei
1. Rechtsrahmen: welche Verordnung oder Richtlinie greift in welchem Fall.
2. Anforderungen (N01 bis N27): je Zeile Quelle mit Ausgabe, Grenzwert, eigener Zielwert, Nachweis, Stand.
3. Nachweise je Meilenstein.
4. Fragen an die Fachstelle.
5. Quellen und Pflege.

Spalte **Stand**: `offen` (noch nichts getan), `Wert fehlt` (Norm muss eingesehen werden), `Ziel vorgeschlagen`,
`nachgewiesen` (Rechnung oder Messung liegt vor, mit Verweis).
Spalte **V**: Version, in der die Anforderung zuerst greift (1, 2 oder **B** = erst bei Bausatz/Gerät).

Normentexte sind kostenpflichtig. Grenzwerte, die nur im Normtext stehen, sind hier als `aus Norm` markiert und werden
eingetragen, sobald die Norm vorliegt (Bibliothek, Normen-Auslegestelle, Fachstelle). **Keine Werte aus dem Gedächtnis.**

---

## 1. Rechtsrahmen

| Fall | Was greift (Vorschlag, durch Fachstelle zu prüfen) | Bemerkung |
|---|---|---|
| Version 1, Tisch + Licht/Sensorik **ohne Antriebe**, eigener Gebrauch | Keine CE-Pflicht erwartet; Normen dienen als Messlatte (ADR 0008). Elektrische Anlage: Errichtung und Prüfung durch Elektrofachkraft (`SAFETY.md`). | Normen trotzdem mit Reserve erfüllen, damit der Weg zu B offen bleibt. |
| Version 1 **mit Antrieben** (Sensorportal ADR 0014, Sensorbogen ADR 0013, SCARA ADR 0012, Drehteller M4b) | **Maschine** im Sinne der Maschinenverordnung (EU) 2023/1230, gilt ab **20.01.2027** (bis dahin Maschinenrichtlinie 2006/42/EG). Nach Auskunft von Arbeitsschutzstellen fallen auch Maschinen für den Eigengebrauch darunter. | **Wichtig für Plan und offene Fragen 15/16**: Ein bewegtes Portal oder ein Arm in Version 1 zieht Risikobeurteilung, Not-Halt und Steuerungssicherheit in Version 1 vor. Ob das für einen privaten Selbstbau gilt, klärt die Fachstelle. Neue offene Frage 17. |
| Version 2, Arme | Maschinenverordnung (EU) 2023/1230 | wie oben, dazu Normen für Roboter |
| **B**: Bausatz an Verbraucher | Produktsicherheitsverordnung (EU) 2023/988 (GPSR), seit 13.12.2024; ggf. Niederspannungs-, EMV-, Funkanlagenrichtlinie, RoHS, ElektroG | Hersteller ist, wer unter eigenem Namen anbietet (open-ora.de). |
| **B**: fertiges Gerät mit 230 V | Niederspannungsrichtlinie 2014/35/EU, EMV-Richtlinie 2014/30/EU, RoHS 2011/65/EU, ElektroG (WEEE); mit Antrieb Maschinenverordnung | CE-Kennzeichnung, technische Unterlagen, Betriebsanleitung |
| **B**: Gerät mit Funk (WLAN/Bluetooth an Pi 5, ESP32) | Funkanlagenrichtlinie 2014/53/EU; Cybersicherheit nach Delegierter Verordnung (EU) 2022/30 seit 01.08.2025 (Normreihe EN 18031), wird zum **11.12.2027** aufgehoben und durch den Cyber Resilience Act abgelöst | Eingebaute Funkmodule mit eigener CE reichen nicht automatisch für das Gesamtgerät. |
| Software (Apache-2.0) | Cyber Resilience Act (EU) 2024/2847: frei verfügbare, **nicht kommerziell** bereitgestellte Open-Source-Software ist ausgenommen. Bei Verkauf von Geräten oder Bausätzen mit digitalen Elementen: Meldepflichten seit 11.09.2026, alle Pflichten ab 11.12.2027 | Sobald ORA Bausätze verkauft, ist die Firmware Teil eines Produkts mit digitalen Elementen. |
| 3D-Drucker, Messgeräte, Netzteile (zugekauft) | CE des jeweiligen Herstellers | Unsere Aufgabe: Aufstellung nach Herstelleranleitung (Lüftung, Abstände), nicht verändern. |

---

## 2. Anforderungen

### 2.1 Mechanik Tisch (Baustelle Tisch)

| ID | Anforderung | Quelle (Ausgabe) | Grenzwert | Zielwert (Vorschlag) | Nachweis | betrifft | V | Stand |
|---|---|---|---|---|---|---|---|---|
| N01 | Standsicherheit (Kippen bei Last am Rand, seitliche Kraft) | Anforderungen: DIN EN 527-2:2019-07 (EN 527-2:2016+A1:2019), Büro-Arbeitstische, als Messlatte; Prüfverfahren: DIN EN 1730:2013-01 (EN 1730:2012) | aus Norm | Prüfung bestanden mit **1,5-fachen** Prüfkräften; **ungünstigste Ausstattung**: Lichtrahmen/Portal montiert, Schubladen ausgezogen, Drucker am Rand | Messung M3 (Kraftmesser, Gewichte), Bericht | Tisch | 1 | Wert fehlt |
| N02 | Festigkeit Platte und Rahmen (statische Last, Stoß) | DIN EN 527-2:2019-07; DIN EN 1730:2013-01 (u. a. vertikale Stoßprüfung) | aus Norm | Normlast × 1,5 ohne bleibende Verformung; Auslegungsfall Drucker QIDI Max4 **46,5 kg** (schnittstellen.md) zusätzlich als Dauerlast | Rechnung `cad/analysis/frame_stiffness.py`, Messung M3 | Tisch | 1 | Wert fehlt |
| N03 | Dauerhaltbarkeit (wiederholte Last, Wechsellast Drucker) | DIN EN 527-2:2019-07; DIN EN 1730:2013-01 | aus Norm | Normzyklen bestanden; Verschraubungen ohne Lockern nach Druckbetrieb (Sichtprüfung, Drehmoment) | Messung, Wiederholungsprüfung nach 100 h Druck | Tisch | 1 | Wert fehlt |
| N04 | Durchbiegung Platte | keine Norm gefunden; eigene Anforderung (ADR 0006, 0009) | – | ≤ 2 mm bei 500 N in Feldmitte (Vorschlag) | Rechnung (Streifenmodell ADR 0006), Messung Messuhr | Tisch | 1 | Ziel vorgeschlagen |
| N05 | Seitensteifigkeit, Schwingung (Kamera auf schwingendem Tisch) | eigene Anforderung ADR 0014: Aufnahme erst unter 2 µm Schwingung | 2 µm (eigene Vorgabe) | Drucker und Kamera nicht gleichzeitig auf einer Platte oder Schwingung im Betrieb gemessen < 2 µm | Messung IMU (ADR 0014), Rechnung f1 | Tisch, Sensorik | 1 | Ziel vorgeschlagen |
| N06 | Konstruktive Sicherheit: Kanten, Ecken, Quetsch- und Scherstellen, Profilenden | DIN EN 527-2:2019-07, Abschnitt 4.4 | aus Norm | alle Profilenden mit Abdeckkappen; Kanten entgratet; keine Fingerfangstellen an Schubladen und Wechselplatte | Sichtprüfung, Prüfliste | Tisch | 1 | Wert fehlt |
| N07 | Kippen bei ausgezogenen Schubladen (Unterbau-Rack-Modul) | DIN EN 1730:2013-01 (Standsicherheit); offene Frage 13 | aus Norm | kein Kippen mit allen Schubladen ausgezogen und beladen, Tisch leer | Messung | Tisch | 1 | offen |
| N08 | Kopffreiheit unter Lichtrahmen/Portal | keine Norm gefunden; eigene Anforderung (status/sensorik-ki.md) | – | Unterkante vorderer Ausleger so, dass Aufstehen ohne Anstoßen möglich ist, oder Ausleger gepolstert und markiert; Wert festlegen | Maß am Modell, Probe | Sensorik, Tisch | 1 | offen |

### 2.2 ESD (Baustelle Tisch, Sicherheit)

| ID | Anforderung | Quelle (Ausgabe) | Grenzwert | Zielwert (Vorschlag) | Nachweis | betrifft | V | Stand |
|---|---|---|---|---|---|---|---|---|
| N09 | Widerstand Arbeitsfläche (ESD-Matte, ESD-Platte) gegen Erde | DIN EN IEC 61340-5-1 (VDE 0300-5-1):**2025-06** (IEC 61340-5-1:2024), ersetzt Ausgabe 2017-07 | Rg < 1 · 10⁹ Ω | **1 · 10⁶ Ω ≤ Rg ≤ 1 · 10⁸ Ω** (Faktor 10 Reserve; untere Grenze durch 1-MΩ-Widerstand nach `SAFETY.md`) | Messung nach IEC 61340-2-3 (Widerstand gegen Erde), bei Abnahme und nach jedem Plattenwechsel | Tisch, Sicherheit | 1 | Ziel vorgeschlagen |
| N10 | Erdungspunkt (EBP) für Handgelenkband, Module, Nachbartisch | DIN EN IEC 61340-5-1:2025-06 | aus Norm | Erdungspunkt hinten links (module.md) zugänglich, beschriftet; Durchgang zu PE gemessen | Messung | Tisch, Sicherheit | 1 | Wert fehlt |
| N11 | ESD-Potenzial im Tischverbund | DIN EN IEC 61340-5-1:2025-06; offene Frage 10 | aus Norm | gemeinsamer Bezug aller verbundenen Tische, kein Ausgleichsstrom über Datenleitungen | Messung | Tisch, Stromversorgung | 1 | offen |

### 2.3 Elektrik (Baustelle Stromversorgung, Sicherheit)

| ID | Anforderung | Quelle (Ausgabe) | Grenzwert | Zielwert (Vorschlag) | Nachweis | betrifft | V | Stand |
|---|---|---|---|---|---|---|---|---|
| N12 | Errichtung und Erstprüfung der Netzseite | DIN VDE 0100-600 (Ausgabe prüfen) | aus Norm | Abnahme durch Elektrofachkraft vor erster Inbetriebnahme | Prüfprotokoll (privat, `open-ora-assets/pruefprotokolle`) | Stromversorgung | 1 | offen |
| N13 | Prüfung nach Änderung und Wiederholungsprüfung | **DIN EN 50678 (VDE 0701):2021-02** und **DIN EN 50699 (VDE 0702):2021-06**; ersetzen DIN VDE 0701-0702:2008-06 | aus Norm (Schutzleiterwiderstand, Isolationswiderstand, Ableit-/Berührungsstrom) | Messwerte mit Abstand zum Grenzwert, Fachkraft legt fest; Wiederholung nach jeder Änderung der Netzseite | Prüfprotokoll | Stromversorgung, Sicherheit | 1 | Wert fehlt |
| N14 | Schutzleiter an allen leitenden Teilen (Rahmen, Frontplatten, Portal, Module) | `SAFETY.md`; Normbezug über N12/N13 | aus Norm | jedes neue Modul mit Metallteilen: Durchgang zu PE gemessen; pulverbeschichtete Teile mit Zahnscheiben | Messung, Prüfliste je Modul | alle | 1 | offen |
| N15 | Fehlerstromschutz (RCD) | DIN VDE 0100-Reihe (Ausgabe prüfen) | aus Norm | RCD nach Vorgabe Elektrofachkraft, Funktion bei Abnahme geprüft | Prüfprotokoll | Stromversorgung | 1 | offen |
| N16 | Netzteile und Labornetzgerät | Herstellerkonformität (z. B. EN 62368-1 oder EN 61010-1, Ausgabe je Gerät) | – | nur Geräte mit CE und Ausgang SELV; keine selbst gebauten Netzteile; Testplatinen nur über strombegrenzte Versorgung | Datenblatt in Stückliste | Stromversorgung, Sensorik | 1 | Ziel vorgeschlagen |
| N17 | Steckverbinder nach Bemessungsdaten, Netz und Kleinspannung unverwechselbar | `SAFETY.md` (Herstellerdatenblätter) | Datenblatt | Netz nur powerCON hinten; XLR/D-Serie nur < 50 V | Stückliste, Sichtprüfung | Stromversorgung, Elektronik | 1 | Ziel vorgeschlagen |
| N18 | Wärme berührbarer Teile und Forex-Verkleidung | Forex erweicht ab ca. 70 bis 80 °C (ADR 0006); Norm für Oberflächentemperaturen noch zu bestimmen | 70 °C (Material) | **≤ 50 °C** an Forex und berührbaren Teilen im Dauerbetrieb (Trockner, Netzteile, Drucker) | Messung mit dem eigenen Wärmebild nach 2 h Volllast | Tisch, Stromversorgung | 1 | Ziel vorgeschlagen |

### 2.4 Licht und optische Strahlung (Baustelle Sensorik)

| ID | Anforderung | Quelle (Ausgabe) | Grenzwert | Zielwert (Vorschlag) | Nachweis | betrifft | V | Stand |
|---|---|---|---|---|---|---|---|---|
| N19 | Beleuchtungsstärke, Gleichmäßigkeit, Blendung, Farbwiedergabe am Arbeitsplatz | DIN EN 12464-1:2021-11 (Tabellenwert für Feinmontage/Elektronik einsehen) | aus Norm | Tabellenwert auch in der **Ecke** des Arbeitsfelds; CRI ≥ 90, flimmerfrei (status/sensorik-ki.md). Abschätzung bisher: ca. 2200 lx Mitte Matte, ca. 800 lx Ecke | Messung Luxmeter, 9 Punkte | Sensorik | 1 | Wert fehlt |
| N20 | Photobiologische Sicherheit LED-Panel, Ringlicht, Lupenleuchten | DIN EN 62471 (VDE 0837-471):2009-03; Ergänzung IEC 62471-7 (2023) für sichtbares Licht | Risikogruppen aus Norm | **Risikogruppe 0 (frei)** im Arbeitsabstand für alle Lichtquellen | Herstellerangabe im Datenblatt; ohne Angabe nicht verbauen | Sensorik | 1 | Ziel vorgeschlagen |
| N21 | Laser: ToF-Sensor, Laserlinie (M4b) | DIN EN 60825-1 (VDE 0837-1):2022-07 (IEC 60825-1:2014 + A11:2021) | Klassen aus Norm | ToF **Klasse 1**; Laserlinie bevorzugt Klasse 1, höchstens Klasse 2 | Herstellerangabe, Kennzeichnung | Sensorik | 1 | Ziel vorgeschlagen |

### 2.5 Bewegte Teile (Sensorportal, Drehteller, Arme)

Greift, sobald etwas angetrieben bewegt wird, also je nach Entscheidung zu offenen Fragen 15/16 **schon in Version 1**.

| ID | Anforderung | Quelle (Ausgabe) | Grenzwert | Zielwert (Vorschlag) | Nachweis | betrifft | V | Stand |
|---|---|---|---|---|---|---|---|---|
| N22 | Risikobeurteilung vor dem Bau | Maschinenverordnung (EU) 2023/1230 ab 20.01.2027 (vorher 2006/42/EG); Verfahren EN ISO 12100 (Ausgabe prüfen) | – | Risikobeurteilung als Datei im Repo, je Antrieb und Betriebsart | Dokument | Arm, Sensorik, Sicherheit | 1/2 | offen |
| N23 | Not-Halt, unabhängig von Software und ESP32 | EN ISO 13850 (Ausgabe prüfen); `SAFETY.md` | aus Norm | Not-Halt trennt Antriebsenergie in Hardware, vom Sitzplatz erreichbar | Funktionsprüfung, Prüfprotokoll | Stromversorgung, Elektronik | 1/2 | offen |
| N24 | Sicherheitsbezogene Steuerung (Not-Halt-Kreis, Endschalter, Kraft-/Strombegrenzung) | DIN EN ISO 13849-1:2023-12 (EN ISO 13849-1:2023) | erforderlicher PL aus Risikobeurteilung | PLr bestimmen; Ziel eine Stufe Reserve, wo mit Standardbauteilen machbar | Rechnung (z. B. SISTEMA), Validierung | Elektronik, Sicherheit | 1/2 | offen |
| N25 | Elektrische Ausrüstung der Maschine | EN 60204-1 (Ausgabe prüfen) | aus Norm | Netzseite nach N12 bis N15; Antriebe nur Kleinspannung | Prüfprotokoll | Stromversorgung | 1/2 | offen |
| N26 | Quetsch- und Scherstellen, Geschwindigkeit, Sicherheitsabstände (Brücke über den Händen, ADR 0014) | EN ISO 13857, EN ISO 13854 (Ausgaben prüfen); für Arme EN ISO 10218 (Ausgabe prüfen) | aus Norm | Kraft und Geschwindigkeit so begrenzt, dass Einklemmen der Hand unkritisch ist, oder Sperrzone vorn mit Sensor | Messung Kraft/Geschwindigkeit, Risikobeurteilung | Arm, Sensorik | 1/2 | offen |

### 2.6 Inverkehrbringen (erst bei Bausatz oder Gerät)

| ID | Anforderung | Quelle | Zielwert (Vorschlag) | V | Stand |
|---|---|---|---|---|---|
| N27 | Konformitätsbewertung, technische Unterlagen, Anleitung, Kennzeichnung, Cybersicherheit, Entsorgung | GPSR (EU) 2023/988; 2014/35/EU; 2014/30/EU; 2014/53/EU mit (EU) 2022/30 und EN 18031; RoHS 2011/65/EU; ElektroG; CRA (EU) 2024/2847 | Unterlagen dieser Datei so führen, dass sie als technische Unterlagen weiterverwendet werden können | B | offen |

---

## 3. Nachweise je Meilenstein

| Meilenstein | Nachweise | Bemerkung |
|---|---|---|
| M1 KI-Test provisorisch | N16 (Testplatinen nur strombegrenzt), N20 (Leuchte im Testaufbau) | kein Antrieb, keine Netzarbeiten |
| M3 Tisch steht | N01 bis N07, N09, N10 | Normen 527-2 und 1730 vorher beschaffen |
| M4 Licht und Sensorik | N08, N18, N19, N20, N21; bei Portal mit Antrieb zusätzlich N22 bis N26 **vor** dem ersten Verfahren | siehe offene Frage 17 |
| M4b 3D-Scan | N21 (Laserlinie), N22/N23 für den Drehteller (Schrittmotor) | Drehteller mit kleiner Kraft: Risikobeurteilung kurz halten |
| M5 Elektrik | N12 bis N15, N17, N23 | Abnahme Elektrofachkraft |
| V2 Arme | N22 bis N26 | |
| B Bausatz/Gerät | N27 | erst nach Fachstelle |

---

## 4. Fragen an die Fachstelle (offene Frage 7)

Mögliche Stellen: IHK-Beratung Produktsicherheit/CE, eine Prüfstelle (z. B. TÜV, VDE-Institut), für Arbeitsschutzfragen
die zuständige Arbeitsschutzbehörde. Vorher klären, ob die Beratung kostenlos ist.

1. Fällt ein **privat gebauter und privat genutzter** Tisch mit motorisiertem Sensorportal (XYZ, Schrittmotoren,
   Kleinspannung) unter die Maschinenverordnung (EU) 2023/1230? Was gilt, wenn das Nebengewerbe ihn nutzt?
2. Ist ein offener Bauplan (CERN-OHL-W) ohne Verkauf von Teilen ein „Inverkehrbringen“? Ab wann (Teilesatz, Bausatz,
   Fertiggerät) wird der Anbieter Hersteller?
3. Welche Produktnorm ist für den Tisch die passende Messlatte: EN 527-2 (Büro-Arbeitstische), EN 12521 (Tische im
   Wohnbereich) oder eine Norm für Werkbänke/Labortische?
4. Welche Prüfnorm gilt für die Netzseite eines selbst gebauten Geräts: DIN VDE 0100-600, DIN EN 50678 (VDE 0701) oder
   eine Gerätenorm (EN 61010-1, EN 60204-1)?
5. Reicht für Bausätze mit Raspberry Pi und ESP32 die CE der Module, oder braucht das Gesamtgerät eine eigene Bewertung
   nach Funkanlagenrichtlinie und ab 11.12.2027 nach CRA?
6. Sind die Zielwerte dieser Datei (insbesondere N01, N09, N18) als „mit Reserve“ ausreichend?

---

## 5. Quellen und Pflege

- Ausgaben geprüft am 2026-12-03 über die Kataloge von DIN Media / DIN, VDE Verlag, EUR-Lex und Veröffentlichungen
  von IHK, DGUV und KomNet NRW (Recherche der Baustelle Sicherheit).
- Neue Ausgaben gegenüber ADR 0008: ESD-Norm jetzt **2025-06**; **DIN VDE 0701-0702 ist zurückgezogen**
  (ersetzt durch DIN EN 50678 / VDE 0701 und DIN EN 50699 / VDE 0702).
- Normen ohne geprüfte Ausgabe sind mit „Ausgabe prüfen“ markiert.
- Pflege: Jede neue Anforderung bekommt eine ID (fortlaufend, nie neu vergeben). Wird ein Zielwert von mehreren
  Baustellen genutzt, steht er zusätzlich in `docs/interfaces/schnittstellen.md`. Bei Nachweis: Stand auf
  `nachgewiesen` und Verweis auf Rechnung, Messbericht oder Baubericht.
