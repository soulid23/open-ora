# -*- coding: utf-8 -*-
"""
open-ora: Befestigung der Schubladenschienen vorn (Tisch 8080, FRONT_MODE "1HE"), 3D-Druck.

Die Zone ist nur 45,5 mm hoch (1 HE + 1,05) zwischen dem vorderen Träger 4040 (unten) und dem 8080 vorn (oben).
Zwei Winkel übereinander passen nicht, und neben den Schienen sitzen die Schubladen (2,5 mm Luft).
Deshalb wird alles auf der Rückseite der Schienen befestigt:

  OO-VB-051  Winkel schmal   2 Stk  äußere Schienen oben: 20 breit, 1 x M6 in die Nut der 20-mm-Rückseite,
                                     1 x M8 in die hintere Unterseiten-Nut des 8080 (y = 60)
  OO-VB-052  Winkel lang     1 Stk  Mittelstrebe oben: 40 breit, 2 x M6 in die Rückseite (Nuten bei x +-10),
                                     1 x M8 in die Unterseiten-Nut des 8080 (y = 60)
  OO-VB-053  Lasche gerade   2 Stk  äußere Schienen unten: Rückseite Schiene und Träger liegen in einer Ebene (y = 40),
                                     1 x M6 in die Schiene, 1 x M8 in die hintere Nut des Trägers
  OO-VB-054  Kröpflasche     1 Stk  Mittelstrebe unten: Rückseite der Strebe (y = 20) -> über den Träger -> Rückseite
                                     des Trägers (y = 40), 2 x M6 und 1 x M8

Schrauben: M6 = DIN 912 M6x12 + Nutenstein B-Typ M6, M8 = DIN 912 M8x16 + Nutenstein I-Typ M8.
Annahmen wie OO-VB-050: Zunge Nut 8 7,5 x 3,0 (gemessen), Zunge Nut 6 5,6 x 1,5 (angenommen, Probedruck).
Offen: äußere Schiene zusätzlich seitlich ans Bein (ersetzt den Winkel Bein/8080 vorn) - Schraubenkopf innen
kollidiert knapp mit dem Schubladenkorpus (siehe Bericht).
"""
import os
import FreeCAD as App
import Part
import Mesh

V = App.Vector
T = 6.0
LOCH_M8, LOCH_M6 = 8.6, 6.5
Z8_B, Z8_T = 7.5, 3.0
Z6_B, Z6_T = 5.6, 1.5
RIPPE = 3.0
REPO = r"C:\dev\open-ora"
STL_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "stl") \
    if "__file__" in globals() else os.path.join(REPO, "cad", "stl")
try:
    PRUEFEN
except NameError:
    PRUEFEN = True


def box(x0, y0, z0, x1, y1, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def winkel(LA, LB, B, posA, posB, m6, rippe_l):
    """Lokal wie OO-VB-050: Schenkel A entlang +x auf z = 0 (Profil 8080 bei z < 0), Schenkel B entlang +z an x = 0
    (Schiene bei x < 0), Breite y mittig. Die 8080-Nut läuft QUER zu Schenkel A (entlang y) bei x = posA."""
    s = box(0, -B / 2, 0, LA, B / 2, T).fuse(box(0, -B / 2, 0, T, B / 2, LB))
    for y0 in (-B / 2, B / 2 - RIPPE):
        tri = Part.makePolygon([V(T, y0, T), V(rippe_l, y0, T), V(T, y0, rippe_l), V(T, y0, T)])
        s = s.fuse(Part.Face(tri).extrude(V(0, RIPPE, 0)))
    s = s.fuse(box(posA - Z8_B / 2, -B / 2 + 1, -Z8_T, posA + Z8_B / 2, B / 2 - 1, 0))       # Zunge Nut 8 quer
    for yc in m6:
        s = s.fuse(box(-Z6_T, yc - Z6_B / 2, 1.0, 0, yc + Z6_B / 2, LB - 2.0))               # Zunge Nut 6
    s = s.cut(Part.makeCylinder(LOCH_M8 / 2, T + Z8_T + 2, V(posA, 0, -Z8_T - 1), V(0, 0, 1)))
    for yc in m6:
        s = s.cut(Part.makeCylinder(LOCH_M6 / 2, T + Z6_T + 2, V(-Z6_T - 1, yc, posB), V(1, 0, 0)))
    return s.removeSplitter()


def place(shape, origin, ex, ez):
    """lokales x -> ex, lokales z -> ez (Weltvektoren), y = z x x."""
    ey = ez.cross(ex)
    m = App.Matrix(ex.x, ey.x, ez.x, origin.x, ex.y, ey.y, ez.y, origin.y, ex.z, ey.z, ez.z, origin.z, 0, 0, 0, 1)
    s = shape.copy()
    s.transformShape(m)
    return s


# ------------------------------------------------------------------ Tischmaße (wie tisch_8080_motedis.py)
W, P = 1050.0, 40.0
Z_UP0 = 680.0
ZONE = 44.45 + 1.05
Z_TR1 = Z_UP0 - ZONE            # 634,5 Oberkante Träger 4040 vorn
Z_TR0 = Z_TR1 - P               # 594,5
Z_TRM = Z_TR0 + P / 2           # 614,5 Nut Rückseite Träger
# Winkel oben und Laschen unten teilen sich die 45,5 mm Schienenhöhe: Winkel z 650..680, Laschen bis 648/649
LB_O = 30.0                     # Schenkel B der Winkel oben
Z_M6_L = Z_TR1 + 7.0            # 641,5 M6 der geraden Lasche
L_TOP = Z_TR1 + 13.5            # 648 Oberkante gerade Lasche
STEG = 4.0                      # Steg der Kröpflasche auf dem Träger
Z_M6_K = Z_TR1 + 9.0            # 643,5 M6 der Kröpflasche (Kopf über dem Steg)
K_TOP = Z_TR1 + 14.5            # 649 Oberkante Kröpflasche
Y_8080_NUT = 60.0               # hintere Unterseiten-Nut des 8080 vorn
XM = W / 2

# ------------------------------------------------------------------ Teile (lokal / Welt)
w_schmal = winkel(LA=30.0, LB=LB_O, B=20.0, posA=Y_8080_NUT - 40.0, posB=18.0, m6=(0.0,), rippe_l=18.0)
w_lang = winkel(LA=50.0, LB=LB_O, B=40.0, posA=Y_8080_NUT - 20.0, posB=18.0, m6=(-10.0, 10.0), rippe_l=24.0)


def lasche(xc, yp=P):
    """gerade Lasche auf der Ebene y = yp (Rückseite Schiene/Pfosten + Rückseite Träger), Platte bei y > yp, Welt."""
    x0, x1 = xc - 10.0, xc + 10.0
    s = box(x0, yp, Z_TR0 + 3.0, x1, yp + 5.0, L_TOP)
    s = s.fuse(box(x0 + 1, yp - Z8_T, Z_TRM - Z8_B / 2, x1 - 1, yp, Z_TRM + Z8_B / 2))          # Zunge Nut 8 (Träger)
    s = s.fuse(box(xc - Z6_B / 2, yp - Z6_T, Z_TR1 + 1.5, xc + Z6_B / 2, yp, L_TOP - 1.0))      # Zunge Nut 6 (Schiene)
    s = s.cut(Part.makeCylinder(LOCH_M8 / 2, 12, V(xc, yp - 4, Z_TRM), V(0, 1, 0)))
    s = s.cut(Part.makeCylinder(LOCH_M6 / 2, 12, V(xc, yp - 4, Z_M6_L), V(0, 1, 0)))
    return s.removeSplitter()


def winkel_versetzt(m6y, LA=32.0, LB=LB_O, B=30.0, posA=20.0, posB=18.0):
    """OO-VB-057: wie Winkel schmal, aber die 8080-Nut läuft ENTLANG Schenkel A (Seitenholm), M8 bei y = 0,
    M6 seitlich versetzt bei y = m6y (Pfostenmitte), eine Rippe auf der Gegenseite."""
    s = box(0, -B / 2, 0, LA, B / 2, T).fuse(box(0, -B / 2, 0, T, B / 2, LB))
    y0 = B / 2 - RIPPE if m6y < 0 else -B / 2
    tri = Part.makePolygon([V(T, y0, T), V(22.0, y0, T), V(T, y0, 22.0), V(T, y0, T)])
    s = s.fuse(Part.Face(tri).extrude(V(0, RIPPE, 0)))
    s = s.fuse(box(1.0, -Z8_B / 2, -Z8_T, LA - 2.0, Z8_B / 2, 0))                          # Zunge Nut 8 längs
    s = s.fuse(box(-Z6_T, m6y - Z6_B / 2, 1.0, 0, m6y + Z6_B / 2, LB - 2.0))               # Zunge Nut 6
    s = s.cut(Part.makeCylinder(LOCH_M8 / 2, T + Z8_T + 2, V(posA, 0, -Z8_T - 1), V(0, 0, 1)))
    s = s.cut(Part.makeCylinder(LOCH_M6 / 2, T + Z6_T + 2, V(-Z6_T - 1, m6y, posB), V(1, 0, 0)))
    return s.removeSplitter()


def kroepf():
    """Mittelstrebe unten: Platte an y = 20 (Strebe), Steg auf dem Träger, Platte an y = 40 (Träger hinten), Welt."""
    x0, x1 = XM - 20.0, XM + 20.0
    yS = 20.0
    a = box(x0, yS, Z_TR1, x1, yS + T, K_TOP)                               # an der Strebe
    b = box(x0, yS, Z_TR1, x1, P + T, Z_TR1 + STEG)                       # Steg auf dem Träger
    c = box(x0, P, Z_TR0 + 3.0, x1, P + T, Z_TR1 + STEG)                  # an der Trägerrückseite
    s = a.fuse(b).fuse(c)
    s = s.fuse(box(x0 + 1, P - Z8_T, Z_TRM - Z8_B / 2, x1 - 1, P, Z_TRM + Z8_B / 2))
    for xc in (XM - 10.0, XM + 10.0):
        s = s.fuse(box(xc - Z6_B / 2, yS - Z6_T, Z_TR1 + 1.0, xc + Z6_B / 2, yS, K_TOP - 1.0))
        s = s.cut(Part.makeCylinder(LOCH_M6 / 2, 14, V(xc, yS - 4, Z_M6_K), V(0, 1, 0)))
    s = s.cut(Part.makeCylinder(LOCH_M8 / 2, 14, V(XM, P - 4, Z_TRM), V(0, 1, 0)))
    return s.removeSplitter()


ex_y, ez_dn = V(0, 1, 0), V(0, 0, -1)
teile = [
    ("VB051_Winkel_schmal_links", place(w_schmal, V(P + 10.0, P, Z_UP0), ex_y, ez_dn)),
    ("VB051_Winkel_schmal_rechts", place(w_schmal, V(W - P - 10.0, P, Z_UP0), ex_y, ez_dn)),
    ("VB052_Winkel_lang_mitte", place(w_lang, V(XM, 20.0, Z_UP0), ex_y, ez_dn)),
    ("VB053_Lasche_links", lasche(P + 10.0)),
    ("VB053_Lasche_rechts", lasche(W - P - 10.0)),
    ("VB054_Kroepflasche_mitte", kroepf()),
]

# hintere Auflage der Schubladen (tisch_8080_motedis.py SCHUBLADE_AUFLAGE): Pfosten y 412..452, Rückseite y 452
Y_AUF1 = 412.0 + P
w_vers_l = winkel_versetzt(-10.0)     # links: M8 in Holm-Nut x 60, M6 in Pfosten x 50
w_vers_r = winkel_versetzt(+10.0)     # rechts: M8 x 990, M6 x 1000
teile += [
    ("VB053_Lasche_Auflage_links", lasche(P + 10.0, Y_AUF1)),
    ("VB053_Lasche_Auflage_rechts", lasche(W - P - 10.0, Y_AUF1)),
    ("VB057_Winkel_versetzt_links", place(w_vers_l, V(P + 20.0, Y_AUF1, Z_UP0), ex_y, ez_dn)),
    ("VB057_Winkel_versetzt_rechts", place(w_vers_r, V(W - P - 20.0, Y_AUF1, Z_UP0), ex_y, ez_dn)),
]

# ------------------------------------------------------------------ STL (Druckausrichtung)
os.makedirs(STL_DIR, exist_ok=True)


def stl(name, s, rot=None):
    s = s.copy()
    if rot:
        s.rotate(V(0, 0, 0), *rot)
    bb = s.BoundBox
    s.translate(V(-bb.XMin, -bb.YMin, -bb.ZMin))
    Mesh.Mesh(s.tessellate(0.05)).write(os.path.join(STL_DIR, name + ".stl"))


stl("winkel_n6n8_schmal_probe", w_schmal, (V(1, 0, 0), -90))      # auf der Seite
stl("winkel_n6n8_lang_probe", w_lang, (V(1, 0, 0), -90))
stl("lasche_n6n8_probe", teile[3][1], (V(1, 0, 0), 90))           # Platte unten, Zungen oben
stl("kroepflasche_n6n8_probe", teile[5][1], (V(0, 1, 0), 90))     # auf der Seite (Profil liegt in der Ebene)
stl("winkel_n6n8_versetzt_links_probe", w_vers_l, (V(1, 0, 0), -90))
stl("winkel_n6n8_versetzt_rechts_probe", w_vers_r, (V(1, 0, 0), -90))
print("STL: winkel_n6n8_schmal / _lang / lasche_n6n8 / kroepflasche_n6n8 (_probe.stl), Volumen cm3:",
      ", ".join("%s %.1f" % (n, s.Volume / 1000) for n, s in teile))

# ------------------------------------------------------------------ Einbauprüfung
if PRUEFEN:
    TISCH = os.path.join(REPO, "cad", "macros", "tisch_8080_motedis.py")
    if "_TISCH_G" in globals():            # aus tisch_8080_motedis.py aufgerufen: vorhandenes Modell benutzen
        _g = _TISCH_G
    else:
        _g = {"__name__": "__main__", "__file__": TISCH, "_OHNE_DRUCKTEILE": True}
        exec(compile(open(TISCH, encoding="utf-8").read(), TISCH, "exec"), _g)
    assert _g["FRONT_MODE"] == "1HE", "nur fuer FRONT_MODE 1HE"
    assert abs(_g["Z_UP0"] - Z_UP0) < 1e-6 and abs(_g["W"] - W) < 1e-6
    tdoc = App.getDocument(_g["DOC_NAME"])
    tisch = [t for t in tdoc.Objects if t.TypeId == "Part::Feature" and not t.Shape.isNull()]
    kol, beruehrt = [], {}
    for n, s in teile:
        ob = tdoc.addObject("Part::Feature", n)
        ob.Shape = s
        try:
            ob.ViewObject.ShapeColor = (0.78, 0.46, 0.23)
        except Exception:
            pass
        for t in tisch:
            if not s.BoundBox.intersect(t.Shape.BoundBox):
                continue
            v = s.common(t.Shape).Volume
            if v > 0.5:
                kol.append((n, t.Name, round(v, 1)))
            elif s.distToShape(t.Shape)[0] < 0.05:
                beruehrt.setdefault(n, []).append(t.Name)
    for i, (na, sa) in enumerate(teile):
        for nb, sb in teile[i + 1:]:
            if sa.BoundBox.intersect(sb.BoundBox) and sa.common(sb).Volume > 0.5:
                kol.append((na, nb, round(sa.common(sb).Volume, 1)))
    tdoc.recompute()
    print("Vorn: %d Teile, Kollisionen: %d" % (len(teile), len(kol)))
    for k in kol:
        print("   ", k)
    for n, l in beruehrt.items():
        print("   %s liegt an: %s" % (n, ", ".join(sorted(set(x for x in l if not x.startswith("Schublade"))))))
