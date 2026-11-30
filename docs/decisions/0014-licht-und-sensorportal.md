# 0014: Licht- und Sensorportal mit RCM-Kopf (Entwurf)

Status: **vorgeschlagen** (Entwurf 2026-11-30). Dritte Variante neben ADR 0012 (SCARA) und ADR 0013 (Sensorbogen).
Anlass: Mainboards (ATX 305 × 244 mm) sollen untersucht werden; Vorschlag des Nutzers: ein auf den Tisch gesetzter
Rahmen, der den Sensor in X, Y und Z fährt, wie bei einem 3D-Drucker.

## Entscheidung (Vorschlag)
- **Portal:** vier Stützen 8080 außen an den Ecken des Tischrahmens (z 680 bis 1720), oberer Rahmen 4040,
  LED-Panel 700 × 700 oben (Unterkante z 1702). Lichtrahmen und Portal werden ein Bauteil. Schweres Modul nach ADR 0009 (Z8).
- **Y:** zwei Seitenträger 4080 mit Linearführung MGN15, Brücke 4080 liegend, beidseitig angetrieben (Stahlcord).
- **X:** Linearführung an der Vorderseite der Brücke. **Z:** Pinole 4080 (280 mm), selbsthemmende Spindel.
- **RCM-Kopf:** Azimut-Drehteller unter der Pinole und Viertelbogen r 340 bis 75° Neigung. Die Kamera zeigt immer
  auf den Drehpunkt; XYZ legt den Drehpunkt auf den Zielpunkt, der Bogen wählt die Blickrichtung.
- **Kopf:** Kamera 12 mm (Detail), Kamera 6 mm (Übersicht, Board in 4 Bildern), Ringlicht kreuzpolarisiert,
  Wärmebild, ToF, Schwingungssensor (IMU).
- **Koordinatensystem:** drei Referenzkugeln Ø 20 am Tisch; Board-Träger mit Passmarken-Rahmen (ChArUco, 25-mm-Felder)
  und ATX-Stützstiften. Jedes Bild bestimmt seine Lage aus den Marken (ca. 6 µm).
- **Schwingungssensoren:** im Kopf und auf dem Tisch; Aufnahme erst unter 2 µm, Schwingung je Bild speichern.

## Rechnung (`cad/analysis/bewegung_praezision.py`, Annahmen)
| | SCARA | Sensorbogen + Kreuztisch | Portal + RCM bis 75° |
|---|---|---|---|
| erreichbare Ansichten ATX-Board | 94 % | 76 % | **99,5 %** |
| Nachgiebigkeit am Kopf | 31 µm/N | 5 µm/N | ca. 8 µm/N |
| Wartezeit bis < 2 µm | 0,53 s | 0,20 s | 0,28 s |
| Bildlage mit Passmarken | ca. 6 µm | ca. 6 µm | ca. 6 µm |
| Objekt bleibt liegen (Kabel am laufenden Board) | ja | nein (Kreuztisch) | ja |

## Modell
`cad/macros/sensor_portal.py` → `cad/frame/OpenORA_Sensorportal.FCStd`, Bilder `docs/images/sensor_portal_*.png`.
Pose: Blick 45° aus Richtung 150° auf den Bereich zwischen CPU und RAM, dazu zwei weitere Posen (von oben auf die CPU,
70° flach auf die PCIe-Steckplätze). 0 Kollisionen mit Tisch, Träger und Board; Pinole bis 107 mm unter dem Panel.

## Offen
- Auswahl zwischen ADR 0012, 0013 und 0014 (offene Frage 16).
- Seitensteifigkeit des Portals rechnen und messen (angenommen 1000 N/mm); Verstrebung.
- ATX-Bohrbild im Träger nach Spezifikation; Strom fürs Board über DC-ATX-Wandler am Labornetzteil (ADR 0011, SAFETY.md).
- Sicherheit: Brücke über den Händen, Geschwindigkeit, Sperrzone vorn, Not-Aus.
- Führungslänge der Pinole in der unteren Stellung prüfen.
