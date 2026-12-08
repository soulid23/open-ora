# -*- coding: utf-8 -*-
# open-ora | cad/macros/tischverbund_blende.py | v1 (08.12.2026) | ENTWURF (Idee Julian, Vorschlag zu ADR 0016)
#
# Stoss (Abstand 0) mit hochkant gestellter 19"-Blende als Beinverbinder:
#   Am Stoss stehen die Beine von Tisch A und B zusammen 80 mm breit. Eine 2-HE-Blende (88,1 breit, 482,6 lang, Stahl 2 mm)
#   wird hochkant vorn (und hinten) auf beide Beine geschraubt. Die Schrauben sitzen in den Nuten der Beine:
#   x = W - 20 (Bein A) und x = W + 20 (Bein B), also 40 mm auseinander, je oben und unten (Abstand 465,1 = Normlage der Ohren).
#   Die Normloecher einer 2-HE-Blende (Abstand 76,2) passen NICHT auf 40 mm -> 4 Loecher je Blende selbst bohren
#   (Bohrlehre als Druckteil moeglich). Optional 2 weitere Loecher in der Mitte.
# Oben zusaetzlich: 1-HE-U-Blende (Adam Hall 87221STL) liegend quer ueber den Stoss auf der 8080-Front, ohne Bohren
# (je Ohr trifft eins der zwei Normloecher die Nut).
# Die Laschen oben (MODE "stoss" in tischverbund.py) bleiben fuer die buendige Platte; hier nicht modelliert.
#
# Start in FreeCAD: exec(open(r"C:\dev\open-ora\cad\macros\tischverbund_blende.py", encoding="utf-8").read())

import os
import FreeCAD as App
import Part
from FreeCAD import Vector as V

REPO = r"C:\dev\open-ora"
TISCH = os.path.join(REPO, "cad", "macros", "tisch_8080_motedis.py")
_g = {"__name__": "__main__", "__file__": TISCH}
exec(compile(open(TISCH, encoding="utf-8").read(), TISCH, "exec"), _g)
src = App.getDocument(_g["DOC_NAME"])
W, D, P, T, Z_UP0 = _g["W"], _g["D"], _g["P"], _g["T"], _g["Z_UP0"]
COL = _g["COL"]

HE = 44.45
N_HE = 2
BL_B = N_HE * HE - 0.8          # 88,1
BL_L, BL_T = 482.6, 2.0
EAR = (BL_L - 465.1) / 2        # 8,75: Lochmitte vom Blendenende
Z_TOP = 625.0                   # Oberkante Blende (unter den Schubladen vorn, z 634,5)
Z0 = Z_TOP - BL_L
LOCH = 8.5
MITTE = True                    # zwei zusaetzliche Loecher in halber Hoehe
# Beinverbindung am Stoss: "platte" = Motedis Verbinderplatte Alu gelasert 78x156x5 8-Loch 40er (Standard, ohne Bohren),
#                          "blende2he" = 2-HE-Blende hochkant mit selbst gebohrten Loechern (Optik-Option)
#   "innen" = (Standard ab 08.12. spaet) dieselbe Motedis-Platte, aber innen: je Beinpaar eine auf der Innenseite
#             der Beine zwischen Eckstrebe und Querstrebe-Winkel (z 304..460), dazu eine mittig unter den beiden
#             Querholmen 8080 (Nut x W +/- 20). Front bleibt ganz frei.
try:
    BEIN
except NameError:
    BEIN = "innen"
try:
    FOREX_STOSS
except NameError:
    FOREX_STOSS = False          # Forex-Seitenwaende am Stoss weglassen (innen nicht sichtbar, sitzen in der Nut der oberen Platte)
IN_Z0 = 304.0                    # Beinplatte innen z 304..460 (frei: Eckstrebe bis 294,5, Winkel Y_unten ab 469,6)
PL_B, PL_L, PL_T = 78.0, 156.0, 5.0             # Motedis 78 x 156 x 5, Loecher 2 x 4 im 40er-Raster
PL_LOCH = 8.5                                   # Annahme (Datenblatt pruefen)
PL_ROWS = [(PL_L - 3 * 40.0) / 2 + k * 40.0 for k in range(4)]   # 18 / 58 / 98 / 138 vom unteren Rand
PL_Z0 = (625.0 - PL_L, 140.0)                   # obere Platte bis z 625 (unter den Schubladen), untere ab z 140
X_B = W                         # Stoss

DOC_NAME = "OpenORA_Stoss_Blende"
if DOC_NAME in App.listDocuments():
    App.closeDocument(DOC_NAME)
doc = App.newDocument(DOC_NAME)
groups = {}


def add(name, shape, color, group, transp=0):
    o = doc.addObject("Part::Feature", name)
    o.Shape = shape
    try:
        o.ViewObject.ShapeColor = color
        o.ViewObject.Transparency = transp
    except Exception:
        pass
    if group not in groups:
        groups[group] = doc.addObject("App::DocumentObjectGroup", group)
    groups[group].addObject(o)
    return o


tisch = []
for o in src.Objects:
    if o.TypeId != "Part::Feature" or o.Shape.isNull():
        continue
    try:
        c, tr = o.ViewObject.ShapeColor[:3], o.ViewObject.Transparency
    except Exception:
        c, tr = (0.7, 0.7, 0.7), 0
    for tag, dx in (("A", 0.0), ("B", X_B)):
        if not FOREX_STOSS and ((tag, o.Name) in (("A", "Forex_Seite_rechts"), ("B", "Forex_Seite_links"))):
            continue
        s = o.Shape.copy(); s.translate(V(dx, 0, 0))
        tisch.append(add("%s_%s" % (tag, o.Name), s, c, "Tisch_" + tag, tr))
App.closeDocument(src.Name)

neu = []


def mplatte(name, box_o, dims, normal, rows_axis, rows0):
    """Motedis-Platte 78x156x5: box_o Ecke, dims (dx,dy,dz), normal Achse der Schrauben ('y' oder 'z', Vorzeichen),
    Loecher x = W +/- 20, Reihen entlang rows_axis ab rows0 im 40er-Raster."""
    pl = Part.makeBox(*dims, box_o)
    ax, sg = normal
    pts = []
    for xx in (W - 20.0, W + 20.0):
        for r in PL_ROWS:
            pt = V(xx, box_o.y, box_o.z)
            if rows_axis == "z":
                pt.z = rows0 + r
            else:
                pt.y = rows0 + r
            pts.append(pt)
    for pt in pts:
        d = V(0, 1, 0) if ax == "y" else V(0, 0, 1)
        q = V(pt); setattr(q, ax, getattr(box_o, ax) - 8)
        pl = pl.cut(Part.makeCylinder(PL_LOCH / 2, 25, q, d))
    neu.append(add(name, pl, (0.80, 0.82, 0.85), "Verbinder innen"))
    t = dims[1] if ax == "y" else dims[2]
    for i, pt in enumerate(pts):
        q = V(pt)
        base = getattr(box_o, ax)
        setattr(q, ax, base + t if sg > 0 else base - 8.0)
        d = V(0, 1, 0) if ax == "y" else V(0, 0, 1)
        neu.append(add("%s_Schraube_%d" % (name, i), Part.makeCylinder(6.5, 8.0, q, d), COL["winkel"], "Verbinder innen"))


if BEIN == "innen":
    # Beine: Platte auf der Innenseite (vorn y = P, hinten y = D - P), Schraubenkoepfe zur Tischmitte
    mplatte("Platte_innen_Beine_vorn", V(W - PL_B / 2, P, IN_Z0), (PL_B, PL_T, PL_L), ("y", +1), "z", IN_Z0)
    mplatte("Platte_innen_Beine_hinten", V(W - PL_B / 2, D - P - PL_T, IN_Z0), (PL_B, PL_T, PL_L), ("y", -1), "z", IN_Z0)
    # oben: unter den beiden Querholmen 8080, mittig in der Tiefe, Koepfe nach unten
    y0 = D / 2 - PL_L / 2
    mplatte("Platte_innen_Holm", V(W - PL_B / 2, y0, Z_UP0 - PL_T), (PL_B, PL_L, PL_T), ("z", -1), "y", y0)
elif BEIN == "platte":
    for yn, y_face, sy in (("vorn", 0.0, -1), ("hinten", D, +1)):
        yb = y_face - PL_T if sy < 0 else y_face
        for lage, z0p in zip(("oben", "unten"), PL_Z0):
            pl = Part.makeBox(PL_B, PL_T, PL_L, V(W - PL_B / 2, yb, z0p))
            for xx in (W - 20.0, W + 20.0):
                for r in PL_ROWS:
                    pl = pl.cut(Part.makeCylinder(PL_LOCH / 2, 20, V(xx, yb - 8, z0p + r), V(0, 1, 0)))
            neu.append(add("Verbinderplatte_78x156_%s_%s" % (yn, lage), pl, (0.80, 0.82, 0.85), "Verbinder Beine"))
            for xx in (W - 20.0, W + 20.0):
                for r in PL_ROWS:
                    yk = yb - 8.0 if sy < 0 else yb + PL_T
                    neu.append(add("Schraube_%s_%s_%d_%d" % (yn, lage, int(xx), int(r)),
                                   Part.makeCylinder(6.5, 8.0, V(xx, yk, z0p + r), V(0, 1, 0)), COL["winkel"], "Verbinder Beine"))
else:
    zs = [Z0 + EAR, Z_TOP - EAR] + ([Z0 + BL_L / 2] if MITTE else [])
    for yn, y_face, sy in (("vorn", 0.0, -1), ("hinten", D, +1)):
        yb = y_face - BL_T if sy < 0 else y_face
        bl = Part.makeBox(BL_B, BL_T, BL_L, V(W - BL_B / 2, yb, Z0))
        for xx in (W - 20.0, W + 20.0):
            for zz in zs:
                bl = bl.cut(Part.makeCylinder(LOCH / 2, 10, V(xx, yb - 4, zz), V(0, 1, 0)))
        neu.append(add("Blende_2HE_hochkant_%s" % yn, bl, (0.12, 0.12, 0.13), "Verbinder Blende"))
        for xx in (W - 20.0, W + 20.0):
            for zz in zs:
                # DIN 912 M8: Kopf D13 x 8 vor der Blende, Schaft bis in die Nut (Nutenstein dort, nicht modelliert)
                yk = yb - 8.0 if sy < 0 else yb + BL_T
                kopf = Part.makeCylinder(6.5, 8.0, V(xx, yk, zz), V(0, 1, 0))
                neu.append(add("Schraube_%s_%d_%d" % (yn, int(xx), int(zz)), kopf, COL["winkel"], "Verbinder Blende"))
# --------------------------------------------------------------- oben: 1-HE-U-Blende quer ueber den Stoss (ohne Bohren)
# Adam Hall RACK U PAN 01 (87221STL): 483 x 44,5, Stahl 1,5, U-Profil 10 tief (Einbautiefe 8).
# Lochbild laut Adam-Hall-Zeichnung (von Julian, 08.12.): je Ohr ZWEI Langloecher 10 x 6,5 (laengs), 31,8 uebereinander,
# links/rechts 466 auseinander. Die Nutreihen der 8080-Front liegen 40 auseinander (z 700 / 740) -> nur EIN Loch je Ohr
# trifft eine Nut. Obere Loecher auf z = 740: Blende z 701,85..746,35 (ganz auf der 8080-Front), untere Loecher frei.
# Einbau: Schenkel des U nach AUSSEN (flache Seite liegt auf dem 8080 auf), sonst Distanzscheiben 8 mm unter den Ohren.
OBEN_1HE = True
U_B, U_H, U_T, U_D = 483.0, 44.5, 1.5, 10.0
U_LOCHABST, U_LOCH_V = 466.0, 31.8
U_LL, U_LB = 10.0, 6.5                        # Langloch 10 x 6,5 (laengs der Blende)
U_NUT = 740.0                                 # obere Nutreihe der 8080-Front -> obere Loecher
U_Z = U_NUT - U_LOCH_V / 2                    # Mitte der Blende = 724,1
U_SCHENKEL_L = U_LOCHABST - 2 * 20.0          # Schenkel nur zwischen den Ohren (Annahme, an der Zeichnung pruefen)
if OBEN_1HE:
    for yn, y_face, sy in (("vorn", 0.0, -1), ("hinten", D, +1)):
        x0 = W - U_B / 2
        z0 = U_Z - U_H / 2
        if sy < 0:
            yp, ys = y_face - U_T, y_face - U_D     # Platte liegt an, Schenkel nach vorn
        else:
            yp, ys = y_face, y_face + U_T
        pl = Part.makeBox(U_B, U_T, U_H, V(x0, yp, z0))
        xs0 = W - U_SCHENKEL_L / 2
        for zz in (z0, z0 + U_H - U_T):
            pl = pl.fuse(Part.makeBox(U_SCHENKEL_L, U_D - U_T, U_T, V(xs0, ys if sy < 0 else y_face + U_T, zz)))
        for xx in (W - U_LOCHABST / 2, W + U_LOCHABST / 2):
            for zz in (U_Z - U_LOCH_V / 2, U_Z + U_LOCH_V / 2):
                ll = Part.makeBox(U_LL - U_LB, 20, U_LB, V(xx - (U_LL - U_LB) / 2, y_face - 10, zz - U_LB / 2))
                ll = ll.fuse(Part.makeCylinder(U_LB / 2, 20, V(xx - (U_LL - U_LB) / 2, y_face - 10, zz), V(0, 1, 0)))
                ll = ll.fuse(Part.makeCylinder(U_LB / 2, 20, V(xx + (U_LL - U_LB) / 2, y_face - 10, zz), V(0, 1, 0)))
                pl = pl.cut(ll)
        neu.append(add("UPan_1HE_quer_%s" % yn, pl.removeSplitter(), (0.12, 0.12, 0.13), "Verbinder Blende"))
        for xx in (W - U_LOCHABST / 2, W + U_LOCHABST / 2):
            # Linsenkopf ISO 7380 M6 (Kopf D 10,5 x 3,3) auf dem Ohr
            yk = yp - 3.3 if sy < 0 else yp + U_T
            neu.append(add("Schraube_UPan_%s_%d" % (yn, int(xx)), Part.makeCylinder(5.25, 3.3, V(xx, yk, U_NUT), V(0, 1, 0)),
                           COL["winkel"], "Verbinder Blende"))

doc.recompute()

kol = []
for n_ in neu:
    for t_ in tisch:
        if n_.Shape.BoundBox.intersect(t_.Shape.BoundBox):
            v = n_.Shape.common(t_.Shape).Volume
            if v > 0.5:
                kol.append((n_.Name, t_.Name, round(v, 1)))
if BEIN == "innen":
    print("Verbinder innen: Beinplatten z %.0f..%.0f auf y = %.0f / %.0f, Holmplatte unter z %.0f, y %.0f..%.0f, Forex am Stoss: %s"
          % (IN_Z0, IN_Z0 + PL_L, P, D - P, Z_UP0, D / 2 - PL_L / 2, D / 2 + PL_L / 2, FOREX_STOSS))
elif BEIN == "platte":
    print("Beine: Motedis Verbinderplatte 78x156x5 (8 Loch 40er), oben z %.0f..%.0f, unten z %.0f..%.0f, je 8 x M8, "
          "x %.0f / %.0f" % (PL_Z0[0], PL_Z0[0] + PL_L, PL_Z0[1], PL_Z0[1] + PL_L, W - 20, W + 20))
else:
  print("Stoss mit Blende %d HE hochkant: Breite %.1f, Laenge %.1f, z %.1f..%.1f, Schrauben x %.0f / %.0f (Abstand 40), "
      "z %s" % (N_HE, BL_B, BL_L, Z0, Z_TOP, W - 20, W + 20, ", ".join("%.1f" % z for z in zs)))
if OBEN_1HE:
    print("Oben: U-Blende 1 HE quer, Schrauben x %.1f / %.1f (je %.0f vom Stoss) in Nut z %.0f, freie Loecher z %.1f, "
          "Blende z %.2f..%.2f (8080 680..760)" % (W - U_LOCHABST / 2, W + U_LOCHABST / 2, U_LOCHABST / 2, U_NUT,
                                                    U_Z - U_LOCH_V / 2, U_Z - U_H / 2, U_Z + U_H / 2))
print("Kollisionen: %d" % len(kol))
for k in kol[:20]:
    print("  ", k)
try:
    import FreeCADGui as Gui
    Gui.ActiveDocument.ActiveView.viewIsometric(); Gui.SendMsgToActiveView("ViewFit")
except Exception:
    pass
