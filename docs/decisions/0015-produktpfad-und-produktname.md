# 0015: Produktpfad – offenes Projekt und Angebot, eigener Produktname

Status: **vorgeschlagen** (Entwurf 2026-12-03, Projektleitung). Ergänzt ADR 0008 (Abschnitt 3 „Normen von Anfang an“)
und `docs/normen.md` (Fälle **B**). Informationsstand `ea53ae3`.

## Kontext
- open-ora soll zweigleisig laufen: als **offener Werkstatttisch** zum Nachbauen und später als **Angebot**
  (Bausatz oder geprüftes Gerät). Bisher gibt es dafür keine Entscheidung, nur die Fälle **B** in `docs/normen.md`.
- CERN-OHL-W und Apache-2.0 erlauben auch anderen, den Tisch nachzubauen und zu verkaufen. Ein Vorsprung entsteht
  nicht durch Geheimhaltung, sondern durch geprüfte Qualität, Prüfprotokoll, Dokumentation und Unterstützung.
- **Markenlage** (Recherche TMview, 2026-12-03, Suche „ORA“, Ämter DE/EU/WIPO, Klassen 9 und 37): „ORA“ ist in diesen
  Klassen mehrfach eingetragen, u. a. Great Wall Motor (EU 2021, Klasse 9; „GWM ORA“ EU 2021, Klassen 9, 12, 35, 37),
  Black & Decker (EU 2014, Klassen 7, 9), Ora Inc. (EU 2017, Klassen 9, 42), Gyack S.A.S. „Orâ“ (EU 2008, Klassen 9,
  11, 37), NOVOVITAE (EU 2026, u. a. Klassen 9, 37). Marken gelten 10 Jahre ab Anmeldung und sind beliebig oft
  verlängerbar; nach 5 Jahren Nichtbenutzung können sie für die betreffenden Waren verfallen.
- Kein Rechtsrat. Die Bewertung der Markenlage gehört zu einem Markenanwalt, die Produktsicherheit zur Fachstelle
  (offene Frage 7).

## Entscheidung (Vorschlag)

### 1. Zwei Gleise, ein Stand
- **Gleis A – offen:** Der Tisch bleibt ein offenes Projekt. Konstruktion, Stücklisten, Code und Entscheidungen
  stehen vollständig im Repo (CERN-OHL-W / Apache-2.0).
- **Gleis B – Angebot:** Angeboten wird nur, was aus einem **freigegebenen Stand von Gleis A** entsteht (Git-Tag,
  z. B. `v1.0`). Keine geschlossene Produktvariante. Was am Produkt anders ist, fließt als Änderung in Gleis A zurück.
- Gleis B beginnt erst, wenn Version 1 gebaut, gemessen und dokumentiert ist (M3, M4, M5 und die Nachweise in
  `docs/normen.md` Abschnitt 3).

### 2. Name
- **open-ora** bleibt der Name des offenen Projekts (Repo, Webseite, Dokumentation).
- Für **verkaufte Bausätze oder Geräte** wird **vor dem ersten Verkauf** ein eigener Produktname gewählt und
  markenrechtlich geprüft (DPMAregister, TMview, bei Unklarheit Markenanwalt). Zusatz auf Produkt und Webseite:
  „basiert auf open-ora“.
- Bis dahin wird open-ora nicht als Produktbezeichnung auf Typenschild, Verpackung oder Angebot verwendet.

### 3. Angebotsstufen (Reihenfolge nach Aufwand und Risiko)
| Stufe | Inhalt | Was neu greift (siehe `docs/normen.md`) |
|---|---|---|
| B0 | Interesse sammeln: Hinweis auf der Webseite, Kontakt per E-Mail, kein Formular | nichts Neues (Datenschutz bleibt einfach) |
| B1 | Bausatz Tisch, nur Mechanik (Profile zugeschnitten, Platte gebohrt, Druckteile, Schrauben) | GPSR (EU) 2023/988, Anleitung, Kennzeichnung; N01 bis N08 als Nachweis |
| B2 | Licht- und Sensorrahmen als Zubehör, **ohne Antrieb** | zusätzlich EMV, RoHS, ElektroG; mit WLAN/Bluetooth Funkanlagenrichtlinie und EN 18031, ab 11.12.2027 CRA |
| B3 | Tisch fertig montiert und geprüft | Prüfprotokoll je Gerät, technische Unterlagen, Konformitätserklärung |
| B4 | Ausführungen **mit Antrieb** (Sensorportal, Drehteller, Arme) | Maschinenverordnung (EU) 2023/1230, N22 bis N26 |

### 4. Prüfung und Rückverfolgbarkeit
- Jedes angebotene Teil bekommt eine Seriennummer nach dem Schema `RA-JJMM-TYP-NNN` (z. B. `RA-2612-AUD-001`);
  `TYP` ist ein Kürzel je Produkttyp.
- Je Gerät ein Prüfprotokoll (Sichtprüfung, Funktion, Stromaufnahme, Kurzschluss, Verpolschutz, Dauerlauf,
  Temperatur, Mechanik, EMV-Vorabmessung, Firmware-Stand).
- Prüfprotokolle, Kunden- und Auftragsdaten liegen **nicht** im öffentlichen Repo, sondern privat
  (`open-ora-assets/pruefprotokolle`, wie in N12 vorgesehen) mit Sicherung außer Haus.
- Das Prüfverfahren selbst (Ablauf, Grenzwerte je Produkttyp) ist Teil von Gleis A und liegt im Repo.

### 5. Webseite
- Zwei klar getrennte Wege: **„Selbst bauen“** (Pläne, Stücklisten, GitHub) und **„Fertig oder als Bausatz“**
  (in Stufe B0 nur „in Vorbereitung, Interesse per E-Mail“).
- Mit Beginn von B1: Impressum mit Gewerbeangaben, AGB, Widerrufsbelehrung, Produktangaben nach GPSR,
  bei B2 die WEEE-Registrierungsnummer.

### 6. Gewerbe
- Angeboten wird über ein Gewerbe des Nutzers, getrennt vom bestehenden Audio-Gewerbe (Ummeldung mit neuer Tätigkeit
  oder eigenes Gewerbe; entscheidet der Nutzer mit Gewerbeamt bzw. Steuerberatung).
- Produkthaftpflicht ist Voraussetzung für Stufe B1.

## Folgen (Vorschlag für `docs/plan.md`, nicht eingetragen)
Neuer Abschnitt nach den Meilensteinen von Version 1:

```
### B: Angebot, nach Version 1 (Soll: offen)
- [ ] sicherheit: Lizenzdateien (CERN-OHL-W v2, Apache-2.0) ins Repo, Lizenz auf der Webseite nennen
- [ ] sicherheit: Fragen 2 und 5 an die Fachstelle stellen (Hersteller ab welcher Stufe, CE der Module)
- [ ] sicherheit: Prüfverfahren je Produkttyp als Datei im Repo (Ablauf, Grenzwerte)
- [ ] sicherheit: Produktname wählen und markenrechtlich prüfen (offene Frage 18)
- [ ] tisch: Bausatz-Stückliste und Bauanleitung aus Version 1 ableiten (Stufe B1)
```
Die Baustellen-Zuordnung ist ein Vorschlag; eine eigene Baustelle „angebot“ wäre möglich, sobald Gleis B beginnt.

Weitere Folgen:
- `docs/normen.md`, Rechtsrahmen Zeile **B**: „Hersteller ist, wer unter eigenem Namen anbietet (open-ora.de)“ an
  diese ADR anpassen (Produktname statt open-ora), sobald angenommen.
- Webseite: Weg „Fertig oder als Bausatz“ mit Stufe B0 ergänzen.
- `docs/offene-fragen.md`: Fragen 18 und 19.

## Offen
- Produktname (offene Frage 18).
- Wann Gleis B beginnt: nach M5 oder erst nach Version 2? Nachfrage aus Stufe B0 abwarten?
- Preisrahmen je Stufe, Bezugsquellen und Mindestmengen (Alux, Motedis, Druckerei).
- Ob Stufe B2 Funk enthält oder bewusst ohne WLAN/Bluetooth bleibt (vereinfacht die Konformität erheblich).
