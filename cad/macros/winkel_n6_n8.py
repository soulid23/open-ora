# -*- coding: utf-8 -*-
"""
open-ora: Winkel Nut 6 an Nut 8 (OO-VB-050), 3D-Druck.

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
    if "_TISCH_G" in globals():            # aus tisch_8080_motedis.py aufgerufen: vorhandenes Modell benutzen
        _g = _TISCH_G
    else:
        _g = {"__name__": "__main__", "__file__": TISCH, "_OHNE_DRUCKTEILE": True}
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
    # ---- zweite Befestigung je Schienenende (Entwurf 09.12.): Flächen, die mit dem Träger bündig liegen ----
    #   innere Schienen (y 600..640): Vorderseite y = 600 liegt bündig mit Querstrebe oben 4080 und unten 4040
    #     -> oben Lasche Rack oben (OO-VB-056), unten Lasche Rack unten (OO-VB-055)
    #   hintere Schienen (y 960..1000): Innenseite y = 960 liegt bündig mit X_unten_hinten -> unten OO-VB-055,
    #     oben Winkel schmal (OO-VB-051) unter den 8080 hinten (Nut y = 940)
    VORN = os.path.join(REPO, "cad", "macros", "winkel_n6_n8_vorn.py")
    _v = {"__name__": "winkel_vorn_lib", "__file__": VORN, "PRUEFEN": False}
    exec(compile(open(VORN, encoding="utf-8").read(), VORN, "exec"), _v)
    P_ = _g["P"]
    Z_LOW0 = Z_LOW1 - P_

    def lasche_w(xc, y_face, ny, z_lo, z_hi, z_m8, z_m6, n6_lo, n6_hi):
        """Gerade Lasche 20 breit, 5 dick auf der Ebene y_face, Platte auf der Seite ny (weg vom Profil)."""
        y0, y1 = (y_face, y_face + 5.0) if ny > 0 else (y_face - 5.0, y_face)
        s_ = Part.makeBox(20.0, 5.0, z_hi - z_lo, V(xc - 10.0, y0, z_lo))
        yt0 = y_face - 3.0 if ny > 0 else y_face                 # Zunge Nut 8 (3 tief) ins Profil
        s_ = s_.fuse(Part.makeBox(18.0, 3.0, 7.5, V(xc - 9.0, yt0, z_m8 - 3.75)))
        y60 = y_face - 1.5 if ny > 0 else y_face                 # Zunge Nut 6 (1,5 tief)
        s_ = s_.fuse(Part.makeBox(5.6, 1.5, n6_hi - n6_lo, V(xc - 2.8, y60, n6_lo)))
        for zz, dd in ((z_m8, 8.6), (z_m6, 6.5)):
            s_ = s_.cut(Part.makeCylinder(dd / 2, 14.0, V(xc, y_face - 7.0, zz), V(0, 1, 0)))
        return s_.removeSplitter()

    def lasche_unten(xc, y_face, ny):
        return lasche_w(xc, y_face, ny, Z_LOW0 + 3.0, Z_LOW1 + 14.0, Z_LOW0 + P_ / 2, Z_LOW1 + 7.0, Z_LOW1 + 1.5, Z_LOW1 + 13.0)

    def lasche_oben(xc, y_face, ny):
        return lasche_w(xc, y_face, ny, Z_UP0 - 26.0, Z_UP0 + 32.0, Z_UP0 + 20.0, Z_UP0 - 14.0, Z_UP0 - 25.0, Z_UP0 - 1.0)

    zweit = []
    for sn, xc in (("links", xl0 + FACE / 2), ("rechts", xr0 + FACE / 2)):
        yi = MID_Y - P_ / 2                                       # 600: Vorderseite innere Schiene
        zweit.append(("VB055_Lasche_unten_innen_%s" % sn, lasche_unten(xc, yi, -1)))
        zweit.append(("VB056_Lasche_oben_innen_%s" % sn, lasche_oben(xc, yi, -1)))
        yh = Dd - P_                                              # 960: Innenseite hintere Schiene
        zweit.append(("VB055_Lasche_unten_hinten_%s" % sn, lasche_unten(xc, yh, -1)))
        zweit.append(("VB051_Winkel_schmal_hinten_%s" % sn,
                      _v["place"](_v["w_schmal"], V(xc, yh, Z_UP0), V(0, -1, 0), V(0, 0, -1))))
    for n_, s_ in zweit:
        ob = tdoc.addObject("Part::Feature", n_)
        ob.Shape = s_
        try:
            ob.ViewObject.ShapeColor = (0.92, 0.62, 0.30)
        except Exception:
            pass
        gesetzt.append(ob)
    # STL der neuen Laschen (Platte unten, Zungen oben)
    for n_, s_ in (("lasche_rack_unten_probe", zweit[0][1]), ("lasche_rack_oben_probe", zweit[1][1])):
        c_ = s_.copy(); c_.rotate(V(0, 0, 0), V(1, 0, 0), -90)
        bb_ = c_.BoundBox; c_.translate(V(-bb_.XMin, -bb_.YMin, -bb_.ZMin))
        Mesh.Mesh(c_.tessellate(0.05)).write(os.path.join(STL_DIR, n_ + ".stl"))
    tdoc.recompute()
    kol = []
    for g_ in gesetzt:
        for t in tisch:
            if g_.Shape.BoundBox.intersect(t.Shape.BoundBox):
                vol = g_.Shape.common(t.Shape).Volume
                if vol > 0.5:
                    kol.append((g_.Name, t.Name, round(vol, 1)))
    for i_, a_ in enumerate(gesetzt):
        for b_ in gesetzt[i_ + 1:]:
            if a_.Shape.BoundBox.intersect(b_.Shape.BoundBox):
                vv = a_.Shape.common(b_.Shape).Volume
                if vv > 0.5:
                    kol.append((a_.Name, b_.Name, round(vv, 1)))
    print("Einbau: %d Teile an 4 Rackschienen (je Ende 2 Befestigungen), Kollisionen: %d" % (len(gesetzt), len(kol)))
    for g_ in gesetzt:
        an = sorted(set(t.Name for t in tisch if g_.Shape.BoundBox.intersect(t.Shape.BoundBox) and g_.Shape.distToShape(t.Shape)[0] < 0.05
                        and not t.Name.startswith(("Forex", "Geraet"))))
        print("   %s liegt an: %s" % (g_.Name, ", ".join(an)))
    for k in kol:
        print("   ", k)
