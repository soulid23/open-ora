# 0011: Sensorkopf als eigenes Modul, 3D-Scan für Ersatzteile

Status: vorgeschlagen (2026-11-28). Ergänzt `0008` (Umfang Version 1), `0009` (Modul-Grundsätze) und `0007` (Arm 1).

## Kontext
Für den KI-Test M1 kommen eine UVC-Kamera und ein Wärmebildmodul (Topdon TC001 / InfiRay P2 Pro, ebenfalls UVC)
an den Tisch. Später sollen dieselben Sensoren auch beweglich eingesetzt werden: für Übersichtsscans einer Platine,
Schrägansichten von Lötstellen und Nahaufnahmen heißer Stellen. Außerdem passt ein Anwendungsfall gut zum
Reparaturtisch: defekte oder fehlende Kunststoffteile (Gehäuseteile, Knöpfe, Clips) scannen und als Ersatz drucken.

Dabei ist geklärt:
- Günstige Lidar-/ToF-Sensoren messen nur auf einige Millimeter genau. Für Platinen und kleine Objekte sind sie zu
  grob, taugen aber als Abstands- und Kollisionssensor.
- Ein Scan liefert ein Dreiecksnetz, kein maßhaltiges CAD-Modell. Für Funktionsteile wird das Netz als Vorlage in
  FreeCAD genutzt und das Teil mit gemessenen Maßen neu konstruiert.
- Eine Platine abzuscannen ist eine flache Aufgabe (2,5D). Dafür ist ein XY-Portal genauer, steifer und billiger als
  ein Arm. Der Arm lohnt sich für Schrägansichten, Gehäuse und Geräte.

## Entscheidung (Vorschlag)

1. **Sensorkopf als eigenes Modul** mit einer festen Schnittstelle, unabhängig davon, wer ihn trägt:
   - mechanische Aufnahme (gleiche Platte für Lichtrahmen, Drehteller-Galgen, Portal und Arm),
   - ein USB-Hub im Kopf, eine Leitung zum Rechner,
   - Inhalt: UVC-Kamera (fester/manueller Fokus, manuelle Belichtung, ca. 8 MP, M12- oder C/CS-Objektiv),
     am Raspberry Pi 5 alternativ die **HQ Camera** (IMX477, 12,3 MP, C/CS) mit C-Mount-Objektiv 8 bis 12 mm
     über CSI; der Pi nimmt nur auf und streamt, die Auswertung läuft auf dem externen Rechner (ADR 0005),
     Raspberry Pi 5 mit 4 GB reicht dafür; er sitzt im Alugehäuse am Portal-Querprofil nahe dem Kopf
     (Kamerakabel 300 mm, Halter `cad/macros/pi5_halter.py`),
     Wärmebildmodul, optional ToF-Sensor nur für Abstand/Kollision, optional Laserlinie für 3D,
   - Masse Ziel ≤ 300 g (Auslegung Nutzlast Arm 1 bleibt 1 kg).
2. **Stufen, wer den Kopf trägt:**
   - **Stufe 1 (Version 1, M1/M4):** fest am Lichtrahmen. Sensoren und KI werden ohne Bewegung getestet.
   - **Stufe 2 (Version 1, optional):** Drehteller mit Schrittmotor am Raspberry Pi für 3D-Scans per Photogrammetrie
     (Meshroom oder COLMAP); später optional ein XY-Portal am Lichtrahmen für Übersichtsscans von Platinen.
   - **Stufe 3 (Version 2):** ein Arm nimmt denselben Kopf auf, mit Hand-Auge-Kalibrierung.
3. **3D-Scan für Ersatzteile** wird Anwendung A12 (`docs/interfaces/module.md`). Ziel für kleine Objekte:
   0,1 bis 0,5 mm mit Photogrammetrie, 0,05 bis 0,1 mm mit Laserlinie. Glänzende, durchsichtige oder sehr dunkle
   Teile mit verflüchtigendem Scanspray.

## Folgen
- Schnittstelle „Sensorkopf“ (Aufnahme, Masse, USB, Kleinspannung) in `docs/interfaces/schnittstellen.md` aufnehmen.
- Der Lichtrahmen bekommt die Sensorkopf-Aufnahme statt einzelner Kamerahalter.
- Wärmebild nur an laufenden Platinen: bis zum Sicherheitskonzept der Arme nur Kleinspannung mit Strombegrenzung
  (wie `docs/tests/m1-ki-test.md`). Ein bewegter Kopf über Netzspannung gehört in das Sicherheitskonzept (V2).
- Lidar wird nicht für die Platinen- oder Objektvermessung eingeplant.

## Offen
- Konkrete UVC-Kamera und Objektiv (Arbeitsabstand ergibt sich aus der Portalhöhe, offene Frage 1).
- Drehteller: Durchmesser, Traglast, Lage auf der Platte (Z1).
- Portal: ob es in Version 1 kommt oder erst mit den Armen.
