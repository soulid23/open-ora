# -*- coding: utf-8 -*-
# open-ora | cad/macros/tischverbund_rackfuge.py | v1 (08.12.2026) | ENTWURF (Vorschlag zu ADR 0016)
#
# "Rack-Fuge": zwei Tische 8080 nebeneinander, dazwischen ein 19"-Fach. An die Aussenseiten der Beine an der
# Verbindungsseite kommen Schienen 2040 (Nut 6, 20-mm-Flaeche nach vorn bzw. hinten), wie bei den Schubladen vorn.
# Lochmitten der Schienen: Tisch A bei x = W + 10, Tisch B bei x = X_B - 10 -> Abstand 465,1 (EIA-310)
#   -> Fuge zwischen den Beinen GAP = 465,1 + 20 = 485,1 mm, lichte Weite zwischen den Schienen 445,1 mm.
# Die 19"-Blenden vorn und hinten verbinden die Tische (Scheibe in ihrer Ebene). Zusaetzlich:
#   - oben je ein 8080 vorn und hinten ueber die Fuge (setzt den oberen Rahmen fort), Winkel 80 in den Innenecken,
#   - unten je ein 4040 vorn und hinten unter den Schienen,
#   - Siebdruckplatte im Spalt (565,1 x 920, buendig mit den Tischplatten): eine durchgehende Arbeitsflaeche.
# Belegung (Platzhalter): vorn 1 HE Schublade, 3 HE Schublade, 2 HE Anschlussblende (powerCON/etherCON), 6 HE Blindblende;
#   hinten 2 HE Anschlussblende oben, 2 HE Blindblende unten.
#
# Start in FreeCAD: exec(open(r"C:\dev\open-ora\cad\macros\tischverbund_rackfuge.py", encoding="utf-8").read())
# Benoetigt cad/macros/tisch_8080_motedis.py (wird ausgefuehrt, danach in ein neues Dokument kopiert).

import os
import FreeCAD as App
import Part
from FreeCAD import Vector as V

REPO = r"C:\dev\open-ora"
TISCH = os.path.join(REPO, "cad", "macros", "tisch_8080_motedis.py")

# --------------------------------------------------------------- Tisch A erzeugen (Original-Makro)
_g = {"__name__": "__main__", "__file__": TISCH}
exec(compile(open(TISCH, encoding="utf-8").read(), TISCH, "exec"), _g)
src = App.getDocument(_g["DOC_NAME"])
W, D, P, T = _g["W"], _g["D"], _g["P"], _g["T"]
Z_UP0 = _g["Z_UP0"]
profil2040 = _g["profil2040"]
COL = _g["COL"]

PITCH = 465.1
HE = 44.45
GAP = PITCH + 20.0                  # 485,1 zwischen den Beinen
X_B = W + GAP
XC = W + GAP / 2                    # Mitte des Fachs
RAIL_Z0 = 140.0                     # Unterkante Schienen (darunter die Querstrebe 4040)
N_HE = int((Z_UP0 - RAIL_Z0 - 1.05) // HE)          # nutzbare Hoehe in HE
RAIL_L = Z_UP0 - RAIL_Z0
PLATE_Z0, PLATE_T = 760.0, 18.0

DOC_NAME = "OpenORA_Rackfuge"
if DOC_NAME in App.listDocuments():
    App.closeDocument(DOC_NAME)
doc = App.newDocument(DOC_NAME)
groups = {}


def grp(name):
    if name not in groups:
        groups[name] = doc.addObject("App::DocumentObjectGroup", name)
    return groups[name]


def add(name, shape, color, group, transp=0):
    o = doc.addObject("Part::Feature", name)
    o.Shape = shape
    try:
        o.ViewObject.ShapeColor = color
        o.ViewObject.Transparency = transp
    except Exception:
        pass
    grp(group).addObject(o)
    return o


# --------------------------------------------------------------- Tische A und B kopieren
tisch_teile = []
for o in src.Objects:
    if o.TypeId != "Part::Feature" or o.Shape.isNull():
        continue
    try:
        c, tr = o.ViewObject.ShapeColor[:3], o.ViewObject.Transparency
    except Exception:
        c, tr = (0.7, 0.7, 0.7), 0
    for tag, dx in (("A", 0.0), ("B", X_B)):
        s = o.Shape.copy()
        s.translate(V(dx, 0, 0))
        tisch_teile.append(add("%s_%s" % (tag, o.Name), s, c, "Tisch_" + tag, tr))
App.closeDocument(src.Name)

neu = []
ALU, BLENDE, GERAET, HOLZ = COL["2040"], (0.12, 0.12, 0.13), COL["geraet"], COL["platte"]

# --------------------------------------------------------------- Schienen 2040 an den Beinen (Fachseite)
for yn, y0 in (("vorn", 0.0), ("hinten", D - 40.0)):
    for side, x0 in (("A", W), ("B", X_B - 20.0)):
        neu.append(add("Schiene_%s_%s" % (yn, side), profil2040(RAIL_L).translated(V(x0, y0, RAIL_Z0)), ALU, "Rack-Fuge"))

# --------------------------------------------------------------- Verbindung der Tische
# ANBINDUNG = "innen" (Option, Entwurf 08.12.): Front bleibt frei fuer Blenden und Geraete.
#   unten: je Beinpaar ein 4040 von Querstrebe (Y_boden) A zu Querstrebe B, direkt hinter den Beinen, z 100..140
#          (unter dem Rackraum), je Ende ein Winkel 40 auf der Innenseite
#   oben:  ein 8080 mittig von Querholm (Y8080) A zu Querholm B, je Seite zwei Winkel 80
# ANBINDUNG = "front": Standard, 8080 und 4040 vorn und hinten in der Frontebene
try:
    ANBINDUNG
except NameError:
    ANBINDUNG = "front"
YB_Z0 = RAIL_Z0 - P                                  # 100 = Hoehe der Querstrebe Y_boden
YM = D / 2 - T / 2                                   # 8080 mittig
if ANBINDUNG == "innen":
    for yn, y0, sy in (("vorn", P, +1), ("hinten", D - 2 * P, -1)):
        neu.append(add("Fuge_4040_boden_%s" % yn, Part.makeBox(GAP, P, P, V(W, y0, YB_Z0)), COL["4040"], "Rack-Fuge"))
        yi = y0 + P if sy > 0 else y0                 # Innenseite (zur Tischmitte)
        for side, xw, sx in (("A", W, +1), ("B", X_B, -1)):
            a_ = Part.makeBox(36, 5, 36, V(xw if sx > 0 else xw - 36, yi if sy > 0 else yi - 5, YB_Z0 + 2))
            b_ = Part.makeBox(5, 36, 36, V(xw if sx > 0 else xw - 5, yi if sy > 0 else yi - 36, YB_Z0 + 2))
            neu.append(add("Winkel40_boden_%s_%s" % (yn, side), a_.fuse(b_).removeSplitter(), COL["winkel"], "Rack-Fuge"))
    neu.append(add("Fuge_8080_mitte", Part.makeBox(GAP, T, T, V(W, YM, Z_UP0)), COL["8080"], "Rack-Fuge"))
    for fn, yw, sy in (("vorn", YM, -1), ("hinten", YM + T, +1)):
        for side, xw, sx in (("A", W, +1), ("B", X_B, -1)):
            a_ = Part.makeBox(70, 6, 70, V(xw if sx > 0 else xw - 70, yw if sy > 0 else yw - 6, Z_UP0 + 5))
            b_ = Part.makeBox(6, 70, 70, V(xw if sx > 0 else xw - 6, yw if sy > 0 else yw - 70, Z_UP0 + 5))
            neu.append(add("Winkel80_mitte_%s_%s" % (fn, side), a_.fuse(b_).removeSplitter(), COL["winkel"], "Rack-Fuge"))
else:
    # --------------------------------------------------------------- Verbindung oben (8080) und unten (4040)
    for yn, y0 in (("vorn", 0.0), ("hinten", D - T)):
        neu.append(add("Fuge_8080_%s" % yn, Part.makeBox(GAP, T, T, V(W, y0, Z_UP0)), COL["8080"], "Rack-Fuge"))
    for yn, y0 in (("vorn", 0.0), ("hinten", D - P)):
        neu.append(add("Fuge_4040_unten_%s" % yn, Part.makeBox(GAP, P, P, V(W, y0, RAIL_Z0 - P)), COL["4040"], "Rack-Fuge"))
    # Winkel 80 (vereinfacht) in den Innenecken oben, innen an den 8080
    for yn, yw, sy in (("vorn", T, +1), ("hinten", D - T, -1)):
        for side, xw, sx in (("A", W, +1), ("B", X_B, -1)):
            a = Part.makeBox(70, 6, 70, V(xw if sx > 0 else xw - 70, yw if sy > 0 else yw - 6, Z_UP0 + 5))
            b = Part.makeBox(6, 70, 70, V(xw if sx > 0 else xw - 6, yw if sy > 0 else yw - 70, Z_UP0 + 5))
            neu.append(add("Winkel80_%s_%s" % (yn, side), a.fuse(b).removeSplitter(), COL["winkel"], "Rack-Fuge"))

# --------------------------------------------------------------- Platte im Spalt (buendig mit den Tischplatten)
PLATE_IN = 40.0
neu.append(add("Platte_Fuge", Part.makeBox(GAP + 2 * PLATE_IN, D - 2 * PLATE_IN, PLATE_T,
                                           V(W - PLATE_IN, PLATE_IN, PLATE_Z0)), HOLZ, "Rack-Fuge"))

# --------------------------------------------------------------- Blenden, Schubladen (Platzhalter)
XA = XC - 482.6 / 2


def blende(name, y_face, sy, z_top, n, mit_d=0, korpus=False, farbe=BLENDE):
    h = n * HE
    z0 = z_top - h
    yb = y_face - 2.0 if sy < 0 else y_face
    s = Part.makeBox(482.6, 2.0, h - 0.8, V(XA, yb, z0 + 0.4))
    for k in range(mit_d):                     # D-Ausschnitte (Neutrik D-Format, Platzhalter Kreis 24)
        cx = XC - (mit_d - 1) * 30 + k * 60
        s = s.cut(Part.makeCylinder(12, 4, V(cx, yb - 1, z0 + h / 2), V(0, 1, 0)))
    if korpus:
        ky = y_face if sy < 0 else y_face - 450.0
        s = s.fuse(Part.makeBox(440.0, 450.0, h - 8.0, V(XC - 220.0, ky, z0 + 4.0)))
    neu.append(add(name, s, farbe, "Rack-Fuge Belegung"))
    return z0


z = Z_UP0 - 0.5
z = blende("vorn_1_Schublade_1HE", 0.0, -1, z, 1, korpus=True, farbe=GERAET)
z = blende("vorn_2_Schublade_3HE", 0.0, -1, z, 3, korpus=True, farbe=GERAET)
z = blende("vorn_3_Anschluss_2HE", 0.0, -1, z, 2, mit_d=4)
z = blende("vorn_4_Blind_%dHE" % (N_HE - 6), 0.0, -1, z, N_HE - 6)
z = Z_UP0 - 0.5
z = blende("hinten_1_Anschluss_2HE", D, +1, z, 2, mit_d=4)
blende("hinten_2_Blind_2HE", D, +1, RAIL_Z0 + 2 * HE + 0.5, 2)

doc.recompute()

# --------------------------------------------------------------- Pruefung
kol = []
for n_ in neu:
    for t_ in tisch_teile:
        if not n_.Shape.BoundBox.intersect(t_.Shape.BoundBox):
            continue
        v = n_.Shape.common(t_.Shape).Volume
        if v > 0.5:
            kol.append((n_.Name, t_.Name, round(v, 1)))
for i, a in enumerate(neu):
    for b in neu[i + 1:]:
        if a.Shape.BoundBox.intersect(b.Shape.BoundBox):
            v = a.Shape.common(b.Shape).Volume
            if v > 0.5:
                kol.append((a.Name, b.Name, round(v, 1)))
print("Rack-Fuge: Fuge zwischen den Beinen %.1f mm, Lochabstand %.1f mm, lichte Weite %.1f mm, %d HE nutzbar, "
      "Gesamtbreite %.1f mm" % (GAP, (X_B - 10) - (W + 10), GAP - 40, N_HE, 2 * W + GAP))
print("Anbindung: %s" % ANBINDUNG)
print("Kollisionen: %d" % len(kol))
for k in kol[:30]:
    print("  ", k)
try:
    import FreeCADGui as Gui
    Gui.ActiveDocument.ActiveView.viewIsometric()
    Gui.SendMsgToActiveView("ViewFit")
except Exception:
    pass
