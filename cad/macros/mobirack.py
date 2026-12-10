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
D = 670.0                                         # Rahmentiefe; + Deckel 45 + 35 = 750
DECKEL_V, DECKEL_H, WAND = 45.0, 35.0, 7.0        # Deckeltiefen, Siebdruck 7 mm
ROLLE_H, ECK_T, ECK_B = 133.0, 8.0, 150.0
ROLLE_AX_X, ROLLE_AUSL = 70.0, 34.0              # Lenkachse 70 von der Seite: Schwenkkreis endet 14 vor dem Rahmen (Packmaß 600)
ROLLE_AX_Y = 50.0                                 # 50 von vorn/hinten: Rad schwenkt unter den Deckel (45 / 35)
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
for xn, x0 in (("links", -WAND), ("rechts", W)):
    s = box(x0, 0, ZB, x0 + WAND, D, Z_SEITE)       # in die untere Nutreihe des 8080 geschraubt
    add("Seite_" + xn, s, "holz", "Siebdruck", kg=KG_SIEB * s.Volume / 1e6)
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
im_umriss = (ROLLE_AX_X - schwenk >= -(600.0 - W) / 2) and (ROLLE_AX_Y - schwenk >= -DECKEL_H)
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
