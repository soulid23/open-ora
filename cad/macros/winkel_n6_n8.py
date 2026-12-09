# -*- coding: utf-8 -*-
"""
open-ora: Winkel Nut 6 an Nut 8 (OO-VB-020), 3D-Druck.

Hält die Rackschienen (Motedis 20x40 B-Typ Nut 6) an den Trägern des Tisches (I-Typ Nut 8).
Motedis hat keinen passenden Winkel (Antwort 09.12.2026), daher Druckteil.

Ein Winkel je Schienenende auf der Außenseite der Schiene (die Innenseite gehört den Geräten:
lichte Weite 445,1, Geräte bis ca. 440 breit). Die Schiene steht auf dem unteren Träger und trägt
die Geräte auf Druck; die Winkel halten nur die Lage.

  Schenkel A liegt auf dem Träger:  1 x M8 (DIN 912 M8x16 + Nutenstein M8), Zunge in der Nut 8
  Schenkel B liegt an der Schiene:  2 x M6 (DIN 912 M6x12 + Nutenstein B-Typ M6) in beide Nuten
                                    der 40-mm-Fläche (10 / 30 vom Rand), zwei Zungen Nut 6
  zwei Rippen an den Rändern, Schraubenköpfe bleiben frei

Annahmen, am Probedruck zu prüfen:
  Nut 8 I-Typ: Zunge 7,5 breit, 3,0 tief (wie Setzlehre, gemessen am Motedis-STEP)
  Nut 6 B-Typ: Öffnung 6,2 angenommen -> Zunge 5,6 breit, 1,5 tief (kein STEP gemessen)

Druck: auf der Seite liegend (Breite senkrecht), ohne Stützen. PETG oder ASA, 4 Wände, 40 % Infill.

PRUEFEN = True setzt 8 Winkel in den Tisch 8080 (4 Rackschienen, oben und unten) und prüft Kollisionen.
"""
import os
import FreeCAD as App
import Part

V = App.Vector

# ------------------------------------------------------------------ Parameter
L = 36.0          # Schenkellänge
B = 40.0          # Breite (= 40-mm-Fläche der Schiene, = Breite Träger 4040)
T = 6.0           # Wandstärke
RIPPE = 3.0       # Rippendicke an den Rändern
RIPPE_L = 26.0    # Rippe reicht so weit die Schenkel entlang
LOCH_M8, LOCH_M6 = 8.6, 6.5
POS_A = 22.0      # Lochmitte Schenkel A ab Ecke
POS_B = 22.0      # Lochmitte Schenkel B ab Ecke
NUT6_ABST = 10.0  # Nuten 6 bei +-10 von der Mitte
Z8_B, Z8_T = 7.5, 3.0     # Zunge Nut 8
Z6_B, Z6_T = 5.6, 1.5     # Zunge Nut 6 (Annahme)
ZUNGE_RAND = 2.0          # Zunge endet so weit vor dem Schenkelende

try:
    PRUEFEN
except NameError:
    PRUEFEN = True

STL_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "stl") \
    if "__file__" in globals() else r"C:\dev\open-ora\cad\stl"
REPO = r"C:\dev\open-ora"


def winkel():
    """Lokal: Ecke im Ursprung, Schenkel A entlang +x auf der Fläche z = 0 (Träger), Schenkel B entlang +z
    an der Fläche x = 0 (Schiene), Breite entlang y (mittig). Träger liegt bei z < 0, Schiene bei x < 0."""
    a = Part.makeBox(L, B, T, V(0, -B / 2, 0))
    b = Part.makeBox(T, B, L, V(0, -B / 2, 0))
    s = a.fuse(b)
    for y0 in (-B / 2, B / 2 - RIPPE):          # Rippen an den Rändern
        tri = Part.makePolygon([V(T, y0, T), V(RIPPE_L, y0, T), V(T, y0, RIPPE_L), V(T, y0, T)])
        s = s.fuse(Part.Face(tri).extrude(V(0, RIPPE, 0)))
    # Zunge Nut 8 unter Schenkel A (Nut läuft entlang x)
    s = s.fuse(Part.makeBox(L - ZUNGE_RAND - 1.0, Z8_B, Z8_T, V(1.0, -Z8_B / 2, -Z8_T)))
    # Zungen Nut 6 hinter Schenkel B (Nuten laufen entlang z)
    for yc in (-NUT6_ABST, NUT6_ABST):
        s = s.fuse(Part.makeBox(Z6_T, Z6_B, L - ZUNGE_RAND - 1.0, V(-Z6_T, yc - Z6_B / 2, 1.0)))
    # Löcher
    s = s.cut(Part.makeCylinder(LOCH_M8 / 2, T + Z8_T + 2, V(POS_A, 0, -Z8_T - 1), V(0, 0, 1)))
    for yc in (-NUT6_ABST, NUT6_ABST):
        s = s.cut(Part.makeCylinder(LOCH_M6 / 2, T + Z6_T + 2, V(-Z6_T - 1, yc, POS_B), V(1, 0, 0)))
    return s.removeSplitter()


DOC = "OpenORA_Winkel_N6N8"
if DOC in App.listDocuments():
    App.closeDocument(DOC)
doc = App.newDocument(DOC)
w = winkel()
o = doc.addObject("Part::Feature", "Winkel_N6N8")
o.Shape = w
try:
    o.ViewObject.ShapeColor = (0.78, 0.46, 0.23)
except Exception:
    pass
doc.recompute()

import Mesh
os.makedirs(STL_DIR, exist_ok=True)
# Druckausrichtung: auf der Seite (Breite senkrecht) -> y nach oben drehen
druck = w.copy()
druck.rotate(V(0, 0, 0), V(1, 0, 0), -90)
bb = druck.BoundBox
druck.translate(V(-bb.XMin, -bb.YMin, -bb.ZMin))
Mesh.Mesh(druck.tessellate(0.05)).write(os.path.join(STL_DIR, "winkel_n6n8_probe.stl"))
print("Winkel N6/N8: %.0f x %.0f x %.0f mm, Volumen %.1f cm3, STL cad/stl/winkel_n6n8_probe.stl"
      % (L, B, L, w.Volume / 1000.0))

# ------------------------------------------------------------------ Einbauprüfung im Tisch 8080
if PRUEFEN:
    TISCH = os.path.join(REPO, "cad", "macros", "tisch_8080_motedis.py")
    _g = {"__name__": "__main__", "__file__": TISCH}
    exec(compile(open(TISCH, encoding="utf-8").read(), TISCH, "exec"), _g)
    tdoc = App.getDocument(_g["DOC_NAME"])
    Dd, MID_Y, Z_LOW1, Z_UP0 = _g["D"], _g["MID_Y"], _g["Z_LOW1"], _g["Z_UP0"]
    xl0, xr0, FACE = _g["xl0"], _g["xr0"], _g["RACK_FACE"]
    tisch = [t for t in tdoc.Objects if t.TypeId == "Part::Feature" and not t.Shape.isNull()]
    gesetzt = []
    for sn, xf, ux in (("links", xl0, -1), ("rechts", xr0 + FACE, +1)):
        for yn, yc in (("hinten", Dd - 20.0), ("innen", MID_Y)):
            for zn, zf, vz in (("unten", Z_LOW1, +1), ("oben", Z_UP0, -1)):
                U, Vv, Wd = V(ux, 0, 0), V(0, 0, vz), V(0, 1, 0)
                if U.cross(Wd).dot(Vv) < 0:
                    Wd = V(0, -1, 0)
                m = App.Matrix(U.x, Wd.x, Vv.x, xf, U.y, Wd.y, Vv.y, yc, U.z, Wd.z, Vv.z, zf, 0, 0, 0, 1)
                s = w.copy()
                s.transformShape(m)
                ob = tdoc.addObject("Part::Feature", "WN6N8_%s_%s_%s" % (sn, yn, zn))
                ob.Shape = s
                try:
                    ob.ViewObject.ShapeColor = (0.78, 0.46, 0.23)
                except Exception:
                    pass
                gesetzt.append(ob)
    tdoc.recompute()
    kol = []
    for g_ in gesetzt:
        for t in tisch:
            if g_.Shape.BoundBox.intersect(t.Shape.BoundBox):
                vol = g_.Shape.common(t.Shape).Volume
                if vol > 0.5:
                    kol.append((g_.Name, t.Name, round(vol, 1)))
    print("Einbau: %d Winkel an 4 Rackschienen, Kollisionen: %d" % (len(gesetzt), len(kol)))
    for k in kol:
        print("   ", k)
