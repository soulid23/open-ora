# open-ora | cad/macros/tisch_8080_motedis.py | v2 (schwerer Tisch, ADR 0010, mit Motedis-Teilen)
# v2 (07.12.2026): Tischbreite 1050 mm (vorher 1000), damit vorn OPTIONAL zwei 19"-Schubladen nebeneinander passen:
#   Schienen 2040 innen an den Beinen, Mittelstrebe 2040 liegend (beide Nuten tragen je eine Schublade), vorderer Traeger 4040.
#   FRONT_MODE "aus"  = Grundtisch, vorn offen (Sitzplatz)
#              "1HE"  = Option 1: eine Reihe 1-HE-Schubladen unter der Platte, Sitzplatz bleibt (Beinfreiheit 594 mm)
#              "voll" = Option 2: Option 1 + 10 HE darunter bis zur Bodenstrebe vorn (kein Sitzplatz). Option 1 ist Teil von Option 2.
# Geometrie wie tisch_8080.py (oberer Rahmen 8080, feste Querstrebe oben 4080 hochkant, Tischhoehe 780 mm),
# Rack und Beruehrungsschutz wie tisch_4080_motedis.py (Rackschienen aus Profil 2040, Forex-Wand und -Boden).
# Teile von motedis.com: Profile 80x80L, 40x80L und 40x40L I-Typ Nut 8 mit ECHTEM Querschnitt aus den Motedis-STEP-Dateien,
#   Winkel 40 (S8IBR40) als echtes STEP-Teil; Winkel 40x80 (S8IBR4080) und Winkel 80 als Platzhalter.
#   Stueckliste: bom/tisch_8080_motedis_bom.csv
# STEP-Dateien (nicht im Repo) unter ASSETS: P40L_N8_I.stp, Motedis_Profile 40x80L I-Type slot 8.stp,
#   Motedis_Profile 80x80L I-Type slot 8.stp, Motedis_S8IBR40.stp. Fehlen sie, baut das Makro mit Quadern.
# Start in FreeCAD: exec(open(r"C:\dev\open-ora\cad\macros\tisch_8080_motedis.py", encoding="utf-8").read())

import os
import csv
import FreeCAD as App
import Part
from FreeCAD import Vector as V

REPO = r"C:\dev\open-ora"
DOC_NAME = "OpenORA_Tisch8080_Motedis"
ASSETS = r"C:\dev\open-ora-assets\motedis"
KG_M = {"8080": 5.344, "4080": 3.059, "4040": 1.774}          # aus den STEP-Querschnitten (Dichte 2,70)
I_MM4 = {"8080": (1350858.0, 1350858.0), "4080": (169448.0, 701672.0), "4040": (92642.0, 92642.0)}   # Motedis 80x80L / 40x80L / 40x40L (STEP)
I_ALUX = {"8080": (1011255.0, 1011255.0), "4080": (148277.0, 587887.0), "4040": (75648.0, 75648.0)}

# ---------------- Parameter (mm) ----------------
P, T = 40.0, 80.0                 # 4040 / 8080
D = 1000.0
# Breite aus dem Schubladenmass: Mittelstrebe 2040 liegend (Nuten bei Mitte +-10), Lochabstand 465,1 -> aeussere
# Lochmitte bei Mitte +-475,1; Schiene 2040 (20 breit) liegt aussen am Bein an -> Bein-Innenkante bei Mitte +-485 -> W = 1050
SCHUBLADE_AUFLAGE = True         # hintere Auflage der Schubladen vorn (nur FRONT_MODE "1HE")
SCHUBLADE_AUFLAGE_Y = 412.0       # Vorderkante der Querstrebe: Gehaeuse 450 tief liegt auf den letzten 38 mm auf
FRONT_MODE = "1HE"                # "aus" | "1HE" | "voll"
FRONT_RACK = FRONT_MODE != "aus"
LOWER_HE = (4, 3, 3)              # Option "voll": Aufteilung der 10 HE unten je Spalte (Platzhalter, frei waehlbar)
W = 1050.0                        # Grundmass auch ohne Schubladen, damit die Option ohne neuen Rahmen nachruestbar ist
PLATE, ESD_T = 18.0, 2.0
Z_UP0, Z_UP1 = 680.0, 760.0       # oberer Rahmen 8080 (Unterkante = Pfostenende)
DESK_H = Z_UP1 + PLATE + ESD_T    # 780
FOOT_STACK = 50.0                 # Fussbauhoehe (Platzhalter, wie v12)
RACK_CLEAR = 3 * 44.45 + 1.05     # 134,4
Z_LOW1 = Z_UP0 - RACK_CLEAR       # 545,6 Oberkante unterer Rahmen
Z_LOW0 = Z_LOW1 - P               # 505,6
BRACE_Z0 = 100.0
MID_Y = 620.0                     # feste Querstrebe (Mitte), oben 4080 hochkant, unten 4040
PLATE_INSET = 40.0                # Platte endet in der Mitte des 8080 -> aeussere Nutreihe bleibt frei
PLATE_W = W - 2 * PLATE_INSET     # 970 (bei W 1050)
PLATE_D = D - 2 * PLATE_INSET     # 920
ESD_MARGIN = 10.0
# Rack: Standard sind 4 Rackschienen aus Profil 2040 (Motedis), zwischen den Traegern, ohne Holzkasten.
RACK_MODE = "profil2040"          # "profil2040" | "birke61535" (Kasten aus Birke-Multiplex mit Adam Hall 61535 B 3)
FOREX = False                     # Forex-Verkleidung (Seiten, Rueckwand, Rackwand, Rackboden): vorerst weggelassen (10.12.2026)
DRUCKTEILE = True                 # gedruckte Winkel/Laschen OO-VB-050..057 ins Modell setzen (winkel_n6_n8*.py) und pruefen
RACK_CLAD = True                  # Forex-Wand zwischen Rack-Raum und Beinraum (y = Querstrebe-Mitte), nur bei RACK_MODE "profil2040"
RACK_PITCH = 465.1                # Abstand der Lochmitten 19" (EIA-310)
RACK_FACE, RACK_DEPTH = 20.0, 40.0   # Profil 2040: Flaeche mit der Nut 20 mm (Geraeteseite), 40 mm tief
# Rackkasten
BOX_T = 15.0                      # Multiplex Birke 15 mm
BOX_IN = 490.0                    # Holzinnenmass fuer Adam Hall 61535 (19")
BOX_Y0, BOX_Y1 = MID_Y - P / 2, D # 600 .. 1000
RAIL_W, RAIL_D, RAIL_T = 21.0, 30.0, 2.0   # Adam Hall 61535 (Breite 30, Tiefe 21): Lochflaeche 21 mm, Schenkel 30 mm an der Wand -> lichte Weite 448 mm
RAIL_L = 3 * 44.45                # 3 HE
REAR_RAIL_Y = 620.0               # Lochebene der hinteren (inneren) Schienen -> Einbautiefe 380 mm
BR_T = 4.0                        # Winkel-Platzhalter: Wandstaerke
# Eckstreben (wie v12)
KNEE_A, KNEE_TRIM = 250.0, 35.0
# Forex
FOREX_T, SLOT_INS = 5.0, 8.0
PRENUT_Y = (200.0, 420.0, 820.0)  # weitere Strebenplaetze (Vor-Nutensteine), 620 ist die feste Querstrebe
# Bohrbild Platte (Tischkoordinaten, Lochmitte = Nutmitte der inneren Reihe)
ROW_IN = T - 20.0                 # 60: innere Nutreihe des 8080
HOLES_X = tuple(round(ROW_IN + k * (W - 2 * ROW_IN) / 6) for k in range(7))   # vordere und hintere Reihe, gleiche Teilung (W 1050: 155 mm)
HOLES_SIDE_Y = (180, 320, 460, 620, 780)               # Seitenreihen
HOLES_MID_X = HOLES_X[1:-1]                            # auf der Querstrebe (y = 620)

if DOC_NAME in App.listDocuments():
    App.closeDocument(DOC_NAME)
doc = App.newDocument(DOC_NAME)


def _lade(name):
    p = os.path.join(ASSETS, name)
    return Part.read(p) if os.path.exists(p) else None


def _querschnitt(step):
    """Querschnitt eines Profil-STEP als Flaeche in der XY-Ebene, linke untere Ecke auf (0,0)."""
    if step is None:
        return None
    bb = step.BoundBox
    z = bb.ZMin + bb.ZLength / 2
    box = Part.makeBox(bb.XLength + 2, bb.YLength + 2, 0.5, V(bb.XMin - 1, bb.YMin - 1, z))
    sl = step.common(box)
    f = [x for x in sl.Faces if abs(x.normalAt(0, 0).z) > 0.99 and abs(x.CenterOfMass.z - z) < 1e-3]
    f = f[0] if len(f) == 1 else Part.makeCompound(f)
    f = f.copy(); f.translate(V(-bb.XMin, -bb.YMin, -z))
    return f


SEC = {"4040": _querschnitt(_lade("P40L_N8_I.stp")), "4080": _querschnitt(_lade("Motedis_Profile 40x80L I-Type slot 8.stp")),
       "8080": _querschnitt(_lade("Motedis_Profile 80x80L I-Type slot 8.stp"))}
ANGLE40 = _lade("Motedis_S8IBR40.stp")
ECHT = all(v is not None for v in SEC.values()) and ANGLE40 is not None
print("Motedis-STEP gefunden:" if ECHT else "Motedis-STEP fehlen, Quader-Modell:", ASSETS)

parts = {}      # Name -> dict(shape, kind, group)
groups = {}
COL = {"8080": (0.76, 0.78, 0.80), "4080": (0.76, 0.78, 0.80), "4040": (0.76, 0.78, 0.80),
       "winkel": (0.30, 0.30, 0.33), "platte": (0.55, 0.40, 0.25), "esd": (0.20, 0.45, 0.75),
       "kasten": (0.85, 0.72, 0.52), "schiene": (0.10, 0.10, 0.10), "forex": (0.09, 0.09, 0.11),
       "fuss": (0.1, 0.1, 0.1), "2040": (0.70, 0.74, 0.80), "nut": (0.85, 0.60, 0.10), "geraet": (0.18, 0.18, 0.20)}


def grp(name):
    if name not in groups:
        groups[name] = doc.addObject("App::DocumentObjectGroup", name)
    return groups[name]


def add(name, shape, kind, group, transp=0, check=True):
    if group == "Forex" and not FOREX:
        return None
    o = doc.addObject("Part::Feature", name)
    o.Shape = shape
    try:
        o.ViewObject.ShapeColor = COL[kind]
        o.ViewObject.Transparency = transp
    except Exception:
        pass
    grp(group).addObject(o)
    parts[name] = dict(shape=shape, kind=kind, group=group, check=check, obj=o)
    return o


def grooves(x0, y0, z0, dx, dy, dz):
    """Angedeutete 8-mm-Nuten (3 mm tief) im 40er-Raster auf den vier Laengsflaechen."""
    dims = [dx, dy, dz]
    ax = dims.index(max(dims))
    L = dims[ax]
    o = [x0, y0, z0]
    cuts = []
    others = [i for i in range(3) if i != ax]
    for i in others:
        j = [k for k in others if k != i][0]
        for side in (0, 1):
            n = int(round(dims[j] / 40.0))
            for k in range(n):
                c = o[j] + 20 + 40 * k
                pos = [0, 0, 0]
                size = [0, 0, 0]
                pos[ax], size[ax] = o[ax] - 1, L + 2
                pos[j], size[j] = c - 4, 8
                pos[i] = o[i] - 0.01 if side == 0 else o[i] + dims[i] - 3
                size[i] = 3.01
                cuts.append(Part.makeBox(size[0], size[1], size[2], V(*pos)))
    return cuts


def echt_profil(kind, x0, y0, z0, dx, dy, dz):
    """Echter Motedis-Querschnitt, auf den Quader (x0, y0, z0, dx, dy, dz) gelegt."""
    sec = SEC.get(kind)
    if sec is None:
        return None
    dims = [dx, dy, dz]
    ax = dims.index(max(dims))
    c1, c2 = [i for i in range(3) if i != ax]
    sw, sh = sec.BoundBox.XLength, sec.BoundBox.YLength
    if abs(dims[c1] - sw) > 0.5:          # Querschnitt um 90 Grad drehen
        c1, c2 = c2, c1
    e = [V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)]
    ex, ey, ez = e[c1], e[c2], e[ax]
    org = V(x0, y0, z0)
    if ex.cross(ey).dot(ez) < 0:          # rechtshaendig halten (Querschnitt ist symmetrisch)
        org = org + ey * dims[c2]
        ey = ey * -1
    sol = sec.extrude(V(0, 0, dims[ax]))
    m = App.Matrix(ex.x, ey.x, ez.x, org.x, ex.y, ey.y, ez.y, org.y, ex.z, ey.z, ez.z, org.z, 0, 0, 0, 1)
    return _place(sol, m)


def _place(sol, m):
    s = sol.copy()
    s.transformShape(m)
    return s


def profile(name, kind, x0, y0, z0, dx, dy, dz, group="Rahmen"):
    s = Part.makeBox(dx, dy, dz, V(x0, y0, z0))
    real = echt_profil(kind, x0, y0, z0, dx, dy, dz) if ECHT else None
    disp = real
    if disp is None:
        disp = s
        for c in grooves(x0, y0, z0, dx, dy, dz):
            disp = disp.cut(c)
    o = add(name, disp, kind, group)
    parts[name]["shape"] = real if real is not None else s   # Pruefung mit echtem Profil (Nuten offen)
    parts[name]["L"] = max(dx, dy, dz)
    return o


def bracket(name, O, a, b, w, leg=40.0, width=36.0, t=BR_T, kind="winkel", joins=(), real=True):
    """L-Winkel in einer Innenecke. O = Eckpunkt; a, b = Schenkelrichtungen (Achsen, +-1);
    w = Breitenrichtung (mittig um O). Schenkel a liegt auf der Flaeche mit Normale b und umgekehrt."""
    O, a, b, w = V(*O), V(*a), V(*b), V(*w)
    def box(p0, p1):
        lo = V(min(p0.x, p1.x), min(p0.y, p1.y), min(p0.z, p1.z))
        hi = V(max(p0.x, p1.x), max(p0.y, p1.y), max(p0.z, p1.z))
        return Part.makeBox(hi.x - lo.x, hi.y - lo.y, hi.z - lo.z, lo)
    if ECHT and real:
        # Motedis-Winkel 40 (S8IBR40): im STEP liegt Schenkel a auf -x, Schenkel b auf +y, Breite auf z
        ex, ey, ez = a * -1, b, w
        if ex.cross(ey).dot(ez) < 0:
            ez = ez * -1
        m = App.Matrix(ex.x, ey.x, ez.x, O.x, ex.y, ey.y, ez.y, O.y, ex.z, ey.z, ez.z, O.z, 0, 0, 0, 1)
        o = add(name, _place(ANGLE40, m), kind, "Verbinder")
    else:
        p1 = box(O - w * (width / 2), O + a * leg + b * t + w * (width / 2))
        p2 = box(O - w * (width / 2), O + a * t + b * leg + w * (width / 2))
        o = add(name, p1.fuse(p2).removeSplitter(), kind, "Verbinder")
    parts[name]["joins"] = joins
    return o


# ---------------- Rahmen ----------------
legs = {"LV": (0, 0, +1, +1), "RV": (W - P, 0, -1, +1), "LH": (0, D - P, +1, -1), "RH": (W - P, D - P, -1, -1)}
for n, (x, y, sx, sy) in legs.items():
    profile("Bein_%s" % n, "4040", x, y, FOOT_STACK, P, P, Z_UP0 - FOOT_STACK)
    f = Part.makeCylinder(40, 12, V(x + 20, y + 20, 0)).fuse(Part.makeCylinder(12, 8, V(x + 20, y + 20, 12))) \
        .fuse(Part.makeCylinder(4, FOOT_STACK - 20, V(x + 20, y + 20, 20)))
    add("Fuss_%s" % n, f, "fuss", "Rahmen")

# oberer Rahmen 8080: innere Nutreihe traegt die Platte, aeussere Reihe frei fuer Anbauten
profile("X8080_vorn", "8080", 0, 0, Z_UP0, W, T, T)
profile("X8080_hinten", "8080", 0, D - T, Z_UP0, W, T, T)
profile("Y8080_links", "8080", 0, T, Z_UP0, T, D - 2 * T, T)
profile("Y8080_rechts", "8080", W - T, T, Z_UP0, T, D - 2 * T, T)
# feste Querstrebe oben: 4080 hochkant, buendig mit Ober- und Unterkante des Rahmens
profile("Querstrebe_oben_4080", "4080", T, MID_Y - P / 2, Z_UP0, W - 2 * T, P, T)

# unterer Rahmen 4040 (vorn offen)
profile("X_unten_hinten", "4040", P, D - P, Z_LOW0, W - 2 * P, P, P)
profile("Y_unten_links", "4040", 0, P, Z_LOW0, P, D - 2 * P, P)
profile("Y_unten_rechts", "4040", W - P, P, Z_LOW0, P, D - 2 * P, P)
profile("Querstrebe_unten_4040", "4040", P, MID_Y - P / 2, Z_LOW0, W - 2 * P, P, P)
# Bodenstreben
profile("X_boden_hinten", "4040", P, D - P, BRACE_Z0, W - 2 * P, P, P)
profile("Y_boden_links", "4040", 0, P, BRACE_Z0, P, D - 2 * P, P)
profile("Y_boden_rechts", "4040", W - P, P, BRACE_Z0, P, D - 2 * P, P)

# Eckstreben 45 Grad (4040) unter dem unteren Rahmen, wie v12
knees = []
def knee(name, wall, hp, sh):
    base = {"links": (0.0, "x"), "rechts": (W - P, "x"), "hinten": (D - P, "y")}[wall]
    def to3(h, z):
        return V(base[0], h, z) if base[1] == "x" else V(h, base[0], z)
    nrm = V(1, 0, 0) if base[1] == "x" else V(0, 1, 0)
    f_post, f_beam = (hp, Z_LOW0 - KNEE_A), (hp + sh * KNEE_A, Z_LOW0)
    dv = (f_beam[0] - f_post[0], f_beam[1] - f_post[1]); ln = (dv[0] ** 2 + dv[1] ** 2) ** 0.5
    d = (dv[0] / ln, dv[1] / ln)
    e1 = (f_post[0] + d[0] * KNEE_TRIM, f_post[1] + d[1] * KNEE_TRIM)
    e2 = (f_beam[0] - d[0] * KNEE_TRIM, f_beam[1] - d[1] * KNEE_TRIM)
    L = ((e2[0] - e1[0]) ** 2 + (e2[1] - e1[1]) ** 2) ** 0.5
    p1 = to3(*e1) + nrm * (P / 2)
    ax = to3(*e2) + nrm * (P / 2) - p1; ax.normalize()
    if ECHT:                      # echter Motedis-Querschnitt 40x40L (Profil ist in 4 Richtungen gleich, Drehlage egal)
        s = SEC["4040"].extrude(V(0, 0, L))
        s.translate(V(-P / 2, -P / 2, 0))
    else:
        s = Part.makeBox(P, P, L, V(-P / 2, -P / 2, 0))
    # Placement multiplizieren statt ersetzen: sonst geht die Zentrierung (translate) des echten Querschnitts verloren
    # und die Eckstrebe sitzt um eine halbe Profilbreite (20 mm) versetzt (Fehler bis 06.12.2026)
    s.Placement = App.Placement(p1, App.Rotation(V(0, 0, 1), ax)).multiply(s.Placement)
    add(name, s, "4040", "Rahmen"); parts[name]["L"] = L
    knees.append(L)
    # Verbinder 4040-45 (Platzhalter-Keil wie v12)
    n_ = (-d[1], d[0])
    for tag, end, face in (("Bein", e1, lambda v: (hp, v[1] - (v[0] - hp) * d[1] / d[0])),
                           ("Traeger", e2, lambda v: (v[0] + (Z_LOW0 - v[1]) * d[0] / d[1], Z_LOW0))):
        pts2 = [(end[0] + s_ * n_[0] * P / 2, end[1] + s_ * n_[1] * P / 2) for s_ in (+1, -1)]
        pts2 += [face(v) for v in reversed(pts2)]
        pts = [to3(*q) for q in pts2]; pts.append(pts[0])
        add("V45_%s_%s" % (name, tag), Part.Face(Part.makePolygon(pts)).extrude(nrm * P), "winkel", "Verbinder")
knee("Eckstrebe_links_vorn", "links", P, +1)
knee("Eckstrebe_links_hinten", "links", D - P, -1)
knee("Eckstrebe_rechts_vorn", "rechts", P, +1)
knee("Eckstrebe_rechts_hinten", "rechts", D - P, -1)
knee("Eckstrebe_hinten_links", "hinten", P, +1)
knee("Eckstrebe_hinten_rechts", "hinten", W - P, -1)

# ---------------- Verbinder ----------------
cv = []   # Zentralverbinder (Profil-Option "Bearbeitung + Zentralverbinder"): (Profil, Ende, Anzahl, Ziel)
# Beine oben: 2 Winkel 4040 unter dem 4080 (beide unteren Nutreihen) + Zentralverbinder in die aeussere untere Nut
for n, (x, y, sx, sy) in legs.items():
    cx, cy = x + 20, y + 20
    xb = "X8080_vorn" if n in ("LV", "RV") else "X8080_hinten"
    if not (FRONT_RACK and n in ("LV", "RV")):   # vorn sitzt dort die Schubladenschiene (sie verbindet Bein und 8080)
        bracket("W4040_Bein_%s_x" % n, (cx + sx * 20, cy, Z_UP0), (sx, 0, 0), (0, 0, -1), (0, 1, 0), joins=("Bein_" + n, xb))
    bracket("W4040_Bein_%s_y" % n, (cx, cy + sy * 20, Z_UP0), (0, sy, 0), (0, 0, -1), (1, 0, 0), joins=("Bein_" + n, xb))
    cv.append(("Bein_" + n, "oben", 1, xb))
# 8080 Seitenholm an 8080 vorn/hinten: 2 Automatik-Verbinder je Ende (Schneidhuelse S8ICSFA in den beiden Nuten der
# Aussenseite, z 700 / 740, Schraube M6x40 in Hammermutter M6 in der Innennut des 8080 vorn/hinten) + Winkel 80 innen.
# Antwort Motedis 09.12.: fuer die 4x M8 gibt es keine Bearbeitung am Gegenprofil -> Automatik (keine Profilbearbeitung).
for side, x0, sx in (("links", T, +1), ("rechts", W - T, -1)):
    for end, y0, sy, xb in (("vorn", T, +1, "X8080_vorn"), ("hinten", D - T, -1, "X8080_hinten")):
        bracket("W8080_%s_%s" % (side, end), (x0, y0, Z_UP0 + T / 2), (sx, 0, 0), (0, sy, 0), (0, 0, 1),
                leg=70.0, width=72.0, t=6.0, joins=("Y8080_" + side, xb), real=False)
        cv.append(("Y8080_" + side, end, 2, xb))
# Querstrebe oben (4080 hochkant) an die Seitenholme: 2 Stossverbinder je Ende + Winkel 40x80 vorn und hinten (Platzhalter)
for side, x0, sx in (("links", T, +1), ("rechts", W - T, -1)):
    for face, y0, sy in (("vorn", MID_Y - P / 2, -1), ("hinten", MID_Y + P / 2, +1)):
        bracket("W4080_Querstrebe_%s_%s" % (side, face), (x0, y0, Z_UP0 + T / 2), (sx, 0, 0), (0, sy, 0), (0, 0, 1),
                leg=36.0, width=72.0, t=5.0, joins=("Querstrebe_oben_4080", "Y8080_" + side), real=False)
    cv.append(("Querstrebe_oben_4080", side, 2, "Y8080_" + side))

# unterer Rahmen: Zentralverbinder + Winkel unter dem Traeger (oben liegt die Forex-Nut)
for side, x, xs in (("links", 0, "LV"), ("rechts", W - P, "RV")):
    for end, yy, sy, leg_ in (("vorn", P, +1, xs), ("hinten", D - P, -1, xs.replace("V", "H"))):
        bracket("W4040_Yu_%s_%s" % (side, end), (x + 20, yy, Z_LOW0), (0, sy, 0), (0, 0, -1), (1, 0, 0),
                joins=("Y_unten_" + side, "Bein_" + leg_))
        cv.append(("Y_unten_" + side, end, 1, "Bein_" + leg_))
for end, xx, sx, leg_ in (("links", P, +1, "LH"), ("rechts", W - P, -1, "RH")):
    bracket("W4040_Xu_hinten_%s" % end, (xx, D - 20, Z_LOW0), (sx, 0, 0), (0, 0, -1), (0, 1, 0),
            joins=("X_unten_hinten", "Bein_" + leg_))
    cv.append(("X_unten_hinten", end, 1, "Bein_" + leg_))
    side = "links" if end == "links" else "rechts"
    # Winkel auf Stirn- und Rueckseite der Querstrebe (Flaechen y = 600 / 640), Schraube in die Innenflaeche des Y_unten
    for face, y0, sy in (("vorn", MID_Y - P / 2, -1), ("hinten", MID_Y + P / 2, +1)):
        bracket("W4040_Qu_%s_%s" % (end, face), (xx, y0, Z_LOW0 + P / 2), (sx, 0, 0), (0, sy, 0), (0, 0, 1),
                leg=36.0, width=36.0, t=5.0, joins=("Querstrebe_unten_4040", "Y_unten_" + side))
    cv.append(("Querstrebe_unten_4040", end, 1, "Y_unten_" + side))
# Bodenstreben: Zentralverbinder + Winkel oben
for side, x, xs in (("links", 0, "LV"), ("rechts", W - P, "RV")):
    for end, yy, sy, leg_ in (("vorn", P, +1, xs), ("hinten", D - P, -1, xs.replace("V", "H"))):
        bracket("W4040_Yb_%s_%s" % (side, end), (x + 20, yy, BRACE_Z0 + P), (0, sy, 0), (0, 0, 1), (1, 0, 0),
                joins=("Y_boden_" + side, "Bein_" + leg_))
        cv.append(("Y_boden_" + side, end, 1, "Bein_" + leg_))
for end, xx, sx, leg_ in (("links", P, +1, "LH"), ("rechts", W - P, -1, "RH")):
    bracket("W4040_Xb_hinten_%s" % end, (xx, D - 20, BRACE_Z0 + P), (sx, 0, 0), (0, 0, 1), (0, 1, 0),
            joins=("X_boden_hinten", "Bein_" + leg_))
    cv.append(("X_boden_hinten", end, 1, "Bein_" + leg_))

# Vor-Nutensteine (Innenseite der 8080-Seitenholme, beide Reihen) fuer weitere Streben
prenuts = 0
for side, xf, sx in (("links", T, -1), ("rechts", W - T, +1)):
    for yc in PRENUT_Y:
        for zc in (Z_UP0 + 20, Z_UP0 + 60):
            b = Part.makeBox(4, 14, 10, V(xf + (0 if sx > 0 else -4) + sx * 4, yc - 7, zc - 5))
            add("Vornut_%s_%d_%d" % (side, yc, zc), b, "nut", "Vor-Nutensteine", check=False)
            prenuts += 1

# ---------------- Platte, ESD ----------------
plate = Part.makeBox(PLATE_W, PLATE_D, PLATE, V(PLATE_INSET, PLATE_INSET, Z_UP1))
holes = [(x, ROW_IN) for x in HOLES_X] + [(x, D - ROW_IN) for x in HOLES_X] + \
        [(ROW_IN, y) for y in HOLES_SIDE_Y] + [(W - ROW_IN, y) for y in HOLES_SIDE_Y] + \
        [(x, MID_Y) for x in HOLES_MID_X]
for (hx, hy) in holes:
    plate = plate.cut(Part.makeCylinder(3.3, PLATE + 2, V(hx, hy, Z_UP1 - 1)))
    plate = plate.cut(Part.makeCone(3.3, 6.6, 3.3, V(hx, hy, Z_UP1 + PLATE - 3.3), V(0, 0, 1)))   # Senkung 90 Grad, Durchmesser 13,2
add("Siebdruckplatte_18", plate, "platte", "Platte", transp=30)
add("ESD_Matte", Part.makeBox(PLATE_W - 2 * ESD_MARGIN, PLATE_D - 2 * ESD_MARGIN, ESD_T,
                              V(PLATE_INSET + ESD_MARGIN, PLATE_INSET + ESD_MARGIN, Z_UP1 + PLATE)), "esd", "Platte", transp=40)

# ---------------- Rack ----------------
def profil2040(L):
    """Profil 20x40 I-Typ Nut 6, VEREINFACHTER Querschnitt (Nut 6 mm, Lippe 2 mm, Hohlraum 11 x 4,2 mm, zwei Kernbohrungen
    4,2 mm), bis ein Motedis-STEP vorliegt. Achse z, Querschnitt 20 (x) x 40 (y), Ursprung an einer Ecke."""
    sh = Part.makeBox(20.0, 40.0, L, V(0, 0, 0))
    cut = []
    def slot(cx, cy, nx, ny):                       # Nutmitte (cx, cy) auf der Aussenflaeche, Normale (nx, ny) nach aussen
        for w, d0, d1 in ((6.0, -0.01, 2.0), (11.0, 2.0, 6.2)):     # Oeffnung (Lippe), dann Hohlraum; Tiefe d0..d1 ab Aussenflaeche
            if nx == 0:
                cut.append(Part.makeBox(w, d1 - d0, L + 2, V(cx - w / 2, (cy - d1) if ny > 0 else (cy + d0), -1)))
            else:
                cut.append(Part.makeBox(d1 - d0, w, L + 2, V((cx - d1) if nx > 0 else (cx + d0), cy - w / 2, -1)))
    slot(10.0, 0.0, 0, -1); slot(10.0, 40.0, 0, 1)          # 20-mm-Flaechen: je eine Nut
    for yy in (10.0, 30.0):                                  # 40-mm-Flaechen: je zwei Nuten
        slot(0.0, yy, -1, 0); slot(20.0, yy, 1, 0)
    for yy in (10.0, 30.0):
        cut.append(Part.makeCylinder(2.1, L + 2, V(10.0, yy, -1)))
    for c in cut:
        sh = sh.cut(c)
    return sh

xin0, xin1 = W / 2 - BOX_IN / 2, W / 2 + BOX_IN / 2      # 255 / 745 (nur Birke-Kasten)
z_r = Z_LOW1 + (RACK_CLEAR - RAIL_L) / 2
if RACK_MODE == "birke61535":
    TRAY_Y0 = REAR_RAIL_Y
    FX_L_END, FX_R_START = xin0 - BOX_T - 40, xin1 + BOX_T + 40      # Forex hinten endet 40 mm vor der Kastenwand (Kastenwinkel)
    for side, x0 in (("links", xin0 - BOX_T), ("rechts", xin1)):
        add("Kasten_Wand_%s" % side, Part.makeBox(BOX_T, BOX_Y1 - BOX_Y0, RACK_CLEAR - 0.4, V(x0, BOX_Y0, Z_LOW1 + 0.2)),
            "kasten", "Rackkasten")
    # Winkel aussen an den Waenden: oben/unten, vorn (Querstreben) und hinten (8080 / X_unten_hinten)
    for side, xw, sx in (("links", xin0 - BOX_T, -1), ("rechts", xin1 + BOX_T, +1)):
        for end, yc in (("vorn", MID_Y), ("hinten", D - 20)):
            top = "Querstrebe_oben_4080" if end == "vorn" else "X8080_hinten"
            bot = "Querstrebe_unten_4040" if end == "vorn" else "X_unten_hinten"
            bracket("WK_%s_%s_oben" % (side, end), (xw, yc, Z_UP0), (sx, 0, 0), (0, 0, -1), (0, 1, 0),
                    joins=("Kasten_Wand_" + side, top))
            bracket("WK_%s_%s_unten" % (side, end), (xw, yc, Z_LOW1), (sx, 0, 0), (0, 0, 1), (0, 1, 0),
                    joins=("Kasten_Wand_" + side, bot))
    # 19"-Schienen Adam Hall 61535 (L-Profil): Lochflaeche 21 x 2, Schenkel 30 an der Wand (Annahme, gegen Teil pruefen)
    def rail(name, x_wall, sx, y_face, sy):
        xa, xb = (x_wall, x_wall + RAIL_W) if sx > 0 else (x_wall - RAIL_W, x_wall)
        face = Part.makeBox(RAIL_W, RAIL_T, RAIL_L, V(xa, y_face - (RAIL_T if sy > 0 else 0), z_r))
        ya, yb = (y_face - RAIL_D, y_face) if sy > 0 else (y_face, y_face + RAIL_D)
        xl = x_wall if sx > 0 else x_wall - RAIL_T
        legp = Part.makeBox(RAIL_T, yb - ya, RAIL_L, V(xl, ya, z_r))
        add(name, face.fuse(legp).removeSplitter(), "schiene", "Rackkasten")
    rail("Schiene_hinten_links", xin0, +1, D, +1)
    rail("Schiene_hinten_rechts", xin1, -1, D, +1)
    rail("Schiene_innen_links", xin0, +1, REAR_RAIL_Y, -1)
    rail("Schiene_innen_rechts", xin1, -1, REAR_RAIL_Y, -1)
else:
    # 4 Rackschienen Profil 2040 (Fläche 20 mm mit Nut zur Geraeteseite, 40 mm tief), senkrecht zwischen oberem und unterem Traeger.
    # Nutmitte auf der Lochmitte: x = 500 +- 232,55. Hinten (Frontebene y = D) und innen (Ebene y = Querstrebe-Rueckseite).
    xl0 = W / 2 - RACK_PITCH / 2 - RACK_FACE / 2          # linke Schiene, Aussenkante
    xr0 = W / 2 + RACK_PITCH / 2 - RACK_FACE / 2          # rechte Schiene, Aussenkante
    for nm_, xr_, y0_ in (("Schiene_hinten_links", xl0, D - RACK_DEPTH), ("Schiene_hinten_rechts", xr0, D - RACK_DEPTH),
                          ("Schiene_innen_links", xl0, MID_Y - P / 2), ("Schiene_innen_rechts", xr0, MID_Y - P / 2)):
        add(nm_, profil2040(RACK_CLEAR).translated(V(xr_, y0_, Z_LOW1)), "2040", "Rack")
        parts[nm_]["L"] = RACK_CLEAR
    TRAY_Y0 = MID_Y + P / 2                                # Lochebene der inneren Schienen = Rueckseite der Querstrebe
    FX_L_END, FX_R_START = xl0 - 1.0, xr0 + RACK_FACE + 1.0
    z_r = Z_LOW1 + (RACK_CLEAR - RAIL_L) / 2
# Geraete-Platzhalter: Auszugboden 1 HE (87556) unten, D12-Blende 3. HE (wie v12)
add("Geraet_U1_Auszug_87556", Part.makeBox(484, 1.6, 44.5, V(W / 2 - 242, D, z_r)).fuse(
    Part.makeBox(435, D - TRAY_Y0, 40, V(W / 2 - 217.5, TRAY_Y0, z_r + 2))), "geraet", "Rackkasten")
add("Geraet_U3_D12_872215", Part.makeBox(484, 1.5, 44.5, V(W / 2 - 242, D, z_r + 2 * 44.45)), "geraet", "Rackkasten")

# ---------------- Forex (in der 8-mm-Nut, wie v12, neue Ausklinkungen) ----------------
# Logo auf den Forex-Platten: Druckschicht auf der Aussenseite, Umrisse aus docs/branding/forex_layout.json
# (gleiche Daten wie die Druckvorlagen forex-seite/forex-hinten.svg und frame_4040.py)
LOGO_LAYOUT = os.path.join(REPO, "docs", "branding", "forex_layout.json")
PRINT_T = 0.1
LOGO_COL = {"ink": (0.957, 0.949, 0.933), "url": (0.957, 0.949, 0.933), "tag": (0.788, 0.776, 0.753), "accent": (0.910, 0.455, 0.231)}
logos = []
def forex_logo(name, kind, centre, xt, yt, zt, w, h):
    import json
    if not os.path.exists(LOGO_LAYOUT):
        print("Logo-Layout fehlt:", LOGO_LAYOUT)
        return
    with open(LOGO_LAYOUT, encoding="utf-8") as f_:
        lay = json.load(f_)[kind]
    k = min(w / lay["w"], h / lay["h"])
    m = App.Matrix(xt.x, yt.x, zt.x, centre.x, xt.y, yt.y, zt.y, centre.y, xt.z, yt.z, zt.z, centre.z, 0, 0, 0, 1)
    layers = {}
    for fc_ in lay["faces"]:
        wires = []
        for loop in fc_["loops"]:
            pts = [V((x - lay["w"] / 2) * k, (y - lay["h"] / 2) * k, 0) for x, y in loop]
            wires.append(Part.makePolygon(pts + [pts[0]]))
        try:
            face_ = Part.makeFace(wires, "Part::FaceMakerBullseye")
        except Exception as e:
            print("Logo-Flaeche uebersprungen:", e)
            continue
        face_.transformShape(m)
        layers.setdefault(fc_["color"], []).append(face_.extrude(zt * PRINT_T))
    for col, sols in layers.items():
        o = add("%s_Druck_%s" % (name, col), Part.makeCompound(sols), "forex", "Forex", check=False)
        try:
            c_ = LOGO_COL.get(col, LOGO_COL["ink"])
            o.ViewObject.ShapeColor = c_
            o.ViewObject.LineColor = c_
            o.ViewObject.PointColor = c_
        except Exception:
            pass
    logos.append(name)

zf0, zf1 = Z_LOW1 - SLOT_INS, Z_UP0 + SLOT_INS
# Gedruckte Winkel N6/N8 (cad/macros/winkel_n6_n8.py): je Rackschienen-Ende einer auf der Aussenseite der Schiene,
# Schraube M8 in der Traegernut, in der auch die Forex-Wand steckt -> Forex an der Schiene oben und unten ausklinken.
WN_X, WN_Z = 37.0, 37.0           # Winkel 36 + 1 Luft, ueber der Traegerflaeche (dazu die 8 mm in der Nut)
FX_WN = set()
def wn_notch(s_, x_rail_end, toward, y_c):
    """Ausklinkungen oben und unten am schienenseitigen Ende. toward = -1: Ende liegt bei x_rail_end, Platte links davon."""
    x0_ = x_rail_end - WN_X if toward < 0 else x_rail_end
    for z0_ in (zf0 - 1.0, Z_UP0 - WN_Z):
        s_ = s_.cut(Part.makeBox(WN_X + 1.0, FOREX_T + 2, WN_Z + SLOT_INS + 1.0, V(x0_ - (0 if toward < 0 else 1.0), y_c - FOREX_T / 2 - 1, z0_)))
    return s_
NOTCH = 52.0      # Ausklinkung an den oberen Ecken: Platz fuer die Bein-Winkel und den kreuzenden 8080
forex = []
for side, xm in (("links", 20.0), ("rechts", W - 20.0)):
    y0, y1 = P - SLOT_INS, D - P + SLOT_INS
    s = Part.makeBox(FOREX_T, y1 - y0, zf1 - zf0, V(xm - FOREX_T / 2, y0, zf0))
    s = s.cut(Part.makeBox(FOREX_T + 2, NOTCH + 4, NOTCH, V(xm - FOREX_T / 2 - 1, y0 - 2, zf1 - NOTCH)))
    s = s.cut(Part.makeBox(FOREX_T + 2, NOTCH + 4, NOTCH, V(xm - FOREX_T / 2 - 1, y1 - NOTCH - 2, zf1 - NOTCH)))
    add("Forex_Seite_%s" % side, s, "forex", "Forex"); forex.append(("Forex_Seite_%s" % side, y1 - y0, zf1 - zf0))
    sx_ = -1 if side == "links" else 1
    forex_logo("Forex_Seite_%s" % side, "seite", V(xm + sx_ * FOREX_T / 2, (y0 + y1) / 2, (zf0 + zf1) / 2),
               V(0, sx_, 0), V(0, 0, 1), V(sx_, 0, 0), y1 - y0, zf1 - zf0)
ym = D - 20.0
for side, (xa, xb) in (("links", (P - SLOT_INS, FX_L_END)), ("rechts", (FX_R_START, W - P + SLOT_INS))):
    # endet vor der Rackschiene bzw. 40 mm vor der Kastenwand (Kastenwinkel auf den hinteren Traegern)
    s = Part.makeBox(xb - xa, FOREX_T, zf1 - zf0, V(xa, ym - FOREX_T / 2, zf0))
    cx = xa - 2 if side == "links" else xb - NOTCH - 2
    s = s.cut(Part.makeBox(NOTCH + 4, FOREX_T + 2, NOTCH, V(cx, ym - FOREX_T / 2 - 1, zf1 - NOTCH)))
    if RACK_MODE != "birke61535":
        s = wn_notch(s, xb, -1, ym) if side == "links" else wn_notch(s, xa, +1, ym)
        FX_WN.add("Forex_Rueck_%s" % side)
    add("Forex_Rueck_%s" % side, s, "forex", "Forex"); forex.append(("Forex_Rueck_%s" % side, xb - xa, zf1 - zf0))
    forex_logo("Forex_Rueck_%s" % side, "hinten", V((xa + xb) / 2, ym + FOREX_T / 2, (zf0 + zf1) / 2),
               V(-1, 0, 0), V(0, 0, 1), V(0, 1, 0), xb - xa, zf1 - zf0)

# Forex-Wand zwischen Rack-Raum und Beinraum: Ebene y = MID_Y, in den Nuten von Querstrebe oben (4080) und unten (4040).
# Drei Stuecke, weil die Rackschienen (y 600..640) die Ebene kreuzen; aussen stoesst sie an die Seitenholme.
if RACK_MODE != "birke61535" and RACK_CLAD:
    yq = MID_Y
    for side, xa, xb in (("links", P, xl0 - 1.0), ("mitte", xl0 + RACK_FACE + 1.0, xr0 - 1.0), ("rechts", xr0 + RACK_FACE + 1.0, W - P)):
        s = Part.makeBox(xb - xa, FOREX_T, zf1 - zf0, V(xa, yq - FOREX_T / 2, zf0))
        if side == "links":        # oben liegt hier der 8080-Seitenholm (x < 80): Oberkante auf Rahmenunterkante kuerzen
            s = s.cut(Part.makeBox(T + 1 - (xa - 1), FOREX_T + 2, zf1 - Z_UP0 + 1, V(xa - 1, yq - FOREX_T / 2 - 1, Z_UP0)))
        if side == "rechts":
            s = s.cut(Part.makeBox((xb + 1) - (W - T - 1), FOREX_T + 2, zf1 - Z_UP0 + 1, V(W - T - 1, yq - FOREX_T / 2 - 1, Z_UP0)))
        if side == "links":
            s = wn_notch(s, xb, -1, yq); FX_WN.add("Forex_Rack_links")
        if side == "rechts":
            s = wn_notch(s, xa, +1, yq); FX_WN.add("Forex_Rack_rechts")
        add("Forex_Rack_%s" % side, s, "forex", "Forex"); forex.append(("Forex_Rack_%s" % side, xb - xa, zf1 - zf0))

# Boden unter dem Rackbereich (Beruehrungsschutz von unten): waagerechte Platte auf halber Hoehe der unteren Traeger,
# steckt 8 mm in der Rueckseiten-Nut der Querstrebe unten (y = 640) und der Vorderseiten-Nut von X_unten_hinten (y = 960).
if RACK_MODE != "birke61535" and RACK_CLAD:
    ya, yb = MID_Y + P / 2 - SLOT_INS, D - P + SLOT_INS
    zb = Z_LOW0 + P / 2 - FOREX_T / 2
    s = Part.makeBox(W - 2 * P, yb - ya, FOREX_T, V(P, ya, zb))
    for xn in (P - 1.0, W - P - 37.0):                    # vordere Ecken fuer die Winkel der unteren Querstrebe ausklinken
        s = s.cut(Part.makeBox(38.0, 49.0, FOREX_T + 2, V(xn, ya - 1.0, zb - 1)))   # inkl. Nut der Querstrebe: dort sitzt der Zentriersteg des Winkels
    for xr_ in (xl0, xr0):                               # Laschen OO-VB-055 an den hinteren Schienen (Nut X_unten_hinten)
        s = s.cut(Part.makeBox(RACK_FACE + 6.0, 25.0, FOREX_T + 2, V(xr_ - 3.0, D - P - 15.0, zb - 1)))
    add("Forex_Rack_boden", s, "forex", "Forex"); forex.append(("Forex_Rack_boden", W - 2 * P, yb - ya))
# Blindblende fuer das freie Rack-Fach HE 2 (Beruehrungsschutz)
add("Geraet_U2_Blindblende", Part.makeBox(484, 1.5, 44.3, V(W / 2 - 242, D, z_r + 44.55)), "geraet", "Rackkasten")

# ---------------- Vorn: zwei 19"-Schubladen mit Mittelstrebe ----------------
# Lochmitten: Mittelstrebe 2040 liegend (40-mm-Flaeche nach vorn, Nuten bei W/2 -+ 10), aeussere Schienen 2040 (20-mm-Flaeche
# nach vorn, Nut mittig) direkt an der Innenseite der Beine: Nut bei P + 10 = 50 bzw. W - 50. Abstand 465,0 (Soll 465,1).
# Lichte Weite je Fach 445 mm (wie hinten 445,1): Korpus der Schublade hoechstens 445 mm breit.
HE = 44.45
FRONT_GAP = 2 * 10.0 - 2 * 8.75               # Fuge zwischen den Blenden (Loch 8,75 mm vom Blendenrand) = 2,5 mm
front_rails = []
front_zones = []                              # (Name, z unten, z oben, HE-Aufteilung von oben)
drawers = {}
if FRONT_RACK:
    z1_top = Z_UP0 - (HE + 1.05)              # Option 1: 1 HE unter dem 8080 vorn
    zb_mid = z1_top - P                       # vorderer Traeger 4040 (traegt die 1-HE-Reihe)
    front_zones.append(("oben", z1_top, Z_UP0, (1,)))
    beams = [("X_vorn_Schublade", zb_mid)]
    if FRONT_MODE == "voll":                  # Option 2: zusaetzlich bis zur Bodenstrebe vorn (Hoehe wie die anderen Bodenstreben)
        z_lo = BRACE_Z0 + P
        n_lo = int((zb_mid - z_lo - 1.05) // HE)
        assert sum(LOWER_HE) <= n_lo, "LOWER_HE passt nicht in %d HE" % n_lo
        front_zones.append(("unten", z_lo, zb_mid, LOWER_HE))
        beams.append(("X_boden_vorn", BRACE_Z0))
    for bn, zb in beams:
        profile(bn, "4040", P, 0, zb, W - 2 * P, P, P)
        for end, xx, sx, leg_ in (("links", P, +1, "LV"), ("rechts", W - P, -1, "RV")):
            # Winkel unter dem Traeger; bei "voll" sitzt dort die untere Schiene: dann halten Zentralverbinder und Schienen
            if not (FRONT_MODE == "voll" and bn == "X_vorn_Schublade"):
                bracket("W4040_%s_%s" % (bn, end), (xx, 20, zb), (sx, 0, 0), (0, 0, -1), (0, 1, 0), joins=(bn, "Bein_" + leg_))
            cv.append((bn, end, 1, "Bein_" + leg_))
    for zn, z0, z1, split in front_zones:
        L = z1 - z0
        for nm_, x_ in (("Schiene_vorn_%s_links" % zn, P), ("Schiene_vorn_%s_rechts" % zn, W - P - RACK_FACE)):
            add(nm_, profil2040(L).translated(V(x_, 0, z0)), "2040", "Rack vorn")
            parts[nm_]["L"] = L; front_rails.append(nm_)
        mid = profil2040(L); mid.rotate(V(0, 0, 0), V(0, 0, 1), 90)     # 40 breit (x), 20 tief (y), Nuten bei -10 / -30
        nm_ = "Mittelstrebe_vorn_%s" % zn
        add(nm_, mid.translated(V(W / 2 + 20, 0, z0)), "2040", "Rack vorn")
        parts[nm_]["L"] = L; front_rails.append(nm_)
        # Schubladen-Platzhalter von oben nach unten: Blende 482,6 x 2, Korpus 440 x 450 (zulaessig bis 445 breit, ca. 590 tief)
        for side, sgn in (("links", -1), ("rechts", +1)):
            x_in = W / 2 + sgn * FRONT_GAP / 2
            xa_ = x_in - 482.6 if sgn < 0 else x_in
            xc_ = xa_ + 482.6 / 2
            zt = z1 - 0.5
            for k, n_ in enumerate(split):
                hp_ = n_ * HE
                zd = zt - hp_
                blende = Part.makeBox(482.6, 2.0, hp_ - 0.8, V(xa_, -2.0, zd + 0.4))
                korpus = Part.makeBox(440.0, 450.0, hp_ - 8.0, V(xc_ - 220.0, 0.0, zd + 4.0))
                add("Schublade_%s_%s_%d_%dHE" % (zn, side, k + 1, n_), blende.fuse(korpus), "geraet", "Schubladen vorn")
                drawers[n_] = drawers.get(n_, 0) + 1
                zt = zd
    # Hintere Auflage der Schubladen (Entwurf 09.12.): nimmt den Hebel der ausgezogenen Schublade auf.
    # 4040 quer unter dem hinteren Ende der Schubladengehaeuse (gleiche Hoehe wie der vordere Traeger), haengt an zwei
    # Pfosten 2040 B-Typ Nut 6 (wie die Schienen vorn, x 40..60 / 990..1010) unter den 8080-Seitenholmen.
    # Befestigung: Lasche gerade OO-VB-053 (Pfosten an Querstrebe) und Winkel versetzt OO-VB-057 (Pfosten an 8080,
    # Nut x 60 / 990, weil die Nut x 20 die Forex-Seitenwand traegt), siehe winkel_n6_n8_vorn.py.
    if FRONT_MODE == "1HE" and SCHUBLADE_AUFLAGE:
        Y_AUF = SCHUBLADE_AUFLAGE_Y
        profile("X_Schublade_hinten", "4040", P, Y_AUF, zb_mid, W - 2 * P, P, P)
        for nm_, x_ in (("Pfosten_Schublade_hinten_links", P), ("Pfosten_Schublade_hinten_rechts", W - P - RACK_FACE)):
            add(nm_, profil2040(Z_UP0 - z1_top).translated(V(x_, Y_AUF, z1_top)), "2040", "Rack vorn")
            parts[nm_]["L"] = Z_UP0 - z1_top; front_rails.append(nm_)
    sl = (P + 10.0, W / 2 - 10.0, W / 2 + 10.0, W - P - 10.0)
    print("Schubladen vorn (%s): Lochabstand %.1f / %.1f mm (Soll 465,1) | lichte Weite je Fach %.1f mm | Fuge %.1f mm"
          % (FRONT_MODE, sl[1] - sl[0], sl[3] - sl[2], (W / 2 - 20) - (P + RACK_FACE), FRONT_GAP))
    for zn, z0, z1, split in front_zones:
        print("  Zone %-5s z %.1f .. %.1f = %.1f mm, Schubladen je Spalte %s HE" % (zn, z0, z1, z1 - z0, "+".join(map(str, split))))
    print("  Beinfreiheit vorn: %s" % ("%.0f mm unter dem Traeger" % zb_mid if FRONT_MODE == "1HE" else "keine (Schubladen bis unten)"))

# ---------------- Zentralverbinder im Modell (vereinfacht, nur Lage; nicht in der Kollisionspruefung) ----------------
# I-SSV 90 Grad (montiert): Koerper in der Kernbohrung am Profilende, Haken greift in die Nut des Gegenprofils.
# Automatik (8080-Seitenholme): Schneidhuelse D12 x 31 in der Aussennut am Holmende, Schraube M6x40 ins Gegenprofil.
VB_STAT = {"I-SSV": 0, "Automatik": 0}
for prof_, end, num, tgt in cv:
    sa, sb = parts[prof_]["shape"].BoundBox, parts[tgt]["shape"].BoundBox
    lo = [sa.XMin, sa.YMin, sa.ZMin]; hi = [sa.XMax, sa.YMax, sa.ZMax]
    blo = [sb.XMin, sb.YMin, sb.ZMin]; bhi = [sb.XMax, sb.YMax, sb.ZMax]
    ln = [hi[i] - lo[i] for i in range(3)]
    a = ln.index(max(ln))
    if blo[a] - 1 <= lo[a] <= bhi[a] + 1:
        e, d = lo[a], +1          # Ende bei lo, Profil liegt in +a
    else:
        e, d = hi[a], -1
    c = [(lo[i] + hi[i]) / 2 for i in range(3)]
    o_ = [i for i in range(3) if i != a]
    pts = []
    if prof_.startswith("Y8080_"):
        xo = 7.0 if prof_.endswith("links") else W - 7.0      # Aussennut, Achse 7 mm hinter der Aussenflaeche
        for zz in (Z_UP0 + 20.0, Z_UP0 + 60.0):
            pts.append(("Automatik", xo, zz))
    elif num == 2:
        k_ = o_[0] if ln[o_[0]] > ln[o_[1]] else o_[1]            # 80er Seite des Querschnitts
        for off in (-20.0, 20.0):
            q = list(c); q[k_] += off
            pts.append(("I-SSV", q[o_[0]], q[o_[1]]))
    else:
        pts.append(("I-SSV", c[o_[0]], c[o_[1]]))
    for typ, u_, v_ in pts:
        axv = [0.0, 0.0, 0.0]; axv[a] = float(d)
        base = [0.0, 0.0, 0.0]; base[a] = e; base[o_[0]] = u_; base[o_[1]] = v_
        if prof_.startswith("Y8080_"):                         # Automatik: x ist fest, z variiert
            base = [u_, 0.0, v_]; base[a] = e
        B_ = V(*base); A_ = V(*axv)
        if typ == "Automatik":
            body = Part.makeCylinder(6.0, 31.0, B_, A_)                         # Schneidhuelse im Holm
            body = body.fuse(Part.makeCylinder(3.0, 9.0, B_ - A_ * 9.0, A_))   # Schraube ins Gegenprofil
        else:
            body = Part.makeCylinder(3.4, 30.0, B_, A_)                         # I-SSV in der Kernbohrung
            body = body.fuse(Part.makeCylinder(3.4, 5.0, B_ - A_ * 5.0, A_))   # Haken in der Nut
        add("VB_%s_%s_%s_%d" % (typ.replace("-", ""), prof_, end, VB_STAT[typ]), body, "nut", "Zentralverbinder", check=False)
        VB_STAT[typ] += 1
print("Zentralverbinder im Modell: %d x I-SSV, %d x Automatik (8080-Ecken), dazu Winkel im Modell" % (VB_STAT["I-SSV"], VB_STAT["Automatik"]))

doc.recompute()

# ---------------- Pruefung ----------------
SLOT_OK = ("Forex",)           # Forex steckt planmaessig in der Nut der Profile
names = [n for n, p in parts.items() if p["check"]]
clash = []
for i, a in enumerate(names):
    sa = parts[a]["shape"]
    for b in names[i + 1:]:
        sb = parts[b]["shape"]
        if not sa.BoundBox.intersect(sb.BoundBox):
            continue
        v = sa.common(sb).Volume
        if v > 1.0:
            fa, fb = parts[a]["group"], parts[b]["group"]
            kind = "Nut (geplant)" if ("Forex" in (fa, fb) and ("Rahmen" in (fa, fb))) else "KOLLISION"
            wk = a if a.startswith(("W4040_", "WK_")) else b if b.startswith(("W4040_", "WK_")) else None
            if kind == "KOLLISION" and ECHT and wk and v < 150:
                kind = "Zentriersteg"   # Steg des Motedis-Winkels liegt nicht in einer Nut
            
            clash.append((kind, a, b, v))
real = [c for c in clash if c[0] == "KOLLISION"]
print("\n=== Ueberschneidungen ===")
for c in real:
    print("KOLLISION  %-28s %-28s %8.0f mm3" % (c[1], c[2], c[3]))
steg = [c for c in clash if c[0] == "Zentriersteg"]
slot = [c for c in clash if c[0] == "Nut (geplant)"]
for c in steg:
    print("STEG ABBRECHEN  %-28s an %s (%.0f mm3)" % (c[2] if c[2].startswith(("W4040_", "WK_")) else c[1],
          c[1] if c[2].startswith(("W4040_", "WK_")) else c[2], c[3]))
print("Kollisionen: %d | Zentriersteg abbrechen: %d | Forex in der Nut (geplant): %d" % (len(real), len(steg), len(slot)))
if FOREX:
    print("Logo (Druck) auf %d Forex-Platten: %s" % (len(logos), ", ".join(logos)))
else:
    print("Forex: weggelassen (FOREX = False)")
for c in slot:
    bb = parts[c[1]]["shape"].common(parts[c[2]]["shape"]).BoundBox
    depth = min(bb.XLength, bb.YLength, bb.ZLength)
    if depth > SLOT_INS + 0.1:
        print("  Forex tiefer als %.0f mm in der Nut: %s / %s (%.1f mm)" % (SLOT_INS, c[1], c[2], depth))
print("\n=== Kontakt der Winkel (Abstand zu beiden verbundenen Teilen) ===")
bad = 0
nbr = 0
for n, p in parts.items():
    if "joins" not in p:
        continue
    nbr += 1
    ds = [p["shape"].distToShape(parts[j]["shape"])[0] for j in p["joins"]]
    if max(ds) > 0.01:
        bad += 1
        print("OFFEN  %-30s %s" % (n, ", ".join("%s %.1f mm" % (j, d) for j, d in zip(p["joins"], ds))))
print("Winkel: %d, davon ohne Kontakt: %d" % (nbr, bad))

# ---------------- Stueckliste ----------------
cuts = {}
for n, p in parts.items():
    if p["kind"] in ("8080", "4080", "4040") and "L" in p:
        k = (p["kind"], round(p["L"], 1))
        cuts[k] = cuts.get(k, 0) + 1
kg = KG_M
mass = sum(kg[k] * L / 1000 * n for (k, L), n in cuts.items())
cnt = lambda pre: sum(1 for n in parts if n.startswith(pre))
cv_by = {}
for prof_, end, num, tgt in cv:
    kind = parts[prof_]["kind"]
    cv_by[kind] = cv_by.get(kind, 0) + 1
print("\n=== Zuschnitt ===")
for (k, L), n in sorted(cuts.items(), key=lambda kv: (kv[0][0], -kv[0][1])):
    print("  %s  %7.1f mm  x %d" % (k, L, n))
print("Profilmasse ca. %.1f kg | Tisch %d x %d mm, Hoehe %.0f mm | Platte %d x %d mm, %d Bohrungen" % (mass, W, D, DESK_H, PLATE_W, PLATE_D, len(holes)))
print("Rack: %s | Einbautiefe %.0f mm | lichte Weite zwischen den Schienen %.1f mm"
      % (RACK_MODE, D - TRAY_Y0, (RACK_PITCH - RACK_FACE) if RACK_MODE != "birke61535" else BOX_IN - 2 * RAIL_W))
print("Winkel 40: %d (davon Rackkasten %d), Winkel 40x80: %d, Winkel 80: %d | Verbinder-Enden: %s"
      % (cnt("W4040_") + cnt("WK_"), cnt("WK_"), cnt("W4080_"), cnt("W8080_"), cv_by))

# Durchbiegung (Einzellast 500 N in Feldmitte, beidseitig gelenkig, E = 70 000 N/mm2)
def durch(I, L, F=500.0):
    return F * L ** 3 / (48 * 70000.0 * I)
print("\n=== Durchbiegung 500 N Mitte, Motedis gegen Alux ===")
print("  8080 Seitenholm 840 mm:          %.2f mm (Alux %.2f mm)" % (durch(I_MM4["8080"][0], 840), durch(I_ALUX["8080"][0], 840)))
print("  8080 vorn/hinten %d mm:         %.2f mm (Alux %.2f mm)" % (W - 2 * P, durch(I_MM4["8080"][0], W - 2 * P), durch(I_ALUX["8080"][0], W - 2 * P)))
print("  4080 hochkant Querstrebe %d mm: %.2f mm (Alux %.2f mm)" % (W - 2 * T, durch(I_MM4["4080"][1], W - 2 * T), durch(I_ALUX["4080"][1], W - 2 * T)))

n_w = cnt("W4040_") + cnt("WK_")
n_w4080 = cnt("W4080_")
n_w8080 = cnt("W8080_")
cv_n = {}
for prof_, end, num, tgt in cv:
    cv_n[parts[prof_]["kind"]] = cv_n.get(parts[prof_]["kind"], 0) + num
n_45 = cnt("V45_")
rows = [["Pos", "Artikel", "Artikelnr", "Menge", "Einheit", "Bemerkung"]]
for (k, L), n in sorted(cuts.items(), key=lambda kv: ({"8080": 0, "4080": 1, "4040": 2}[kv[0][0]], -kv[0][1])):
    nm_ = {"8080": "Aluprofil 80x80L I-Typ Nut 8", "4080": "Aluprofil 40x80L I-Typ Nut 8", "4040": "Aluprofil 40x40L I-Typ Nut 8"}[k]
    rows.append([0, "%s, Zuschnitt %.1f mm" % (nm_, L), "Motedis", n, "Stk", "Laenge im Shop eintragen (50 bis 1980 mm)"])
rows += [
    [0, "Profilende-Option I-SSV 90 Grad (I-Typ), montiert", "Motedis, Option am 40x40L", cv_by.get("4040", 0), "Ende", "Beine oben, unterer Rahmen, Querstreben, Bodenstreben; ob eine Zugangsbohrung im Gegenprofil noetig ist, vor Bestellung klaeren"],
    [0, "Profilende-Option I-SSV 90 Grad (I-Typ), montiert, 2 je Ende", "Motedis, Option am 40x80L", cv_by.get("4080", 0), "Ende", "Querstrebe oben 40x80L hochkant an die Seitenholme"],
    [0, "Schneidhuelse fuer Automatik Verbinder I-Typ Nut 8", "S8ICSFA", 2 * cv_by.get("8080", 0), "Stk", "Seitenholme 80x80L an vorn/hinten: 2 je Ende in den Aussennuten (z 700/740), keine Profilbearbeitung; 0,80 EUR/Stk im 100er-Pack, einzeln + 0,28 PiZu"],
    [0, "Schraube Automatikverbinder DIN 912-M6x40 N8 I-Typ", "Motedis", 2 * cv_by.get("8080", 0), "Stk", "je Schneidhuelse eine; Gegenstueck Hammermutter I-Typ Nut 8 M6 (aus dem 100er-Pack der Tischplatte)"],
    [0, "Profilende-Option M8", "Motedis, Option am 40x40L", 4, "Ende", "Beine unten fuer die Fuesse"],
    [0, "Winkel 40 I-Typ Nut 8", "S8IBR40", n_w, "Stk", "Rahmen %d, Rackkasten %d; Zentrierstege abbrechen an den %d Kastenwinkeln (Holzseite) und am waagerechten Schenkel der 4 Bein-Winkel _y (quer zur Nut); 10er-Packungen" % (cnt("W4040_"), cnt("WK_"), cnt("WK_"))],
    [0, "Winkel 40x80 I-Typ Nut 8", "S8IBR4080", n_w4080, "Stk", "Querstrebe oben (40x80L hochkant) an die Seitenholme, vorn und hinten"],
    [0, "Winkel 80 I-Typ Nut 8", "Motedis, Artikel klaeren", n_w8080, "Stk", "Innenecken 80x80L, Seitenholm an vorn/hinten"],
    [0, "Zylinderschraube DIN 912 M8x16", "DIN 912 M8x16", 2 * cnt("W4040_") + cnt("WK_") + 4 * (n_w4080 + n_w8080) + n_45, "Stk", "2 je Winkel 40, 4 je Winkel 40x80 und Winkel 80, 1 je 45-Grad-Verbinder (Nut)"],
    [0, "Nutenstein mit Steg I-Typ Nut 8 M8", "S8ISMONM8", 2 * cnt("W4040_") + cnt("WK_") + 4 * (n_w4080 + n_w8080) + n_45 + prenuts, "Stk", "Winkel, 45-Grad-Verbinder und %d vorab in die Seitenholme (beide Reihen); 100er-Pack" % prenuts],
    [0, "Winkelverbinder 45 Grad 40 I-Typ Nut 8", "S8IALUCON45", n_45, "Stk", "Eckstreben; ohne Schrauben. Eckstrebenlaenge mit dem STEP pruefen (Makro nimmt Alux-Mass an)"],
    [0, "Zylinderschraube DIN 912 M8x30", "DIN 912 M8x30", n_45, "Stk", "Kernbefestigung 45-Grad-Verbinder"],
    [0, "Justierfuss D80 M8 L80", "Justierfuesse D80 M8 L80 WH", 4, "Stk", "4er-Pack; Gelenk und Traglast laut Datenblatt pruefen"],
    [0, "Siebdruckplatte 18 mm, Zuschnitt %d x %d mm" % (PLATE_W, PLATE_D), "Baumarkt/Holzhandel", 1, "Stk", "Bohrbild docs/build-guide/bohrplan_platte_8080.pdf"],
    [0, "Senkschraube DIN 7991 M6x25", "DIN 7991 M6x25", len(holes), "Stk", "Laenge an der ersten Bohrung pruefen"],
    [0, "Nutenstein mit Steg I-Typ Nut 8 M6", "S8ISMONM6", len(holes), "Stk", "zu den Plattenschrauben; 100er-Pack"],
    [0, "ESD-Matte, fertiges Format ca. 600 x 900 mm", "(Vorschlag)", 1, "Stk", "mit 1-MOhm-Erdungsleitung; Vorgabe 30.11.2026: kleiner, fertiges Format"],
]
if RACK_MODE == "birke61535":
    rows += [
        [0, "Multiplex Birke 15 mm, Zuschnitt %d x %.0f mm" % (BOX_Y1 - BOX_Y0, RACK_CLEAR - 0.4), "Baumarkt/Holzhandel", 2, "Stk", "Rackkasten-Waende, Holzinnenmass 490 mm"],
        [0, "Adam Hall 19\" Heavy Duty Rackschiene 3 HE", "61535 B 3", 4, "Stk", "2 hinten, 2 innen bei y = %.0f" % REAR_RAIL_Y],
        [0, "Senk-Holzschraube 4 x 12", "-", 16, "Stk", "4 je Schiene"],
        [0, "Linsen-Holzschraube 5 x 12", "-", cnt("WK_"), "Stk", "Kastenwinkel an die Wand"],
        [0, "Kaefigmutter M6 + Schraube M6", "Adam Hall 5653", 16, "Satz", "4 je HE-Geraet, Reserve"],
    ]
else:
    rows += [
        [0, "Aluprofil 20x40 I-Typ Nut 6, Zuschnitt %.1f mm" % RACK_CLEAR, "Motedis, Artikel im Shop waehlen", 4, "Stk", "Rackschienen: Flaeche 20 mm mit der Nut zur Geraeteseite, Nutmitte auf x = 267,5 / 732,5; 2 hinten (y = %.0f), 2 innen (Flaeche bei y = %.0f)" % (D, MID_Y + P / 2)],
        [0, "Winkel N6/N8, Druckteil (OO-VB-050)", "cad/stl/winkel_n6n8_probe.stl", 8, "Stk", "1 je Schienenende auf der Aussenseite: 1 x DIN 912 M8x16 + Nutenstein M8 in den Traeger, 2 x DIN 912 M6x12 + Nutenstein B-Typ M6 in die Schiene (nicht im CAD des Tisches, Pruefung in winkel_n6_n8.py)"],
        [0, "Nutenstein mit Steg I-Typ Nut 6 M6 (Federkugel)", "S6ISMONM6G", 16, "Stk", "fuer die Rackschrauben M6 (4 je HE-Geraet, Reserve); Kugel haelt den Stein in Position; 100er-Pack. Dass der M6-Schaft durch die 6-mm-Nut passt, laut Zeichnung S6ISMONM6G pruefen"],
        [0, "Rackschraube M6 mit Scheibe", "(Vorschlag)", 16, "Stk", "je Nutenstein"],
        [0, "19\" Blindblende 1 HE", "(Adam Hall 19\" Parts, Typ waehlen)", 1, "Stk", "freies Fach HE 2 hinten, Beruehrungsschutz"],
    ]
if FRONT_RACK:
    n_dr = sum(drawers.values())
    for zn, z0, z1, split in front_zones:
        rows.append([0, "Aluprofil 20x40 I-Typ Nut 6, Zuschnitt %.1f mm" % (z1 - z0), "Motedis, Artikel im Shop waehlen", 3, "Stk", "vorn %s: 2 Schubladenschienen (20-mm-Flaeche nach vorn, innen an den Beinen, Nutmitte x = %.0f / %.0f) und 1 Mittelstrebe liegend (40-mm-Flaeche nach vorn, Nuten x = %.0f / %.0f)" % (zn, P + 10, W - P - 10, W / 2 - 10, W / 2 + 10)])
    rows += [
        [0, "Druckteile vorn OO-VB-051..054 (je Zone: 2 Winkel schmal, 1 Winkel lang, 2 Laschen gerade, 1 Kroepflasche)", "cad/macros/winkel_n6_n8_vorn.py", 6 * len(front_zones), "Stk", "alles auf der Rueckseite der Schienen; 8 x DIN 912 M6x12 + Nutenstein B-Typ M6, 6 x DIN 912 M8x16 + Nutenstein M8 je Zone; geprueft nur fuer FRONT_MODE 1HE (Zone unten bei voll noch offen)"],
        [0, "Nutenstein mit Steg I-Typ Nut 6 M6 (Federkugel)", "S6ISMONM6G", 4 * n_dr + 4, "Stk", "vorn: 4 je Schublade plus Reserve"],
        [0, "Rackschraube M6 mit Scheibe", "(Vorschlag)", 4 * n_dr + 4, "Stk", "vorn, je Nutenstein"],
    ]
    if FRONT_MODE == "1HE" and SCHUBLADE_AUFLAGE:
        rows += [
            [0, "Aluprofil 20x40 B-Typ Nut 6, Zuschnitt %.1f mm (Pfosten hintere Schubladenauflage)" % (Z_UP0 - z1_top), "Motedis, wie Schienen vorn", 2, "Stk", "x 40..60 / 990..1010, y %.0f..%.0f; aus 150-mm-Stueck saegen (Mindestzuschnitt 50)" % (SCHUBLADE_AUFLAGE_Y, SCHUBLADE_AUFLAGE_Y + P)],
            [0, "Druckteile hintere Schubladenauflage: 2 x Lasche gerade OO-VB-053, 2 x Winkel versetzt OO-VB-057 (links/rechts gespiegelt)", "cad/macros/winkel_n6_n8_vorn.py", 4, "Stk", "4 x DIN 912 M6x12 + Nutenstein B-Typ M6, 4 x DIN 912 M8x16 + Nutenstein M8; die 4040 970 (X_Schublade_hinten) steht in den Zuschnitten"],
        ]
    for n_, c_ in sorted(drawers.items()):
        rows.append([0, "19\" Schublade %d HE" % n_, "(Typ waehlen)", c_, "Stk", "Korpus hoechstens 445 mm breit (lichte Weite je Fach) und hoechstens ca. 590 mm tief; schwere Schubladen hinten abstuetzen"])
for nm_, ln, h in (forex if FOREX else []):
    rows.append([0, "Forex classic 5 mm, Zuschnitt %.1f x %.1f mm" % (ln, h), "(Vorschlag)", 1, "Stk", ("%s, Boden unter dem Rackbereich: 8 mm in die Nuten von Querstrebe unten (Rueckseite) und X_unten_hinten (Vorderseite), vordere Ecken ausklinken, hinten an den Rackschienen 2 x 26 x 25 ausklinken (Laschen OO-VB-055)" % nm_) if nm_ == "Forex_Rack_boden" else ("%s, Wand y = %.0f in den Nuten der Querstrebe oben/unten" % (nm_, MID_Y)) if nm_.startswith("Forex_Rack_") else ("%s, obere Ecken %d x %d ausklinken; bedruckt mit Logo (docs/branding/forex-%s-*.svg)" % (nm_, NOTCH, NOTCH, "seite" if "Seite" in nm_ else "hinten"))])
for r in rows[1:]:
    if len(r) > 5 and isinstance(r[5], str) and r[5].split(",")[0] in FX_WN:
        r[5] += "; an der Rackschiene oben und unten %.0f x %.0f ausklinken (Winkel N6/N8)" % (WN_X, WN_Z + SLOT_INS)
for i, r in enumerate(rows[1:], 1):
    r[0] = i
bom = os.path.join(REPO, "bom", "tisch_8080_motedis_bom.csv")
if os.path.isdir(os.path.dirname(bom)):
    with open(bom, "w", newline="", encoding="utf-8") as f:
        csv.writer(f, delimiter=";").writerows(rows)
    print("BOM geschrieben:", bom)

# ---------------- Druckteile (Winkel/Laschen OO-VB-050..057) ins Modell ----------------
if DRUCKTEILE and RACK_MODE == "profil2040" and not globals().get("_OHNE_DRUCKTEILE"):
    _me = dict(globals())
    for _m in ("winkel_n6_n8.py", "winkel_n6_n8_vorn.py"):
        if _m.endswith("_vorn.py") and FRONT_MODE != "1HE":
            continue
        _pm = os.path.join(REPO, "cad", "macros", _m)
        exec(compile(open(_pm, encoding="utf-8").read(), _pm, "exec"),
             {"__name__": "druckteile", "__file__": _pm, "PRUEFEN": True, "_TISCH_G": _me})

try:
    import FreeCADGui as Gui
    Gui.ActiveDocument.ActiveView.viewIsometric()
    Gui.SendMsgToActiveView("ViewFit")
except Exception:
    pass
