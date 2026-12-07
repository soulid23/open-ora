# open-ora | cad/macros/tischverbund.py | v4 (07.12.2026)
# v4 (07.12.2026): Fuge oben OFFEN (Vorgabe: Lampenarm muss in der Fuge an die Seitenflaechen beider Tische geschraubt werden
#     koennen). Kein durchgehender Fugentraeger mehr; die Seitenflaechen der 8080-Seitenholme (y 80..920, Nutreihen z 700/740)
#     bleiben frei. Laschen oben ueberbruecken die Fuge mit 2 Loechern. Neu: Fugenkonsole (U-Buegel, KONSOLE_Y) an beiden
#     Seitenflaechen mit Huelse fuer einen Lampenarm (Platzhalter); Pruefung des Schluesselraums SW 6 an jeder Schraube.
#     KONSOLE_MAT "druck" (Standard): Schenkel 12, Steg 16, Huelse D 36, zwei Rippen; STL nach cad/stl/ (Druck wie eingebaut,
#     Steg auf dem Bett). "alu": Schenkel 8, Steg 12, Huelse D 30 (gefraest).
# v3 (07.12.2026): Mutter und Schraubenkopf versenkt in der Backe (Sechskanttasche SW 13,3, 13 tief, gleiche Tasche fuer
#     Mutter ISO 4032 M8 und Kopf DIN 912 M8, damit A und B dasselbe Teil bleiben), Aussenkanten gerundet R 3.
# v2: Spaltbreite "schmal" (10 mm) und VERBINDER = "klammer": gedruckte Spannklammer mit Hakensteg fuer Nut 8 (Motedis I-Typ)
#     und Flugelmutter, nach dem Prinzip der Buehnen-Podestverbinder. Eine Backe fuer alle Spaltbreiten (B = A um 180 Grad gedreht),
#     Distanz 0 / 10 (gedrucktes Distanzstueck) / 80 mm (Fugensaeule). Pruefung gegen den echten Nutquerschnitt (STEP), Einsetzen
#     (gerade in die Nut, dann 3 mm seitlich) wird mit geprueft. STL-Export nach cad/stl/.
# Verbinder fuer den Tischverbund nach ADR 0016 (Entwurf), Tisch 8080 v2 (1050 x 1000, ADR 0017).
# Zwei Tische nebeneinander, vereinfachtes Rahmenmodell (nur die Teile an der Verbindungsseite, als Quader), dazu die Verbinder.
#   MODE "stoss": Abstand 0 mm. Laschen oben (2 Loch) ueber die Werkzeugschienen, Beinlaschen vorn und hinten.
#   MODE "schmal": Abstand 10 mm (nur VERBINDER "klammer"), Distanzstuecke zwischen den Beinen.
#   MODE "fuge" : Abstand 80 mm. Fugentraeger 8080 + 2 Fugensaeulen 4080, Laschen oben (4 Loch), Beinlaschen (8 Loch).
#   VERBINDER "laschen" (Alu, verschraubt) | "klammer" (gedruckt, Flugelmutter, an den Stirnseiten der Beine)
# Grundregel: Tische werden nie zwischen zwei aneinanderliegenden Flaechen verschraubt (dort kommt kein Werkzeug hin),
#   sondern immer mit Flachverbindern ueber eine dritte Flaeche (oben, vorn, hinten). Alle Loecher im 40-mm-Raster, M8, Nut 8.
# Keine Laschen von unten: in der unteren aeusseren Nut der 8080-Seitenholme (x = 20 vom Rand) steckt die Forex-Seitenwand.
# Pruefungen: Kollision Verbinder gegen Rahmen, Platte, Forex, Schubladen samt Auszugsraum; jedes Loch liegt auf einer Nutmitte
#   einer Laengsflaeche (nicht auf einer Stirnflaeche).
# Start in FreeCAD: exec(open(r"C:\dev\open-ora\cad\macros\tischverbund.py", encoding="utf-8").read())
#   Modus vorher setzen: MODE = "fuge" (oder "stoss"), sonst gilt der Standard unten.

import os
import csv
import FreeCAD as App
import Part
from FreeCAD import Vector as V

REPO = r"C:\dev\open-ora"
try:
    MODE
except NameError:
    MODE = "fuge"                     # "stoss" | "fuge"
try:
    VERBINDER
except NameError:
    VERBINDER = "laschen"             # "laschen" | "klammer"
try:
    FRONT_MODE
except NameError:
    FRONT_MODE = "1HE"                # Schubladen vorn wie tisch_8080_motedis.py (fuer die Kollisionspruefung)
try:
    KONSOLE_Y
except NameError:
    KONSOLE_Y = (260.0,)              # Fugenkonsole(n) fuer Lampenarm: Anfang in y (80 lang); nicht unter die Laschen oben legen
try:
    SAEULE_HINTEN_H
except NameError:
    SAEULE_HINTEN_H = 760.0           # Oberkante hintere Fugensaeule; 1460 = gemeinsame Lichtrahmen-Stuetze (Frage 11)

# ---------------- Tisch (Werte aus tisch_8080_motedis.py v2) ----------------
W, D, P, T = 1050.0, 1000.0, 40.0, 80.0
Z_UP0, Z_UP1 = 680.0, 760.0
PLATE_T = 20.0                        # Siebdruck 18 + ESD 2
PLATE_INSET = 40.0
FOOT = 50.0
Z_LOW0, Z_LOW1 = 505.6, 545.6
SLOT_INS, FOREX_T = 8.0, 5.0
GAP = {"stoss": 0.0, "schmal": 10.0, "fuge": 80.0}[MODE]
assert not (MODE == "schmal" and VERBINDER == "laschen"), "Schmalfuge nur mit VERBINDER = 'klammer'"
X_B = W + GAP                          # linke Kante von Tisch B

# ---------------- Verbinder ----------------
LT_OBEN = 6.0                          # Laschen oben: 6 mm, Oberkante 766 < Plattenoberkante 780
LT_BEIN = 8.0                          # Beinlaschen: 8 mm
LASCHE_Y = (120.0, 500.0, 880.0)       # Lage der Laschen oben (Seitenholme y 80..920)
BEIN_Z = ((140.0, 260.0), (560.0, 680.0))   # Beinlaschen unten und oben (je 120 hoch, Loecher 20 vom Rand und 100)
LOCH_D, LANG = 9.0, 5.0                # Langloch 9 x 14 quer zur Fuge: +-2,5 mm Ausgleich

DOC_NAME = "OpenORA_Tischverbund_%s_%s" % (MODE, VERBINDER)
if DOC_NAME in App.listDocuments():
    App.closeDocument(DOC_NAME)
doc = App.newDocument(DOC_NAME)

COL = {"8080": (0.76, 0.78, 0.80), "4040": (0.76, 0.78, 0.80), "4080": (0.62, 0.66, 0.72), "platte": (0.55, 0.40, 0.25),
       "forex": (0.09, 0.09, 0.11), "schublade": (0.18, 0.18, 0.20), "lasche": (0.91, 0.46, 0.23), "fuss": (0.1, 0.1, 0.1),
       "raum": (0.9, 0.2, 0.2)}
parts = {}
groups = {}


def grp(name):
    if name not in groups:
        groups[name] = doc.addObject("App::DocumentObjectGroup", name)
    return groups[name]


def add(name, shape, kind, group, box=None, profil=False, check=True, transp=0, show=True):
    o = doc.addObject("Part::Feature", name)
    o.Shape = shape
    try:
        o.ViewObject.ShapeColor = COL[kind]
        o.ViewObject.Transparency = transp
        o.ViewObject.Visibility = show
    except Exception:
        pass
    grp(group).addObject(o)
    parts[name] = dict(shape=shape, kind=kind, group=group, box=box, profil=profil, check=check)
    return o


def quader(name, kind, group, x0, y0, z0, dx, dy, dz, profil=False, **kw):
    s = Part.makeBox(dx, dy, dz, V(x0, y0, z0))
    return add(name, s, kind, group, box=(x0, y0, z0, dx, dy, dz), profil=profil, **kw)


ASSETS = r"C:\dev\open-ora-assets\motedis"
SEC40 = None
if VERBINDER == "klammer":
    _p = os.path.join(ASSETS, "P40L_N8_I.stp")
    if os.path.exists(_p):
        _st = Part.read(_p)
        _bb = _st.BoundBox
        _sl = _st.slice(V(0, 0, 1), _bb.ZMin + _bb.ZLength / 2)
        SEC40 = Part.makeFace(_sl, "Part::FaceMakerBullseye")
        SEC40.translate(V(-_bb.XMin, -_bb.YMin, -SEC40.BoundBox.ZMin))
    print("Nutquerschnitt 4040 aus STEP:" if SEC40 else "STEP fehlt, Beine als Quader (Klammer nicht pruefbar):", _p)


def tisch(tag, x0):
    g = "Tisch_" + tag
    for n, (x, y) in {"LV": (0, 0), "RV": (W - P, 0), "LH": (0, D - P), "RH": (W - P, D - P)}.items():
        nm = "%s_Bein_%s" % (tag, n)
        quader(nm, "4040", g, x0 + x, y, FOOT, P, P, Z_UP0 - FOOT, profil=True)
        if SEC40 is not None:                       # echter Querschnitt fuer die Kollisionspruefung der Klammer
            sh = SEC40.extrude(V(0, 0, Z_UP0 - FOOT)); sh.translate(V(x0 + x, y, FOOT))
            parts[nm]["shape"] = sh; doc.getObject(nm).Shape = sh
        add("%s_Fuss_%s" % (tag, n), Part.makeCylinder(40, 12, V(x0 + x + 20, y + 20, 0)), "fuss", g)
    quader(tag + "_X8080_vorn", "8080", g, x0, 0, Z_UP0, W, T, T, profil=True)
    quader(tag + "_X8080_hinten", "8080", g, x0, D - T, Z_UP0, W, T, T, profil=True)
    quader(tag + "_Y8080_links", "8080", g, x0, T, Z_UP0, T, D - 2 * T, T, profil=True)
    quader(tag + "_Y8080_rechts", "8080", g, x0 + W - T, T, Z_UP0, T, D - 2 * T, T, profil=True)
    quader(tag + "_Y_unten_links", "4040", g, x0, P, Z_LOW0, P, D - 2 * P, P, profil=True)
    quader(tag + "_Y_unten_rechts", "4040", g, x0 + W - P, P, Z_LOW0, P, D - 2 * P, P, profil=True)
    quader(tag + "_Platte", "platte", g, x0 + PLATE_INSET, PLATE_INSET, Z_UP1, W - 2 * PLATE_INSET, D - 2 * PLATE_INSET, PLATE_T,
           transp=30)
    # Forex-Seitenwand in der Nut (x = 20 vom Rand), z von unterem Rahmen bis 8 mm in die untere Nut des 8080
    for side, xm in (("links", 20.0), ("rechts", W - 20.0)):
        quader("%s_Forex_Seite_%s" % (tag, side), "forex", g, x0 + xm - FOREX_T / 2, P - SLOT_INS, Z_LOW1 - SLOT_INS,
               FOREX_T, D - 2 * P + 2 * SLOT_INS, Z_UP0 + SLOT_INS - (Z_LOW1 - SLOT_INS))
    if FRONT_MODE != "aus":
        zt, zb = Z_UP0 - 0.5, Z_UP0 - 0.5 - 44.45
        quader(tag + "_Schublade_Blenden", "schublade", g, x0 + 41.15, -2.0, zb, 967.7, 2.0, 44.45)
        # Auszugsraum: die Blenden fahren bis ca. 590 mm nach vorn
        quader(tag + "_Schublade_Auszug", "raum", g, x0 + 41.15, -592.0, zb, 967.7, 590.0, 44.45, transp=85, show=False)


tisch("A", 0.0)
tisch("B", X_B)

# ---------------- Fugenmodul (nur MODE "fuge") ----------------
if MODE == "fuge":
    g = "Fugenmodul"
    xf = W
    # v4: kein Fugentraeger mehr, die Fuge bleibt oben offen (Seitenflaechen frei fuer Module)
    quader("Fugensaeule_vorn_4080", "4080", g, xf, 0, FOOT, GAP, P, Z_UP1 - FOOT, profil=True)
    quader("Fugensaeule_hinten_4080", "4080", g, xf, D - P, FOOT, GAP, P, SAEULE_HINTEN_H - FOOT, profil=True)
    for y in (20.0, D - 20.0):
        for dx in (20.0, 60.0):
            add("Fugenfuss_%d_%d" % (y, dx), Part.makeCylinder(18, 12, V(xf + dx, y, 0)), "fuss", g)

# ---------------- Laschen ----------------
holes = []        # (Laschenname, Punkt auf der Anlageflaeche, Normale in das Profil)


def lasche(name, x0, y0, z0, dx, dy, dz, pts, normal, group="Verbinder"):
    s = Part.makeBox(dx, dy, dz, V(x0, y0, z0))
    n = V(*normal)
    for p in pts:
        p = V(*p)
        ax = n * -1                                     # Bohrung von der Anlageflaeche nach aussen
        # Langloch quer zur Fuge (x-Richtung)
        for off in (-LANG / 2, LANG / 2):
            s = s.cut(Part.makeCylinder(LOCH_D / 2, 40, p + V(off, 0, 0) - ax * 1, ax))
        if abs(n.z) > 0.5:
            s = s.cut(Part.makeBox(LANG, LOCH_D, 40, V(p.x - LANG / 2, p.y - LOCH_D / 2, min(p.z, p.z + ax.z * 40))))
        else:
            s = s.cut(Part.makeBox(LANG, 40, LOCH_D, V(p.x - LANG / 2, min(p.y, p.y + ax.y * 40), p.z - LOCH_D / 2)))
        holes.append((name, p, n))
    add(name, s, "lasche", group)


if VERBINDER == "laschen":
    xs_oben = {"stoss": (W - 20.0, W + 20.0), "fuge": (W - 20.0, W + GAP + 20.0)}[MODE]   # v4: ueber die offene Fuge
    for i, y in enumerate(LASCHE_Y):
        xa, xb = xs_oben[0] - 20.0, xs_oben[-1] + 20.0
        lasche("Lasche_oben_%d_%dLoch" % (i + 1, len(xs_oben)), xa, y - 20.0, Z_UP1, xb - xa, 40.0, LT_OBEN,
               [(x, y, Z_UP1) for x in xs_oben], (0, 0, -1))

    xs_bein = {"stoss": (W - 20.0, W + 20.0), "fuge": (W - 20.0, W + 20.0, W + 60.0, W + GAP + 20.0)}[MODE]
    for face, y_face, ny in (("vorn", 0.0, +1), ("hinten", D, -1)):
        for k, (z0, z1) in enumerate(BEIN_Z):
            xa, xb = xs_bein[0] - 18.0, xs_bein[-1] + 18.0   # 2 mm Abstand zu den Schubladenblenden (x <= 1008,85)
            y0 = y_face - LT_BEIN if ny > 0 else y_face
            pts = [(x, y_face, z) for x in xs_bein for z in (z0 + 20.0, z1 - 20.0)]
            lasche("Beinlasche_%s_%s_%dLoch" % (face, ("unten", "oben")[k], len(pts)), xa, y0, z0, xb - xa, LT_BEIN, z1 - z0,
                   pts, (0, ny, 0))


# ---------------- Fugenkonsole fuer Lampenarm (nur MODE "fuge", v4) ----------------
# U-Buegel: zwei Schenkel 8 mm an den Seitenflaechen von Tisch A und B (je 4 x M8 in beiden Nutreihen z 700/740),
# Steg unten (unter z 680) mit senkrechter Huelse fuer den Zapfen des Lampenarms. Verschraubt wird von innen (SW 6).
try:
    KONSOLE_MAT
except NameError:
    KONSOLE_MAT = "druck"                      # "druck" (PETG-CF/PA-CF/ASA) | "alu"
try:
    ZAPFEN_D
except NameError:
    ZAPFEN_D = 12.0                            # Zapfen des Lampenarms (am Arm messen!), Bohrung = ZAPFEN_D + 0,5
if KONSOLE_MAT == "druck":
    KS_T, KS_L, KS_STEG, HUELSE_D = 12.0, 80.0, 16.0, 36.0
else:
    KS_T, KS_L, KS_STEG, HUELSE_D = 8.0, 80.0, 12.0, 30.0
HUELSE_BOHR, HUELSE_TOP = ZAPFEN_D + 0.5, Z_UP1 + PLATE_T + 20.0
SCHL_REICH = 35.0                              # Platz fuer den kurzen Schenkel SW 6 hinter dem Schraubenkopf
konsolen, schl_raum = [], []
if MODE == "fuge":
    for i, y0 in enumerate(KONSOLE_Y):
        n = "Fugenkonsole_%d" % (i + 1)
        u = Part.makeBox(KS_T, KS_L, Z_UP1 - (Z_UP0 - KS_STEG), V(W, y0, Z_UP0 - KS_STEG))
        u = u.fuse(Part.makeBox(KS_T, KS_L, Z_UP1 - (Z_UP0 - KS_STEG), V(W + GAP - KS_T, y0, Z_UP0 - KS_STEG)))
        u = u.fuse(Part.makeBox(GAP, KS_L, KS_STEG, V(W, y0, Z_UP0 - KS_STEG)))
        xc, yc = W + GAP / 2, y0 + KS_L / 2
        u = u.fuse(Part.makeCylinder(HUELSE_D / 2, HUELSE_TOP - (Z_UP0 - KS_STEG), V(xc, yc, Z_UP0 - KS_STEG)))
        if KONSOLE_MAT == "druck":                 # Rippe in y ueber den Steg, niedrig genug fuer den Schluesselweg (z 696,5)
            u = u.fuse(Part.makeBox(8.0, KS_L, 14.0, V(xc - 4.0, y0, Z_UP0)))
        u = u.removeSplitter()
        u = u.cut(Part.makeCylinder(HUELSE_BOHR / 2, HUELSE_TOP - Z_UP0 + KS_STEG + 2, V(xc, yc, Z_UP0 - KS_STEG - 1)))
        pts = []
        for side, xf_, nx in (("A", W, -1), ("B", W + GAP, +1)):
            for yy in (y0 + 14.0, y0 + KS_L - 14.0):   # Schrauben aussen, damit der Schluessel an der Huelse vorbeikommt
                for zz in (Z_UP0 + 20.0, Z_UP0 + 60.0):
                    u = u.cut(Part.makeCylinder(LOCH_D / 2, KS_T + 2, V(xf_ - nx * (KS_T + 1), yy, zz), V(nx, 0, 0)))
                    holes.append((n, V(xf_, yy, zz), V(nx, 0, 0)))
                    # Schraubenkopf DIN 912 M8 (D 13, 8 hoch) innen am Schenkel und Raum fuer den Schluessel SW 6
                    xk = xf_ - nx * KS_T
                    kopf = Part.makeCylinder(6.5, 8.0, V(xk, yy, zz), V(-nx, 0, 0))
                    pts.append(kopf)
                    xr0 = xk - nx * 8.0
                    schl_raum.append(("%s_%s_y%.0f_z%.0f" % (n, side, yy, zz),
                                      Part.makeBox(SCHL_REICH, 7.0, 7.0, V(min(xr0, xr0 - nx * SCHL_REICH), yy - 3.5, zz - 3.5))))
        add(n, u, "lasche", "Verbinder")
        add(n + "_Schrauben", pts[0].fuse(pts[1:]), "fuss", "Verbinder")
        if i == 0:
            KONSOLE_SHAPE = u.translated(V(-W, -y0, -(Z_UP0 - KS_STEG)))   # Druckteil, Steg auf z = 0
        konsolen.append(n)
        # Platzhalter Lampenarm (nicht geprueft): Zapfen, zwei Arme, Leuchtenkopf ueber dem Tisch
        zz0 = HUELSE_TOP
        arm = Part.makeCylinder(6.0, 60.0, V(xc, yc, zz0 - 40.0))
        p1, p2 = V(xc, yc, zz0 + 20.0), V(xc - 260.0, yc + 120.0, zz0 + 420.0)
        p3 = V(xc - 560.0, yc + 260.0, zz0 + 300.0)
        for a_, b_ in ((p1, p2), (p2, p3)):
            arm = arm.fuse(Part.makeCylinder(8.0, (b_ - a_).Length, a_, b_ - a_))
            arm = arm.fuse(Part.makeSphere(12.0, b_))
        kopf_l = Part.makeCylinder(90.0, 35.0, p3 - V(0, 0, 35.0))
        add(n + "_Lampenarm_Platzhalter", arm.fuse(kopf_l), "4080", "Platzhalter", check=False, transp=20)

# ---------------- Spannklammer (gedruckt) ----------------
# Backe A sitzt mit dem Hakensteg in der Nut von Bein A und zieht zur Nachbarseite (+x); Backe B ist dasselbe Teil um 180 Grad
# um die Flaechennormale gedreht. Koordinaten der Backe: Nutmitte x = 0, Anlageflaeche y = 0 (Profil bei y > 0), Hoehe z 0..KH.
KB, KT, KH = 34.0, 24.0, 60.0          # Backe: Breite (x), Dicke vor der Flaeche (y), Hoehe (z)
K_X0 = -18.0                           # Backe von x -18 bis +16 (bleibt auf der 40er Beinflaeche, 2 mm Rand)
STEG_X = (-0.5, 4.0)                   # Steg liegt an der Nutflanke der Nachbarseite (Nutoeffnung -4..+4)
STEG_T = 5.0                           # Steg-Tiefe in der Nut (Lippe ca. 4,5)
HAKEN_X, HAKEN_Y = (-0.5, 7.0), (5.0, 7.6)   # Haken hinter der Lippe: 3 mm Ueberstand, Hohlraum bis +-10 und Tiefe ca. 8
SCHIEB = 3.5                           # zum Einsetzen: Steg 3,5 mm zur Gegenseite versetzt gerade einschieben
ROD_Y, ROD_D = -12.0, 9.0              # Schraube M8 in Bohrung 9, 12 mm vor der Flaeche
TASCHE_SW, TASCHE_T = 13.3, 13.0       # Sechskanttasche aussen: Mutter ISO 4032 M8 (SW 13, 6,8 hoch) bzw. Kopf DIN 912 M8 (D 13, 8 hoch)
MUTTER_H, KOPF_H, KOPF_D = 6.8, 8.0, 13.0
RUND = 3.0                             # Radius an den Aussenkanten (nicht an der Anlageflaeche)
SCHRAUBEN_L = (50, 55, 60, 65, 70, 75, 80, 90, 100, 110, 120, 130, 140, 150, 160)   # DIN 912 M8, Handelslaengen
KLAMMER_Z = (150.0, 540.0)             # Unterkante der Klammern (unten / oben); oben unter dem Schubladen-Auszug (ab z 634,5)
DIST_T = GAP                           # Distanzstueck bei "schmal"


def _sechskant(sw, laenge, mitte, achse_x=True):
    """Sechskantprisma, Achse x, Spitze nach oben (+z, druckt ohne Stuetzen), Schluesselweite sw."""
    r = sw / 3 ** 0.5                       # Eckmass / 2
    import math
    pts = [V(0, r * math.sin(math.radians(a)), r * math.cos(math.radians(a))) for a in range(0, 360, 60)]
    w = Part.makePolygon(pts + [pts[0]])
    pr = Part.Face(w).extrude(V(laenge, 0, 0))
    pr.translate(mitte)
    return pr


def backe_lokal():
    b = Part.makeBox(KB, KT, KH, V(K_X0, -KT, 0))
    kanten = [e for e in b.Edges if not (abs(e.BoundBox.YMin) < 1e-6 and abs(e.BoundBox.YMax) < 1e-6)]
    b = b.makeFillet(RUND, kanten)          # alle Aussenkanten rund, Anlageflaeche y = 0 bleibt scharf und plan
    b = b.fuse(Part.makeBox(STEG_X[1] - STEG_X[0], STEG_T, KH, V(STEG_X[0], 0, 0)))
    b = b.fuse(Part.makeBox(HAKEN_X[1] - HAKEN_X[0], HAKEN_Y[1] - HAKEN_Y[0], KH, V(HAKEN_X[0], HAKEN_Y[0], 0)))
    b = b.removeSplitter()
    b = b.cut(Part.makeCylinder(ROD_D / 2, KB + 2, V(K_X0 - 1, ROD_Y, KH / 2), V(1, 0, 0)))
    # Tasche an der Aussenseite (Seite weg vom Nachbartisch = lokal -x)
    b = b.cut(_sechskant(TASCHE_SW, TASCHE_T + 1, V(K_X0 - 1, ROD_Y, KH / 2)))
    return b


BACKE = backe_lokal()


def platziere(shape, c, y_face, z0, zieh, face_sign):
    """shape lokal -> Welt. c = Nutmitte x, zieh = +1 (zieht nach +x) oder -1, face_sign = +1 Flaeche vorn (Profil bei +y)."""
    s = shape.copy()
    if zieh < 0:                            # Backe B: 180 Grad um die Flaechennormale (y-Achse)
        s.rotate(V(0, 0, KH / 2), V(0, 1, 0), 180)
    if face_sign < 0:                       # hinten: an der Ebene y = 0 spiegeln (Profil bei -y)
        s = s.mirror(V(0, 0, 0), V(0, 1, 0))
    s.translate(V(c, y_face, z0))
    return s


klammern = []
sl_ = {}
if VERBINDER == "klammer":
    c_a, c_b = W - 20.0, X_B + 20.0
    faces = [("hinten", D, -1)] + ([("vorn", 0.0, +1)] if FRONT_MODE != "voll" else [])
    for face, y_face, fs in faces:
        for k, z0 in enumerate(KLAMMER_Z):
            tag = "%s_%s" % (face, ("unten", "oben")[k])
            add("Backe_A_" + tag, platziere(BACKE, c_a, y_face, z0, +1, fs), "lasche", "Verbinder")
            add("Backe_B_" + tag, platziere(BACKE, c_b, y_face, z0, -1, fs), "lasche", "Verbinder")
            holes.append(("Backe_A_" + tag, V(c_a, y_face, z0 + KH / 2), V(0, fs, 0)))
            holes.append(("Backe_B_" + tag, V(c_b, y_face, z0 + KH / 2), V(0, fs, 0)))
            yr = y_face - fs * abs(ROD_Y)
            xa_out, xb_out = c_a + K_X0, c_b - K_X0          # Aussenflaechen der Backen
            x_kopf = xa_out + TASCHE_T                      # Kopfauflage = Taschengrund Backe A
            x_mut = xb_out - TASCHE_T                       # Mutterauflage = Taschengrund Backe B
            klemm = x_mut - x_kopf
            L = next(l for l in SCHRAUBEN_L if 1.5 <= l - klemm - MUTTER_H <= TASCHE_T - MUTTER_H)
            sl_[tag] = (L, klemm)
            kopf = Part.makeCylinder(KOPF_D / 2, KOPF_H, V(x_kopf - KOPF_H, yr, z0 + KH / 2), V(1, 0, 0))
            schaft = Part.makeCylinder(4.0, L, V(x_kopf, yr, z0 + KH / 2), V(1, 0, 0))
            mutter = _sechskant(13.0, MUTTER_H, V(x_mut, yr, z0 + KH / 2))
            add("Schraube_" + tag, kopf.fuse([schaft, mutter]), "fuss", "Verbinder")
            klammern.append(tag)
            if MODE == "schmal":
                yd = y_face if fs > 0 else y_face - P
                add("Distanz_" + tag, Part.makeBox(DIST_T, P, KH, V(W, yd, z0)), "lasche", "Verbinder")

doc.recompute()

# ---------------- Pruefung 1: Kollisionen ----------------
EPS = 1e-3
conn = [n for n, p in parts.items() if p["group"] in ("Verbinder",)]
other = [n for n, p in parts.items() if p["group"] != "Verbinder" and p["check"]]
coll = []
for c in conn:
    for o in other:
        if parts[c]["shape"].BoundBox.intersect(parts[o]["shape"].BoundBox):
            v = parts[c]["shape"].common(parts[o]["shape"]).Volume
            if v > EPS:
                coll.append((c, o, v))
for i, a in enumerate(conn):
    for b in conn[i + 1:]:
        if parts[a]["shape"].BoundBox.intersect(parts[b]["shape"].BoundBox):
            v = parts[a]["shape"].common(parts[b]["shape"]).Volume
            if v > EPS:
                coll.append((a, b, v))
if MODE == "fuge":
    fm = [n for n, p in parts.items() if p["group"] == "Fugenmodul" and p["profil"]]
    for f in fm:
        for o in [n for n, p in parts.items() if p["group"].startswith("Tisch_")]:
            v = parts[f]["shape"].common(parts[o]["shape"]).Volume
            if v > EPS:
                coll.append((f, o, v))
    # Schluesselraum SW 6 an jeder Schraube der Fugenkonsole: darf nichts schneiden (ausser Luft)
    alle = [n for n, p in parts.items() if p["check"] and not n.endswith("_Schrauben")]
    for rn, rs in schl_raum:
        for o in alle:
            if rs.BoundBox.intersect(parts[o]["shape"].BoundBox):
                v = rs.common(parts[o]["shape"]).Volume
                if v > EPS:
                    coll.append(("Schluesselraum " + rn, o, v))

# ---------------- Pruefung 2: Loch auf Nutmitte einer Laengsflaeche ----------------
def nut_ziel(p, n):
    for name, d in parts.items():
        if not d["profil"]:
            continue
        x0, y0, z0, dx, dy, dz = d["box"]
        lo, size = [x0, y0, z0], [dx, dy, dz]
        hi = [lo[i] + size[i] for i in range(3)]
        q, nn = [p.x, p.y, p.z], [n.x, n.y, n.z]
        a = [i for i in range(3) if abs(nn[i]) > 0.5][0]
        face = lo[a] if nn[a] > 0 else hi[a]           # Normale zeigt in das Profil
        if abs(q[a] - face) > 0.01:
            continue
        if not all(lo[i] - 0.01 <= q[i] <= hi[i] + 0.01 for i in range(3) if i != a):
            continue
        L = size.index(max(size))
        if L == a:
            return name, "Stirnflaeche"
        across = [i for i in range(3) if i not in (a, L)][0]
        off = q[across] - lo[across]
        ok = abs((off - 20.0) % 40.0) < 0.01 or abs((off - 20.0) % 40.0 - 40.0) < 0.01
        return name, ("Nut %.0f mm vom Rand" % off) if ok else ("keine Nut (%.1f mm vom Rand)" % off)
    return None, "kein Profil"


bad = []
targets = {}
for lname, p, n in holes:
    tgt, info = nut_ziel(p, n)
    targets.setdefault(lname, []).append(tgt)
    if tgt is None or not info.startswith("Nut"):
        bad.append((lname, (round(p.x, 1), round(p.y, 1), round(p.z, 1)), tgt, info))

print("=" * 70)
print("Tischverbund %s / %s (Schubladen %s): Abstand %.0f mm, Tischraster %.0f mm" % (MODE, VERBINDER, FRONT_MODE, GAP, W + GAP))
print("Kollisionen: %d (inkl. Schluesselraum SW 6 an %d Schrauben der Fugenkonsole)" % (len(coll), len(schl_raum)))
for c in coll:
    print("  %s / %s: %.1f mm3" % c)
print("Loecher: %d, davon nicht auf einer Nut: %d" % (len(holes), len(bad)))
for b in bad:
    print("  %s %s -> %s: %s" % b)
for lname, tg in targets.items():
    print("  %-32s -> %s" % (lname, ", ".join(sorted(set(t or "-" for t in tg)))))


# ---------------- Pruefung 3: Einsetzen der Backe (gerade in die Nut, dann seitlich) ----------------
einsetz = []
if VERBINDER == "klammer" and SEC40 is not None:
    leg = parts["A_Bein_RH"]["shape"]
    z0 = KLAMMER_Z[0]
    for dy in (-8.0, -6.0, -4.0, -2.0, 0.0):           # Backe hinten, zuerst um SCHIEB zur Gegenseite versetzt
        s0 = platziere(BACKE, W - 20.0 - SCHIEB, D - dy, z0, +1, -1)   # hinten: Profil bei -y, Backe kommt von +y
        v = s0.common(leg).Volume
        if v > EPS:
            einsetz.append(("versetzt, %.0f mm vor Endlage" % dy, v))
    for dx in (0.0, 1.0, 2.0, 3.0, SCHIEB):              # dann seitlich in die Endlage schieben
        s0 = platziere(BACKE, W - 20.0 - SCHIEB + dx, D, z0, +1, -1)
        v = s0.common(leg).Volume
        if v > EPS:
            einsetz.append(("seitlich %.1f mm" % dx, v))
    print("Einsetzen der Backe in die echte Nut: %s" % ("frei" if not einsetz else "KOLLISION"))
    for e in einsetz:
        print("  %s: %.1f mm3" % e)

# ---------------- STL fuer den Druck ----------------
if VERBINDER == "klammer" or (konsolen and KONSOLE_MAT == "druck"):
    try:
        import Mesh, MeshPart
        stl_dir = os.path.join(REPO, "cad", "stl")
        os.makedirs(stl_dir, exist_ok=True)
        b = BACKE.copy(); b.translate(V(-K_X0, KT, 0))       # Druckrichtung z = Steglaengsrichtung (Steg und Haken in der Schichtebene)
        MeshPart.meshFromShape(Shape=b, LinearDeflection=0.05, AngularDeflection=0.2).write(os.path.join(stl_dir, "tischverbund_backe_nut8.stl"))
        d10 = Part.makeBox(10.0, P, KH)
        if konsolen and KONSOLE_MAT == "druck":
            MeshPart.meshFromShape(Shape=KONSOLE_SHAPE, LinearDeflection=0.05, AngularDeflection=0.2).write(os.path.join(stl_dir, "tischverbund_fugenkonsole.stl"))
        MeshPart.meshFromShape(Shape=d10, LinearDeflection=0.05).write(os.path.join(stl_dir, "tischverbund_distanz_10.stl"))
        print("STL:", stl_dir, "(tischverbund_backe_nut8.stl, tischverbund_distanz_10.stl%s)" % (", tischverbund_fugenkonsole.stl" if konsolen and KONSOLE_MAT == "druck" else ""))
    except Exception as e:
        print("STL nicht geschrieben:", e)

# ---------------- Stueckliste ----------------
rows = []
if VERBINDER == "klammer":
    nk = len(klammern)
    rows += [
        ["Backe Spannklammer Nut 8 (STL cad/stl/tischverbund_backe_nut8.stl), 34 x 24 x 60 + Hakensteg, Sechskanttasche SW 13,3", "Druck PA-CF (ASA fuer Muster), z = Steglaenge, 100 % Fuellung im Steg", 2 * nk, "Stk", "A und B sind dasselbe Teil; Steg gerade einstecken, 3 mm zur Nachbarseite schieben"],
        ["Zylinderschraube DIN 912 M8 x %d (8.8)" % list(sl_.values())[0][0], "verzinkt", nk, "Stk", "Kopf versenkt in Backe A (Klemmlaenge %.0f mm), Innensechskant SW 6; handfest ca. 2 Nm (ca. 1,3 kN), nicht mehr" % list(sl_.values())[0][1]],
        ["Sechskantmutter ISO 4032 M8", "verzinkt", nk, "Stk", "in der Sechskanttasche von Backe B, verdrehsicher; zum Ansetzen mit etwas Klebeband oder Fett halten"],
    ]
    if MODE == "schmal":
        rows.append(["Distanzstueck 10 x 40 x 60 (STL cad/stl/tischverbund_distanz_10.stl)", "Druck PA-CF/ASA", nk, "Stk", "zwischen den Beinen auf Hoehe der Klammer"])
    if MODE == "fuge":
        rows += [
            ["Fugensaeule Aluprofil 40x80L I-Typ Nut 8, Zuschnitt %.0f / %.0f mm" % (Z_UP1 - FOOT, SAEULE_HINTEN_H - FOOT), "Motedis 40x80L", 2, "Stk", "Distanz fuer die Klammern; Fuge oben offen (v4)"],
            ["Stellfuss M8 (wie Tisch)", "wie Tisch", 4, "Stk", "2 je Fugensaeule"],
        ]
    loch_oben = loch_bein = 0
else:
    n_oben = len(LASCHE_Y)
    n_bein = 2 * len(BEIN_Z)
    loch_oben = n_oben * len(xs_oben)
    loch_bein = n_bein * 2 * len(xs_bein)
if VERBINDER == "klammer":
    pass
elif MODE == "stoss":
    rows += [
        ["Lasche oben 80 x 40 x 6, 2 Langloecher 9 x 14 (Raster 40)", "Alu AlMg3, Laser/Wasserstrahl", n_oben, "Stk", "ueber die Werkzeugschienen beider Tische, unter der Plattenoberkante"],
        ["Beinlasche 76 x 120 x 8, 4 Langloecher 9 x 14 (Raster 40 x 80)", "Alu AlMg3", n_bein, "Stk", "vorn und hinten an den Stirnseiten der Beine, unten und oben"],
    ]
else:
    rows += [
        ["Fugensaeule Aluprofil 40x80L I-Typ Nut 8, Zuschnitt %.0f mm" % (Z_UP1 - FOOT), "Motedis 40x80L", 1, "Stk", "vorn; unten 2 x Gewinde M8 fuer Stellfuesse"],
        ["Fugensaeule Aluprofil 40x80L I-Typ Nut 8, Zuschnitt %.0f mm" % (SAEULE_HINTEN_H - FOOT), "Motedis 40x80L", 1, "Stk", "hinten; 1410 mm als gemeinsame Lichtrahmen-Stuetze"],
        ["Stellfuss M8 (wie Tisch)", "wie Tisch", 4, "Stk", "2 je Fugensaeule"],
        ["Lasche oben 160 x 40 x 6, 2 Langloecher 9 x 14", "Alu AlMg3", n_oben, "Stk", "Tisch A und Tisch B, ueber die offene Fuge (v4)"],
        ["Beinlasche 156 x 120 x 8, 8 Langloecher 9 x 14 (Raster 40 x 80)", "Alu AlMg3", n_bein, "Stk", "Bein A, Fugensaeule (2 Nuten), Bein B; vorn und hinten, unten und oben"],
    ]
rows += [] if VERBINDER == "klammer" else [
    ["Zylinderschraube DIN 912 M8x16", "DIN 912", loch_oben, "Stk", "Laschen oben (6 mm); Laenge am Teil pruefen"],
    ["Zylinderschraube DIN 912 M8x20", "DIN 912", loch_bein, "Stk", "Beinlaschen (8 mm); Laenge am Teil pruefen"],
    ["Scheibe DIN 125 M8 (8,4)", "DIN 125", loch_oben + loch_bein, "Stk", "unter jedem Langloch"],
    ["Nutenstein einschwenkbar I-Typ Nut 8 M8", "Motedis, Artikel klaeren", loch_oben + loch_bein, "Stk", "von vorn einsetzbar, Tische muessen nicht zerlegt werden"],
]
if konsolen:
    rows += [
        ["Fugenkonsole (U-Buegel) %.0f x %.0f, Schenkel %.0f mm, Steg %.0f mm, Huelse D %.0f / Bohrung %.1f%s" % (GAP, KS_L, KS_T, KS_STEG, HUELSE_D, HUELSE_BOHR, " (STL cad/stl/tischverbund_fugenkonsole.stl)" if KONSOLE_MAT == "druck" else ""), "Druck PETG-CF oder PA-CF, wie eingebaut (Steg auf dem Bett), 5 Waende, 40 % Fuellung" if KONSOLE_MAT == "druck" else "Alu gefraest", len(konsolen), "Stk", "an beiden Seitenflaechen, je 4 x M8 in z 700/740; Huelse fuer Lampenarm-Zapfen D %.0f (am Arm messen); Schrauben handfest" % ZAPFEN_D],
        ["Zylinderschraube DIN 912 M8x16", "DIN 912", 8 * len(konsolen), "Stk", "Fugenkonsole, von innen mit SW 6"],
        ["Nutenstein einschwenkbar I-Typ Nut 8 M8", "Motedis, Artikel klaeren", 8 * len(konsolen), "Stk", "Fugenkonsole; von oben in die Seitennut einschwenken"],
    ]
rows += [
    ["Erdungsverbindung Tisch A - Tisch B (gruen-gelb, Kabelschuh M6, Zahnscheiben)", "Elektrofachkraft", 1, "Satz", "Eloxal isoliert: Laschen sind keine PE-Verbindung (ADR 0016, SAFETY.md)"],
]
bom = os.path.join(REPO, "bom", "tischverbund_%s_%s_bom.csv" % (MODE, VERBINDER))
try:
    with open(bom, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Teil", "Bezug", "Menge", "Einheit", "Bemerkung"])
        w.writerows(rows)
    print("Stueckliste:", bom)
except Exception as e:
    print("Stueckliste nicht geschrieben:", e)
for r in rows:
    print("  %3s %-4s %s" % (r[2], r[3], r[0]))
print("=" * 70)
