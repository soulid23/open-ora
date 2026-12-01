# -*- coding: utf-8 -*-
"""open-ora: Halter für Raspberry Pi 5 im Miuzei-Alugehäuse (Kühlkörper oben, Alu-Bodenplatte unten)
an einem 40er-Nutprofil, Nut 8.

Druckteil (PETG oder ASA). Die Bodenplatte des Gehäuses liegt in einer flachen Schale und wird an den
beiden Längsseiten von je zwei Rasthaken gehalten. Die Haken greifen nur über die Kante der Bodenplatte,
alle Anschlüsse bleiben frei. Befestigung am Profil mit 2 x DIN 7991 M6x12 (Senkkopf, bündig unter dem
Gehäuse) und 2 x Nutenstein M6 (z. B. Motedis S8ISMONM6). Eine Leiste auf der Rückseite greift in die
Nutöffnung (optional, Standard aus: flache Rückseite druckt ohne Stützen). Zwei Laschen für Kabelbinder führen das Kamera-Flachbandkabel.

!!! Die Werte unter "Gehäuse messen" sind Annahmen und müssen am echten Gehäuse gemessen werden. !!!

Aufruf in FreeCAD: Makro ausführen. Erzeugt das Dokument „pi5_halter“ und exportiert
cad/export/pi5_halter.step und .stl.
"""
import os
import FreeCAD as App
import Part

# ------------------------------------------------------------------ Gehäuse messen
BODEN_L = 92.0        # Bodenplatte Länge (entlang USB/Ethernet -> SD-Karte)
BODEN_B = 62.0        # Bodenplatte Breite
BODEN_T = 3.0         # Bodenplatte Dicke
FREI_UEBER = 2.0      # freie Höhe über der Bodenplattenkante bis zum ersten Bauteil (Hakenhöhe)
FUESSE_H = 0.0        # unten flach: Schrauben sitzen im Kühlkörper (Nutzer, 29.11.)

# ------------------------------------------------------------------ Halter
SPIEL = 0.3           # je Seite
BODEN_DICKE = 4.0     # Schalenboden
WAND = 2.4            # Wand der Schale und Haken
HAKEN_B = 12.0        # Breite je Haken
HAKEN_NASE = 1.2      # Überstand der Nase über die Bodenplatte
HAKEN_POS = (-25.0, 25.0)  # Lage der Haken entlang der Längsseite (von der Mitte)

LEISTE = False        # Ausrichtleiste auf der Rückseite; aus: flache Rückseite, druckt ohne Stützen (2 M6 in einer Nut richten aus)
NUT_OEFFNUNG = 8.0
LEISTE_B = NUT_OEFFNUNG - 0.4
LEISTE_H = 2.0
M6_ABSTAND = 50.0
M6_D = 6.5
SENK_D = 12.6

LASCHEN = False       # Kamerakabel geht oben gerade aus dem Kühlkörper, Zugentlastung am Profil statt am Halter
LASCHE_B, LASCHE_L = 14.0, 10.0
REPO = r"C:\dev\open-ora"

# ------------------------------------------------------------------ Geometrie
IL = BODEN_L + 2 * SPIEL
IB = BODEN_B + 2 * SPIEL
AL = IL + 2 * WAND
AB = IB + 2 * WAND
Z0 = BODEN_DICKE + FUESSE_H               # Unterseite Bodenplatte
ZK = Z0 + BODEN_T                         # Oberkante Bodenplatte

# Schalenboden; bei Füßen bleibt der Boden voll und die Wand wird höher
koerper = Part.makeBox(AL, AB, BODEN_DICKE, App.Vector(-AL / 2, -AB / 2, 0))
# niedrige Stirnwände (nur bis Unterkante Bodenplatte + 1 mm, damit Ports frei bleiben)
for sx in (-1, 1):
    x = sx * (IL / 2 + WAND / 2) - WAND / 2
    koerper = koerper.fuse(Part.makeBox(WAND, AB, Z0 + 1.0, App.Vector(x, -AB / 2, 0)))
# Längswände nur an den Haken
for sy in (-1, 1):
    y = sy * (IB / 2) + (0 if sy > 0 else -WAND)
    for hx in HAKEN_POS:
        steg = Part.makeBox(HAKEN_B, WAND, ZK + 0.2 + min(FREI_UEBER, 1.6), App.Vector(hx - HAKEN_B / 2, y, 0))
        # Nase nach innen über der Bodenplatte
        ny = sy * IB / 2 - (HAKEN_NASE if sy > 0 else 0)
        nase = Part.makeBox(HAKEN_B, HAKEN_NASE, min(FREI_UEBER, 1.6), App.Vector(hx - HAKEN_B / 2, ny, ZK + 0.2))
        koerper = koerper.fuse(steg).fuse(nase)

# Ausrichtleiste auf der Rückseite (optional)
if LEISTE:
    koerper = koerper.fuse(Part.makeBox(AL - 10, LEISTE_B, LEISTE_H, App.Vector(-(AL - 10) / 2, -LEISTE_B / 2, -LEISTE_H)))

# M6-Senklöcher
for x in (-M6_ABSTAND / 2, M6_ABSTAND / 2):
    durch = Part.makeCylinder(M6_D / 2, BODEN_DICKE + LEISTE_H + 2, App.Vector(x, 0, -LEISTE_H - 1))
    tiefe = (SENK_D - M6_D) / 2
    senk = Part.makeCone(M6_D / 2, SENK_D / 2, tiefe, App.Vector(x, 0, BODEN_DICKE - tiefe))
    koerper = koerper.cut(durch).cut(senk)

# Lüftungsschlitze im Schalenboden
for y in (-20.0, -12.0, 12.0, 20.0):
    koerper = koerper.cut(Part.makeBox(40.0, 3.0, BODEN_DICKE + 2, App.Vector(-20.0, y - 1.5, -1)))

# Kabelbinder-Laschen (optional)
for x in ((-35.0, 35.0) if LASCHEN else ()):
    lasche = Part.makeBox(LASCHE_B, LASCHE_L, BODEN_DICKE, App.Vector(x - LASCHE_B / 2, AB / 2, 0))
    for dx in (-4.0, 4.0):
        lasche = lasche.cut(Part.makeBox(4.0, 2.0, BODEN_DICKE + 2, App.Vector(x + dx - 2.0, AB / 2 + LASCHE_L / 2 - 1.0, -1)))
    koerper = koerper.fuse(lasche)

koerper = koerper.removeSplitter()

# ------------------------------------------------------------------ Dokument und Export
doc = App.newDocument("pi5_halter")
obj = doc.addObject("Part::Feature", "Pi5_Halter")
obj.Shape = koerper
doc.recompute()

aus = os.path.join(REPO, "cad", "export")
os.makedirs(aus, exist_ok=True)
koerper.exportStep(os.path.join(aus, "pi5_halter.step"))
import Mesh
Mesh.export([obj], os.path.join(aus, "pi5_halter.stl"))
print("Pi-5-Halter: aussen %.1f x %.1f mm, Volumen %.1f cm3, gueltig: %s" % (AL, AB, koerper.Volume / 1000, koerper.isValid()))
print("Export:", aus)
try:
    import FreeCADGui as Gui
    Gui.ActiveDocument.ActiveView.viewIsometric()
    Gui.SendMsgToActiveView("ViewFit")
except Exception:
    pass
