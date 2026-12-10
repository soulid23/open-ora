# -*- coding: utf-8 -*-
"""
open-ora MobiRack: mobiles 19"-Rack mit Schubladen (Entwurf 10.12.2026), eigenes Makro, der Tisch bleibt unverändert.
(entstanden als „Schubladenwagen“ aus dem Werkstatttisch; Rahmen 4040, oben 8080 wie am Tisch)

Vorgaben (Julian, Interessent):
  - Packmaß 600 x 600 mm Grundfläche (Euro-Packmaß-Raster), Höhe wie der Tisch auf Rollen (~ 870 mm)
  - Rahmen nur aus 4040 (Beine, Ringe oben/unten, Mittelpfosten identisches Profil)
  - vorn eine Spalte 19"-Schubladen, 300 mm tief; hinten 19"-Rack für Steckdosenleisten und Blenden,
    Einspeisung über D-Dose (D20/Neutrik-D) in einer Blende, Stecker erst vor Ort
  - 4 Rollen Blue Wheels 100 (2 gebremst vorn), an Eckplatten unter Bein + unterem Ring
  - Seiten Siebdruck 7 mm wie im Casebau, Deckel vorn und hinten zum schnellen Abnehmen
  - keine Auszugsperre (Kippsicherheit wird gerechnet und ausgegeben)
  - Nutleisten oben ringsum frei (Seitenwände enden unter dem oberen Ring)

Rackleisten: Adam Hall 61535 (Stahl-L, Lochfläche 21, Schenkel 30, 2 mm; Lochmitte 12,45 mm vom Pfosten
angenommen wie im Tischmakro) -> Lochabstand 465,1 ergibt W = 570.
Koordinaten: x Breite (links 0), y Tiefe (vorn 0), z Höhe (Boden 0).
"""
import os
import FreeCAD as App
import Part

V = App.Vector
REPO = r"C:\dev\open-ora"

# ------------------------------------------------------------------ Parameter
P = 40.0
HE = 44.45
PITCH = 465.1
LEISTE_FL, LEISTE_SCH, LEISTE_T, LEISTE_LOCH = 21.0, 30.0, 2.0, 12.45
W = PITCH + 2 * LEISTE_LOCH + 2 * P              # 570
TIEFE_SCHUB = 450.0                               # Schubladen (bei 600 x 750 passen die üblichen 450 mm)
Y_MITTE = TIEFE_SCHUB                             # Vorderkante Mittelpfosten (hintere Leiste der Schubladen)
D = 658.0                                         # Rahmentiefe; + Deckel 44 + 41 (Mini-Butterfly mittig, halbe Länge 40) + Profile = 750
DECKEL_V, DECKEL_H, WAND = 44.0, 41.0, 9.5        # Deckeltiefen; Siebdruck 9,5 mm (passend zu Adam Hall 6107 / 6103)
PROF_T, CM_B = 1.5, 30.0                          # Alu-Wand der Caseprofile, Schenkel Casemaker 6107 (30 x 30)
HYB_B, HYB_H = 12.5, 16.0                         # Hybrid-Schließprofil 6103 (12,5 breit), Höhe beider Hälften zusammen (Annahme)
ROLLE_H, ECK_T, ECK_B = 133.0, 8.0, 150.0
ROLLE_AX_X, ROLLE_AUSL = 74.0, 34.0              # Lenkachse 74 von der Seite: Schwenkkreis bleibt unter Seitenwand + Profil
ROLLE_AX_Y = 52.0                                 # 50 von vorn/hinten: Rad schwenkt unter den Deckel (45 / 35)
ROLLE_PL, ROLLE_LB = (84.0, 102.0), (60.0, 80.0)  # Platte quer gedreht: 60 in x, 80 in y
ZB = ROLLE_H + ECK_T                              # 141 Unterkante Rahmen
ZT = 766.0                                        # Oberkante oberer Ring: mit 12er Platte 778 = Werkstatttisch ohne ESD
P_OBEN = 80.0                                     # oberer Ring 8080 (wie am Tisch): oben innere Nutreihe trägt die Platte,
                                                  # äußere Reihe frei; an der Seite untere Reihe hält Seitenteile/Deckel,
                                                  # obere Reihe frei
PLATTE = 12.0                                     # Siebdruck 12 mm (Spannweite klein, Querstrebe in der Mitte)
Z_IN0, Z_IN1 = ZB + P, ZT - P_OBEN                # 181 .. 770 lichte Höhe zwischen den Ringen
Z_SEITE = Z_IN1 + 40.0                            # Seitenteile und Deckel enden auf Mitte 8080 (untere Nutreihe z 790)
N_HE = int((Z_IN1 - Z_IN0 - 1.05) // HE)          # 14
Z_HE0 = Z_IN0 + 0.5                               # HE-Block unten angesetzt
SCHUB = (1, 1, 1, 1, 2, 2, 3)                     # von oben, Summe <= N_HE (Beispiel: 4 x 1, 2 x 2, 1 x 3 HE = 11 HE)
HINTEN = ("D", "SD", "SD")                       # oben: Anschlussblende D, 2 Steckdosenleisten, Rest Blindblenden
SD_TIEFE = 54.0                                   # Steckdosenleiste 1 HE, 8 Plätze, Einbautiefe 54, Kabel 2 m, Winkel umdrehbar
KG_4040, KG_4080, KG_8080 = 1.5, 2.6, 4.2         # kg/m (Richtwerte)
KG_SIEB = 0.70                                    # kg/dm3 Siebdruck Birke
KG_INHALT_HE = 4.0                                # Beladung je HE Schublade (Annahme)

DOC = "OpenORA_MobiRack"
if DOC in App.listDocuments():
    App.closeDocument(DOC)
doc = App.newDocument(DOC)
grps, parts = {}, {}
COL = {"alu": (0.75, 0.77, 0.80), "stahl": (0.45, 0.46, 0.48), "holz": (0.36, 0.24, 0.14), "platte": (0.55, 0.42, 0.26),
       "geraet": (0.16, 0.16, 0.18), "rolle": (0.15, 0.35, 0.75), "eck": (0.80, 0.82, 0.85), "deckel": (0.30, 0.20, 0.12)}


def add(name, shape, col, grp, kg=0.0, check=True, transp=0):
    o = doc.addObject("Part::Feature", name)
    o.Shape = shape
    try:
        o.ViewObject.ShapeColor = COL[col]
        o.ViewObject.Transparency = transp
    except Exception:
        pass
    if grp not in grps:
        grps[grp] = doc.addObject("App::DocumentObjectGroup", grp)
    grps[grp].addObject(o)
    parts[name] = dict(shape=shape, grp=grp, kg=kg, check=check)
    return o


def box(x0, y0, z0, x1, y1, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def p4040(name, x0, y0, z0, x1, y1, z1, grp="Rahmen"):
    s = box(x0, y0, z0, x1, y1, z1)
    L = max(x1 - x0, y1 - y0, z1 - z0)
    ax = [x1 - x0, y1 - y0, z1 - z0].index(L)
    c = [(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2]
    lo, hi = [x0, y0, z0], [x1, y1, z1]
    for k in range(3):                                # angedeutete Nut 8 x 3 im 40er-Raster auf den Längsflächen
        if k == ax:
            continue
        o_ = [i for i in range(3) if i not in (ax, k)][0]
        for side in (lo[k], hi[k]):
            m_ = lo[o_] + 20.0
            while m_ < hi[o_]:
                a = list(lo); b = list(hi)
                a[o_], b[o_] = m_ - 4, m_ + 4
                a[k], b[k] = (side, side + 3) if side == lo[k] else (side - 3, side)
                s = s.cut(box(*a, *b))
                m_ += 40.0
    q_ = sorted([x1 - x0, y1 - y0, z1 - z0])[:2]
    add(name, s, "alu", grp, kg=(KG_8080 if min(q_) > 60 else KG_4080 if max(q_) > 60 else KG_4040) * L / 1000)
    return L


# ------------------------------------------------------------------ Rahmen 4040
zuschnitt = []
for n, (x, y) in {"LV": (0, 0), "RV": (W - P, 0), "LH": (0, D - P), "RH": (W - P, D - P)}.items():
    zuschnitt.append(p4040("Bein_" + n, x, y, ZB, x + P, y + P, Z_IN1))
for yn, y in (("vorn", 0), ("hinten", D - P)):
    zuschnitt.append(p4040("X_unten_" + yn, P, y, ZB, W - P, y + P, ZB + P))
    yo = 0.0 if yn == "vorn" else D - P_OBEN
    zuschnitt.append(p4040("X_oben_8080_" + yn, 0, yo, Z_IN1, W, yo + P_OBEN, ZT))
for xn, x in (("links", 0), ("rechts", W - P)):
    zuschnitt.append(p4040("Y_unten_" + xn, x, P, ZB, x + P, D - P, ZB + P))
    xo = 0.0 if xn == "links" else W - P_OBEN
    zuschnitt.append(p4040("Y_oben_8080_" + xn, xo, P_OBEN, Z_IN1, xo + P_OBEN, D - P_OBEN, ZT))
    zuschnitt.append(p4040("Mittelpfosten_" + xn, x, Y_MITTE, Z_IN0, x + P, Y_MITTE + P, Z_IN1))
# Querstreben in der Mittelebene (wie am Tisch): oben 4080 hochkant zwischen den 8080-Seitenholmen (trägt die Platte mit),
# unten 4040 zwischen den unteren Seitenrohren; Anbindung I-SSV wie am Tisch
zuschnitt.append(p4040("Querstrebe_oben_4080", P_OBEN, Y_MITTE, Z_IN1, W - P_OBEN, Y_MITTE + P, ZT))
zuschnitt.append(p4040("Querstrebe_unten_4040", P, Y_MITTE, ZB, W - P, Y_MITTE + P, ZB + P))


# ------------------------------------------------------------------ Rackleisten (Adam Hall 61535, Stahl)
def leiste(name, x_wand, sx, y_fl, sy, z0=Z_IN0):
    """x_wand: Innenfläche des Pfostens, sx: Richtung ins Rack; y_fl: Lochfläche (Außenseite), sy: Schenkel zeigt nach sy."""
    xa, xb = sorted((x_wand, x_wand + sx * LEISTE_FL))
    fl = box(xa, min(y_fl, y_fl + sy * LEISTE_T), z0, xb, max(y_fl, y_fl + sy * LEISTE_T), Z_IN1)
    xs0, xs1 = sorted((x_wand, x_wand + sx * LEISTE_T))
    sch = box(xs0, min(y_fl, y_fl + sy * LEISTE_SCH), z0, xs1, max(y_fl, y_fl + sy * LEISTE_SCH), Z_IN1)
    add(name, fl.fuse(sch).removeSplitter(), "stahl", "Rackleisten", kg=0.9 * (Z_IN1 - Z_IN0) / 1000)


for xn, xw, sx in (("links", P, +1), ("rechts", W - P, -1)):
    leiste("Leiste_vorn_" + xn, xw, sx, 0.0, +1)                 # Schubladen vorn
    leiste("Leiste_mitte_" + xn, xw, sx, Y_MITTE, +1)            # Schubladen hinten (Rückwandhalterung)
    leiste("Leiste_hinten_" + xn, xw, sx, D, -1)                 # Rack hinten
X_LOCH = (P + LEISTE_LOCH, W - P - LEISTE_LOCH)

# ------------------------------------------------------------------ Schubladen vorn, Rack hinten
XC = W / 2
zt = Z_HE0 + N_HE * HE
schub_kg = []
assert sum(SCHUB) <= N_HE, "Schubladen passen nicht"
for k, n_ in enumerate(SCHUB):
    h = n_ * HE
    zd = zt - h
    bl = box(XC - 241.3, -2.0, zd + 0.4, XC + 241.3, 0.0, zt - 0.4)
    gr = box(XC - 60, -32.0, zd + h / 2 - 6, XC + 60, -2.0, zd + h / 2 + 6)        # Griff (Platzhalter 30 tief)
    ko = box(XC - 220.0, 0.0, zd + 4.0, XC + 220.0, TIEFE_SCHUB - 2.0, zt - 4.0)
    kg = 2.0 + 1.0 * n_ + KG_INHALT_HE * n_
    add("Schublade_%d_%dHE" % (k + 1, n_), bl.fuse(gr).fuse(ko), "geraet", "Schubladen", kg=kg)
    schub_kg.append((k + 1, n_, kg, zd + h / 2))
    zt = zd
zt = Z_HE0 + N_HE * HE
rest = N_HE - (len(HINTEN))
hinten = list(HINTEN) + ["B"] * 0
for k, typ in enumerate(hinten):
    zd = zt - HE
    pan = box(XC - 241.3, D, zd + 0.4, XC + 241.3, D + 2.0, zt - 0.4)
    if typ == "D":
        pan = pan.cut(Part.makeCylinder(12.0, 4, V(XC - 120, D - 1, zd + HE / 2), V(0, 1, 0)))
        body = Part.makeCylinder(13.0, 32.0, V(XC - 120, D - 32.0, zd + HE / 2), V(0, 1, 0))
        add("Anschlussblende_D", pan.fuse(body), "geraet", "Rack hinten", kg=0.6)
    elif typ == "SD":
        body = box(XC - 215, D - SD_TIEFE, zd + 2, XC + 215, D, zt - 2)
        add("Steckdosenleiste_%d" % k, pan.fuse(body), "geraet", "Rack hinten", kg=1.2)
    zt = zd
if rest > 0:
    pan = box(XC - 241.3, D, Z_HE0 + 0.4, XC + 241.3, D + 2.0, zt - 0.4)
    add("Blindblende_%dHE" % rest, pan, "geraet", "Rack hinten", kg=0.25 * rest)

# ------------------------------------------------------------------ Eckplatten, Rollen
for n, (cx, cy, sx, sy) in {"LV": (0, 0, 1, 1), "RV": (W, 0, -1, 1), "LH": (0, D, 1, -1), "RH": (W, D, -1, -1)}.items():
    x0, x1 = sorted((cx, cx + sx * ECK_B)); y0, y1 = sorted((cy, cy + sy * ECK_B))
    pl = box(x0, y0, ROLLE_H, x1, y1, ZB)
    # Senkschrauben M8 von unten: Bein (Kerngewinde), Nut Y_unten (x 20), Nut X_unten (y 20)
    for (hx, hy) in [(20, 20), (20, 60), (20, 100), (60, 20), (130, 20)]:
        pl = pl.cut(Part.makeCone(4.5, 9.0, 4.5, V(cx + sx * hx, cy + sy * hy, ROLLE_H - 0.01), V(0, 0, 1)))
    ax_, ay_ = cx + sx * ROLLE_AX_X, cy + sy * ROLLE_AX_Y
    for dx in (-ROLLE_LB[0] / 2, ROLLE_LB[0] / 2):           # Rolle: 4 x M8 in Gewinde der Eckplatte (M8x10)
        for dy in (-ROLLE_LB[1] / 2, ROLLE_LB[1] / 2):
            pl = pl.cut(Part.makeCylinder(3.4, ECK_T + 2, V(ax_ + dx, ay_ + dy, ROLLE_H - 1)))
    add("Eckplatte_" + n, pl, "eck", "Rollen", kg=2.7e-6 * pl.Volume)
    rp = box(ax_ - ROLLE_PL[0] / 2, ay_ - ROLLE_PL[1] / 2, ROLLE_H - 2.4, ax_ + ROLLE_PL[0] / 2, ay_ + ROLLE_PL[1] / 2, ROLLE_H)
    hs = Part.makeCylinder(32.0, ROLLE_H - 2.4 - 100.0 - 0.5, V(ax_, ay_, 100.5))
    wy = ay_ + sy * ROLLE_AUSL                                        # Rad nachlaufend nach innen (ungünstig für Kippen)
    rad = Part.makeCylinder(50.0, 36.0, V(ax_ - 18, wy, 50.0), V(1, 0, 0))
    gab = box(ax_ - 22, min(ay_, wy) - 6, 50.0, ax_ + 22, max(ay_, wy) + 6, 100.5).cut(box(ax_ - 19, min(ay_, wy) - 7, 0, ax_ + 19, max(ay_, wy) + 7, 99))
    add("Rolle_" + n + ("_gebremst" if n.endswith("V") else ""), rp.fuse(hs).fuse(rad).fuse(gab), "rolle", "Rollen", kg=1.0, check=False)

# ------------------------------------------------------------------ Seiten, Platte, Deckel (Siebdruck)
# Befestigung der Seitenwaende am Rahmen: Senkschraube DIN 7991 M6x16 + Hammermutter Nut 8 M6 in den Aussennuten.
# Rackdoktor baut die Waende und nietet die Beschlaege an; die unteren Casemaker der Seitenwaende kommen lose und werden
# zusammen mit der Wand an den Rahmen geschraubt (untere Reihe).
# (u = Abstand von der Vorderkante, v = Hoehe ueber Rahmenunterkante ZB). Freigehalten: Butterflys (v 95..197 / 388..490
# an den Kanten), Griffe (u 98..252 / 406..560, v 115..215), Hybridprofil an Vorder-/Hinterkante (u < 12).
SEITE_LOECHER = (
    [(u, 20.0) for u in (60.0, 195.0, 330.0, 465.0, 600.0)] +            # Y_unten 4040, Nut z 161 (liegt unter dem Casemaker: durch das Profil schrauben)
    [(u, Z_IN1 + 20.0 - ZB) for u in (110.0, 220.0, 330.0, 440.0, 550.0)] +  # Y_oben 8080 (y 80..578), untere Seitennut z 706
    [(20.0, v) for v in (60.0, 290.0, 530.0)] +                            # Bein vorn
    [(D - 20.0, v) for v in (60.0, 290.0, 530.0)] +                        # Bein hinten
    [(Y_MITTE + 20.0, v) for v in (60.0, 300.0, 450.0)])                   # Mittelpfosten
SENK_D, LOCH_D = 12.6, 6.4
loch_fehler = []
for xn, x0 in (("links", -WAND), ("rechts", W)):
    s = box(x0, 0, ZB, x0 + WAND, D, Z_SEITE)       # in die Aussennuten des Rahmens geschraubt
    aussen, sx = (x0, 1) if xn == "links" else (x0 + WAND, -1)
    for u, v in SEITE_LOECHER:
        y, z = u, ZB + v
        s = s.cut(Part.makeCylinder(LOCH_D / 2, WAND + 2, App.Vector(aussen - sx, y, z), App.Vector(sx, 0, 0)))
        if v > CM_B:   # untere Reihe: Senkung im losen Casemaker (wird mit der Wand verschraubt), im Holz nur Bohrung
            s = s.cut(Part.makeCone(SENK_D / 2, LOCH_D / 2, (SENK_D - LOCH_D) / 2, App.Vector(aussen - sx * 0.01, y, z), App.Vector(sx, 0, 0)))
        loch_fehler.append((xn, u, v, App.Vector(0.0 if xn == "links" else W, y, z) + App.Vector(sx * 1.5, 0, 0)))
    add("Seite_" + xn, s, "holz", "Siebdruck", kg=KG_SIEB * s.Volume / 1e6)
# Pruefung: Lochachse muss in einer Nut liegen (Punkt 1,5 mm im Profil = Luft) und Profil dahinter haben (Punkt 6 mm = Luft im Nutgrund)
_rahmen = [o.Shape for o in doc.Objects if o.TypeId == "Part::Feature" and "Rahmen" in [g.Name for g in o.InList]]
_nok = []
for xn, u, v, pt in loch_fehler:
    im_material = any(sh.isInside(pt, 0.01, True) for sh in _rahmen)
    vor_profil = any(sh.BoundBox.isInside(pt) for sh in _rahmen)
    if im_material or not vor_profil:
        _nok.append((xn, u, round(v, 1)))
print("Seitenwand-Befestigung: %d Loecher je Seite (DIN 7991 M6x16 + Hammermutter Nut 8 M6), nicht in Nut: %s"
      % (len(SEITE_LOECHER), _nok if _nok else 0))
pt = box(P_OBEN / 2, P_OBEN / 2, ZT, W - P_OBEN / 2, D - P_OBEN / 2, ZT + PLATTE)   # endet in der Profilmitte
add("Tischplatte", pt, "platte", "Siebdruck", kg=KG_SIEB * pt.Volume / 1e6)


def deckel(name, y_front, tiefe, sy):
    """Deckelschale: Platte außen + Rand 7 mm umlaufend; y_front = Rahmenfläche, sy = Richtung nach außen."""
    ya, yb = sorted((y_front, y_front + sy * tiefe))
    xa, xb, za, zb = -WAND, W + WAND, ZB, Z_SEITE        # wie die Seiten: obere Nutreihe bleibt auch beim Transport frei
    outer = box(xa, ya, za, xb, yb, zb)
    yi0, yi1 = sorted((y_front, y_front + sy * (tiefe - WAND)))
    inner = box(xa + WAND, yi0 - (1 if sy < 0 else 0), za + WAND, xb - WAND, yi1 + (1 if sy > 0 else 0), zb - WAND)
    s = outer.cut(inner)
    add(name, s, "deckel", "Deckel", kg=KG_SIEB * s.Volume / 1e6, transp=55)


deckel("Deckel_vorn", 0.0, DECKEL_V, -1)
deckel("Deckel_hinten", D, DECKEL_H, +1)
# Deckel oben: Schale aus Siebdruck, liegt innen plan auf der Tischplatte auf; der Rand umschließt den 8080-Ring
# (Nuten oben und an der Seite geschützt) und endet 1 mm über Seitenteilen und Frontdeckeln (Kante z = Z_SEITE).
z_auf = ZT + PLATTE                                     # Auflage = Oberseite Tischplatte
do = box(-WAND, -DECKEL_V, Z_SEITE + 1.0, W + WAND, D + DECKEL_H, z_auf + WAND)
di = box(0.0, -DECKEL_V + WAND, Z_SEITE, W, D + DECKEL_H - WAND, z_auf)
add("Deckel_oben", do.cut(di), "deckel", "Deckel", kg=KG_SIEB * do.cut(di).Volume / 1e6, transp=55)

# ------------------------------------------------------------------ Case-Hardware (nur Lage, nicht in der Kollisionsprüfung)
# Adam Hall 6107 Casemaker 30 x 30 (für 9,5 mm) auf allen Außenkanten, an den Trennfugen unterbrochen;
# Adam Hall 6103 Hybrid-Schließprofil (12,5 breit) in den Fugen Deckel/Korpus; Kugelecken oben (stapelbar).
X0, X1 = -WAND, W + WAND
Y0, Y1 = -DECKEL_V, D + DECKEL_H
Z0, Z1 = ZB, z_auf + WAND
ZF = Z_SEITE + 0.5                                       # Fuge Deckel oben / Korpus


def cm(name, a_, b_, ax, n1, n2):
    """Casemaker-L längs Achse ax von a_ bis b_ an der Außenkante; n1, n2 = Außennormalen der beiden Flächen,
    Kantenpunkt = Ecke des Außenquaders (ohne die Koordinate ax)."""
    sh = None
    for nn, other in ((n1, n2), (n2, n1)):
        lo, hi = [0, 0, 0], [0, 0, 0]
        for k in range(3):
            if k == ax:
                lo[k], hi[k] = a_, b_
            elif nn[k] != 0:                              # Dicke nach außen
                e = (X0, Y0, Z0)[k] if nn[k] < 0 else (X1, Y1, Z1)[k]
                lo[k], hi[k] = sorted((e, e + nn[k] * PROF_T))
            else:                                         # Schenkel 30 nach innen entlang -other
                e = (X0, Y0, Z0)[k] if other[k] < 0 else (X1, Y1, Z1)[k]
                lo[k], hi[k] = sorted((e, e - other[k] * CM_B))
        b = box(*lo, *hi)
        sh = b if sh is None else sh.fuse(b)
    add(name, sh, "eck", "Caseprofile", kg=0.35 * (b_ - a_) / 1000, check=False)


# senkrechte Kanten: unten Frontdeckel/Rückdeckel, oben Deckel oben
for xn, nx in (("links", -1), ("rechts", 1)):
    for yn, ny in (("vorn", -1), ("hinten", 1)):
        cm("CM_senkrecht_%s_%s_unten" % (xn, yn), Z0, ZF - HYB_H / 2, 2, (nx, 0, 0), (0, ny, 0))
        cm("CM_senkrecht_%s_%s_oben" % (xn, yn), ZF + HYB_H / 2, Z1, 2, (nx, 0, 0), (0, ny, 0))
    # Längskanten oben (Deckel oben) und unten (Frontdeckel | Seite | Rückdeckel)
    cm("CM_oben_%s" % xn, Y0, Y1, 1, (nx, 0, 0), (0, 0, 1))
    cm("CM_unten_%s_vorn" % xn, Y0, -HYB_H / 2, 1, (nx, 0, 0), (0, 0, -1))
    cm("CM_unten_%s_seite" % xn, HYB_H / 2, D - HYB_H / 2, 1, (nx, 0, 0), (0, 0, -1))
    cm("CM_unten_%s_hinten" % xn, D + HYB_H / 2, Y1, 1, (nx, 0, 0), (0, 0, -1))
for yn, ny in (("vorn", -1), ("hinten", 1)):
    cm("CM_quer_oben_%s" % yn, X0, X1, 0, (0, ny, 0), (0, 0, 1))
    cm("CM_quer_unten_%s" % yn, X0, X1, 0, (0, ny, 0), (0, 0, -1))


def hyb(name, lo, hi):
    add(name, box(*lo, *hi), "eck", "Caseprofile", kg=0.15 * max(hi[i] - lo[i] for i in range(3)) / 1000, check=False)


m_ = (HYB_B - WAND) / 2                                   # 1,5 Wand beidseitig
# Fuge Deckel oben (umlaufend auf z = ZF)
hyb("Hybrid_oben_links", (X0 - m_, Y0, ZF - HYB_H / 2), (X0 + WAND + m_, Y1, ZF + HYB_H / 2))
hyb("Hybrid_oben_rechts", (X1 - WAND - m_, Y0, ZF - HYB_H / 2), (X1 + m_, Y1, ZF + HYB_H / 2))
hyb("Hybrid_oben_vorn", (X0, Y0 - m_, ZF - HYB_H / 2), (X1, Y0 + WAND + m_, ZF + HYB_H / 2))
hyb("Hybrid_oben_hinten", (X0, Y1 - WAND - m_, ZF - HYB_H / 2), (X1, Y1 + m_, ZF + HYB_H / 2))
# Fugen Frontdeckel (y = 0) und Rückdeckel (y = D): senkrecht an den Seiten
for yn, yf in (("vorn", 0.0), ("hinten", D)):
    for xn, xa, xb in (("links", X0 - m_, X0 + WAND + m_), ("rechts", X1 - WAND - m_, X1 + m_)):
        hyb("Hybrid_%s_%s" % (yn, xn), (xa, yf - HYB_H / 2, Z0), (xb, yf + HYB_H / 2, ZF - HYB_H / 2))

# Kugelecken oben: Adam Hall 4124 (Kugelecke medium, dreischenklig, gekröpft für 30-mm-Kantenprofil), vereinfacht
for xn, xc, sx in (("links", X0, 1), ("rechts", X1, -1)):
    for yn, yc, sy in (("vorn", Y0, 1), ("hinten", Y1, -1)):
        legs = [box(min(xc, xc - sx * 2.0), min(yc, yc + sy * 50), Z1 - 50, max(xc, xc - sx * 2.0), max(yc, yc + sy * 50), Z1),
                box(min(xc, xc + sx * 50), min(yc, yc - sy * 2.0), Z1 - 50, max(xc, xc + sx * 50), max(yc, yc - sy * 2.0), Z1),
                box(min(xc, xc + sx * 50), min(yc, yc + sy * 50), Z1, max(xc, xc + sx * 50), max(yc, yc + sy * 50), Z1 + 2.0)]
        ball = Part.makeSphere(14.0, V(xc + sx * 22, yc + sy * 22, Z1))
        sh = legs[0].fuse(legs[1]).fuse(legs[2]).fuse(ball)
        add("Kugelecke_4124_%s_%s" % (xn, yn), sh, "stahl", "Caseprofile", kg=0.06, check=False)

# Griffe: Adam Hall 34082 Klappgriff medium (Schale 100 x 154, 8 tief < 9,5 Siebdruck: Profil dahinter stört nicht),
# je Seite zwei im unteren Drittel, vorn und hinten zum Tragen zu zweit, außerhalb der Butterflys (bis 66 von der Fuge)
GRIFF_Z = ZB + (Z_SEITE - ZB) / 3 - 30.0
GRIFF_YS = (175.0, D - 175.0)
hw = []
for xn, xo, sx in (("links", -WAND, -1), ("rechts", W + WAND, 1)):
    for k, gy in enumerate(GRIFF_YS):
        sch = box(min(xo, xo - sx * 8.0), gy - 77, GRIFF_Z - 50, max(xo, xo - sx * 8.0), gy + 77, GRIFF_Z + 50)
        bug = box(min(xo, xo - sx * 3.0), gy - 60, GRIFF_Z - 12, max(xo, xo - sx * 3.0), gy + 60, GRIFF_Z + 12)   # eingeklappt
        nm = "Griff_34082_%s_%d" % (xn, k)
        add(nm, sch.fuse(bug), "stahl", "Caseprofile", kg=0.36, check=False); hw.append(nm)


# Butterfly-Verschlüsse: Adam Hall 17233 HD Butterfly klein (Maßbild: Flansch 102 breit, über die Fuge 39 Haken-Seite +
# 66 Butterfly-Seite, Schale 9 tief, mit Öse für Vorhängeschloss). Haken auf dem Deckel (39 <= 44 / 41), Butterfly am Korpus.
# 9 tief < 9,5 Siebdruck: ragt nicht ins Bein (Mini 17373S mit 10 mm ragte 0,5 mm hinein).
BF_B, BF_HAKEN, BF_KORPUS, BF_T = 102.0, 39.0, 66.0, 9.0


def bfly(name, plane_ax, plane_v, sgn, ax_f, fuge, deckel_dir, ax_b, c_b):
    """plane_ax/plane_v/sgn: Außenfläche und Richtung nach innen; ax_f: Achse quer zur Fuge, fuge: Lage der Fuge,
    deckel_dir: +1/-1 Richtung zum Deckel entlang ax_f; ax_b: Achse entlang der Fuge (Breite), c_b: Mitte."""
    lo, hi = [0, 0, 0], [0, 0, 0]
    lo[plane_ax], hi[plane_ax] = sorted((plane_v, plane_v - sgn * BF_T))
    lo[ax_f], hi[ax_f] = sorted((fuge + deckel_dir * BF_HAKEN, fuge - deckel_dir * BF_KORPUS))
    lo[ax_b], hi[ax_b] = c_b - BF_B / 2, c_b + BF_B / 2
    add(name, box(*lo, *hi), "stahl", "Caseprofile", kg=0.15, check=False); hw.append(name)


h_lid = Z_SEITE - ZB
for yn, yf, dd in (("vorn", 0.0, -1), ("hinten", D, +1)):
    for xn, xo, sx in (("links", -WAND, -1), ("rechts", W + WAND, 1)):
        for k, zz in enumerate((ZB + 0.25 * h_lid, ZB + 0.75 * h_lid)):
            bfly("Butterfly_17233_%s_%s_%d" % (yn, xn, k), 0, xo, sx, 1, yf, dd, 2, zz)
for yn, yo, sy in (("vorn", -DECKEL_V, -1), ("hinten", D + DECKEL_H, 1)):
    for k, xx in enumerate((W * 0.25, W * 0.75)):
        bfly("Butterfly_17233_oben_%s_%d" % (yn, k), 1, yo, sy, 2, ZF, +1, 0, xx)
# Hardware gegen Rahmen und Rackleisten prüfen (Siebdruck darf sie aufnehmen)
for n_ in hw:
    for t_, pp in parts.items():
        if pp["grp"] in ("Rahmen", "Rackleisten") and parts[n_]["shape"].BoundBox.intersect(pp["shape"].BoundBox):
            v_ = parts[n_]["shape"].common(pp["shape"]).Volume
            if v_ > 0.5:
                print("Hardware ragt in %s: %s (%.0f mm3)" % (t_, n_, v_))
doc.recompute()

# ------------------------------------------------------------------ Prüfung
names = [n for n, p in parts.items() if p["check"]]
kol = []
for i, a in enumerate(names):
    sa = parts[a]["shape"]
    for b in names[i + 1:]:
        sb = parts[b]["shape"]
        if sa.BoundBox.intersect(sb.BoundBox):
            v = sa.common(sb).Volume
            if v > 1.0:
                kol.append((a, b, round(v, 1)))
# Rollen: nur gegen den Boden-Umriss (Schwenkkreis innerhalb der Grundfläche?)
schwenk = ROLLE_AUSL + 50.0
im_umriss = (ROLLE_AX_X - schwenk >= -(WAND + PROF_T)) and (ROLLE_AX_Y - schwenk >= -DECKEL_H)
bb = App.BoundBox()
for n, p in parts.items():
    bb.add(p["shape"].BoundBox)

# ------------------------------------------------------------------ Masse, Schwerpunkt, Kippen nach vorn
def masse(auszug=None):
    m, my, mz = 0.0, 0.0, 0.0
    for n, p in parts.items():
        if p["grp"] == "Deckel" or p["kg"] <= 0:
            continue
        c = p["shape"].BoundBox.Center
        y = c.y
        if auszug and n in auszug:
            y -= (TIEFE_SCHUB - 20.0)                     # voll ausgezogen (Vollauszug)
        m += p["kg"]; my += p["kg"] * y; mz += p["kg"] * c.z
    return m, my / m, mz / m


Y_KIPP_UNG = ROLLE_AX_Y + ROLLE_AUSL                   # Rad nachlaufend nach innen (ungünstig)
Y_KIPP_GUN = ROLLE_AX_Y - ROLLE_AUSL                   # Rad nach vorn geschwenkt
m0, y0_, z0_ = masse()
schub_namen = [n for n in parts if n.startswith("Schublade_")]
m1, y1_, _ = masse(auszug=schub_namen[:1])
m_all, y_all, _ = masse(auszug=schub_namen)
schwerste = max(schub_namen, key=lambda n: parts[n]["kg"])
m2, y2_, _ = masse(auszug=[schwerste])

print("MobiRack: %.0f x %.0f mm Rahmen, außen %.0f x %.0f x %.0f mm (B x T x H, mit Seiten und Deckeln)"
      % (W, D, bb.XLength, bb.YLength, bb.ZLength))
print("Rack: %d HE vorn (Schubladen %s = %d HE, %d mm tief), %d HE hinten | Lochabstand %.1f, lichte Weite %.1f"
      % (N_HE, "+".join(map(str, SCHUB)), sum(SCHUB), TIEFE_SCHUB, N_HE, X_LOCH[1] - X_LOCH[0], W - 2 * (P + LEISTE_FL)))
print("Arbeitshöhe %.0f mm (Platte %.0f mm, ohne ESD-Matte) | Rollen-Schwenkkreis im Umriss: %s" % (ZT + PLATTE, PLATTE, im_umriss))
print("Kollisionen: %d" % len(kol))
for k in kol[:20]:
    print("   ", k)
print("Masse ca. %.0f kg (mit Beladung %.0f kg/HE, ohne Deckel), Schwerpunkt y %.0f / z %.0f mm" % (m0, KG_INHALT_HE, y0_, z0_))
for lab, yy in (("alle zu", y0_), ("oberste auf", y1_), ("schwerste auf (%s)" % schwerste, y2_), ("ALLE auf", y_all)):
    ok_u = yy > Y_KIPP_UNG
    ok_g = yy > Y_KIPP_GUN
    print("  Kippen nach vorn, %-28s Schwerpunkt y %5.0f | Kippkante %3.0f (Rad innen): %s | %3.0f (Rad vorn): %s"
          % (lab + ":", yy, Y_KIPP_UNG, "steht" if ok_u else "KIPPT", Y_KIPP_GUN, "steht" if ok_g else "KIPPT"))
print("Zuschnitt: 8080 " + ", ".join("%.0f" % parts[n]["shape"].BoundBox.XLength if "X_oben" in n else "%.0f" % parts[n]["shape"].BoundBox.YLength for n in parts if "_oben_8080" in n)
      + " | 4040 " + ", ".join("%.0f" % max(parts[n]["shape"].BoundBox.XLength, parts[n]["shape"].BoundBox.YLength, parts[n]["shape"].BoundBox.ZLength) for n in parts if parts[n]["grp"] == "Rahmen" and "_oben_8080" not in n and "4080" not in n)
      + " | 4080 hochkant %.0f" % parts["Querstrebe_oben_4080"]["shape"].BoundBox.XLength)
try:
    import FreeCADGui as Gui
    Gui.ActiveDocument.ActiveView.viewIsometric()
    Gui.SendMsgToActiveView("ViewFit")
except Exception:
    pass
