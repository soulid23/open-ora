# open-ora | cad/macros/arm_sensor.py | v1 (2026-11-30, ADR 0012 vorgeschlagen)
# Sensorarm auf dem Analysetisch (Tisch 8080, ADR 0010). Konzeptmodell zum Anschauen, keine Fertigungsdaten.
#   - Fuss als Bruecke auf der Siebdruckplatte: Querstrebe 4080 (y 620) bis hinterer 8080 (y 940), 8 x M8,
#     Distanzhuelsen 18,2 mm durch die Platte (neuer Bohrplan), ESD-Matte 900 x 600 mit Ausschnitt
#   - SCARA mit Hubsaeule 8080, Glieder 300 + 300 als Rechteckrohr 80 x 40 x 3 liegend
#   - J1/J2: zwei Riemenstufen, Stahlcord-Riemen AT5 16 mm, 1:30 (Vorgabe Nutzer 2026-11-30)
#   - Handgelenk J4 (Gieren) und J5 (Nicken), Sensorkopf mit Kamera, Waermebild, ToF und Schwingungssensor (IMU)
#   - eine Beispielpose: Kopf schaut aus 200 mm unter 40 Grad von links auf eine Platine ueber P0
# Massnahmen gegen Schwingung siehe docs/analysis/arm_sensor_vergleich.csv; Input Shaping ist Software.
# Varianten (v2): DRIVE = "riemen" | "zahnrad", LINKS = "rohr" | "druck"; Voreinstellung Riemen + Rohr.
#   Zahnrad-Variante: arm_sensor_zahnrad.py setzt DRIVE = "zahnrad", LINKS = "druck" und startet dieses Makro.
# Start in FreeCAD: exec(open(r"C:\dev\open-ora\cad\macros\arm_sensor.py", encoding="utf-8").read())

import math
import os
import FreeCAD as App
import Part
from FreeCAD import Vector as V

REPO = r"C:\dev\open-ora"
TABLE_DOC = "OpenORA_Tisch8080"
DRIVE = globals().get("DRIVE", "riemen")   # "riemen": Stahlcord AT5 | "zahnrad": Kaufzahnraeder im Getriebekasten
LINKS = globals().get("LINKS", "rohr")     # "rohr": Alu-Rechteckrohr | "druck": gedruckte Glieder und Gehaeuse
SUFFIX = "" if (DRIVE, LINKS) == ("riemen", "rohr") else "_%s_%s" % (DRIVE, LINKS)
DOC_NAME = "OpenORA_Sensorarm" + SUFFIX

# ---------------- Parameter (mm) ----------------
PLATE_TOP = 778.0                   # Oberkante Siebdruckplatte (760 + 18)
MAT_TOP = 780.0
BASE = (500.0, 780.0)               # J1-Achse (Bruecke)
L1, L2 = 300.0, 300.0
BRIDGE = (380.0, 620.0, 590.0, 970.0, 15.0)    # x0, x1, y0, y1, Dicke der Grundplatte
SLEEVE_H = 18.2                     # Distanzhuelse, etwas laenger als die Platte
BOLT_X = (430.0, 470.0, 530.0, 570.0)
BOLT_Y = (620.0, 940.0)             # Querstrebe 4080 (Nutmitte) / innere Nutreihe hinterer 8080
MAT = (50.0, 40.0, 900.0, 600.0)    # ESD-Matte x0, y0, Breite, Tiefe (Standardmass 600 x 900)
MAT_NOTCH = (370.0, 630.0, 580.0)   # Ausschnitt fuer die Bruecke: x0, x1, ab y
COL_W = 80.0                        # Saeule 8080
COL_TOP = 1360.0
# AT5-Stahlcord: Ritzel 15 Zaehne (r 11,9), Stufe 1 1:4, Stufe 2 1:7,5 -> 1:30
R_PIN, R_S1 = 11.9, 47.6
R_J1 = 89.0                         # grosse Scheibe an J1 (Stufe 2)
R_J2 = 75.0                         # grosse Scheibe am Ellbogen (Platz am Glied)
BELT_T, BELT_H = 3.0, 16.0
# Zahnrad-Variante: Stirnraeder Stahl (Kaufteil), zwei Stufen 15/60 und 16/120 -> 1:30
GEAR_J1 = dict(m=1.5, b=15.0)       # J1: Modul 1,5, Zahnbreite 15
GEAR_J2 = dict(m=1.0, b=12.0)       # J2: Modul 1, Zahnbreite 12 (Getriebe sitzt am Ellbogen)
LINK_H = 40.0 if LINKS == "rohr" else 60.0      # Hoehe der Glieder
LINK_R = 50.0                       # gedruckte Glieder: Breite 100 (Rundungen r 50), Wand 4

# Beispielpose: Ziel = Platinenmitte ueber P0, Blick unter TILT gegen die Senkrechte aus Richtung AZ
TARGET = (500.0, 450.0, MAT_TOP + 100.0)
TILT, AZ, WD = 40.0, 180.0, 200.0   # Grad, Grad (180 = von links), Arbeitsabstand mm
A_CAM = 70.0                        # J5-Achse bis Kamera

COL = {"alu": (0.80, 0.81, 0.83), "rohr": (0.70, 0.72, 0.76), "riemen": (0.12, 0.12, 0.12),
       "scheibe": (0.55, 0.57, 0.60), "motor": (0.20, 0.20, 0.22), "kopf": (0.78, 0.42, 0.18),
       "huelse": (0.85, 0.68, 0.25), "esd": (0.20, 0.45, 0.75), "platine": (0.10, 0.45, 0.20),
       "sicht": (1.0, 0.85, 0.2), "imu": (0.9, 0.1, 0.1), "bereich": (0.30, 0.60, 0.90),
       "druck": (0.93, 0.91, 0.86), "stahl": (0.62, 0.63, 0.66), "lager": (0.30, 0.31, 0.35)}

# ---------------- Tisch holen ----------------
if TABLE_DOC not in App.listDocuments():
    exec(open(os.path.join(REPO, "cad", "macros", "tisch_8080.py"), encoding="utf-8").read(), {"__name__": "tisch_8080"})
tdoc = App.getDocument(TABLE_DOC)
if DOC_NAME in App.listDocuments():
    App.closeDocument(DOC_NAME)
doc = App.newDocument(DOC_NAME)
groups = {}
parts = {}


def grp(name):
    if name not in groups:
        groups[name] = doc.addObject("App::DocumentObjectGroup", name)
    return groups[name]


def add(name, shape, kind, group, transp=0, check=True):
    o = doc.addObject("Part::Feature", name)
    o.Shape = shape
    try:
        o.ViewObject.ShapeColor = COL[kind] if kind in COL else kind
        o.ViewObject.Transparency = transp
    except Exception:
        pass
    grp(group).addObject(o)
    if check:
        parts[name] = shape
    return o


holes = [Part.makeCylinder(7.0, 30, V(x, y, 755)) for x in BOLT_X for y in BOLT_Y]
table = {}
for o in tdoc.Objects:
    if o.TypeId != "Part::Feature" or o.Name == "ESD_Matte":
        continue
    s = o.Shape.copy()
    if o.Name == "Siebdruckplatte_18":
        for h in holes:
            s = s.cut(h)
    n = doc.addObject("Part::Feature", "T_" + o.Name)
    n.Shape = s
    try:
        n.ViewObject.ShapeColor = o.ViewObject.ShapeColor
        n.ViewObject.Transparency = o.ViewObject.Transparency
    except Exception:
        pass
    grp("Tisch").addObject(n)
    table[n.Name] = s

# ESD-Matte 900 x 600 mit Ausschnitt
mx, my, mw, md = MAT
mat = Part.makeBox(mw, md, 2.0, V(mx, my, PLATE_TOP))
nx0, nx1, ny = MAT_NOTCH
mat = mat.cut(Part.makeBox(nx1 - nx0, my + md - ny + 1, 4, V(nx0, ny, PLATE_TOP - 1)))
add("ESD_Matte_600x900", mat, "esd", "Tisch", check=False)

# ---------------- Bruecke ----------------
bx0, bx1, by0, by1, bt = BRIDGE
z_b = PLATE_TOP + (SLEEVE_H - 18.0)            # Grundplatte liegt auf den Huelsen
plate = Part.makeBox(bx1 - bx0, by1 - by0, bt, V(bx0, by0, z_b))
for x in BOLT_X:
    for y in BOLT_Y:
        plate = plate.cut(Part.makeCylinder(4.5, bt + 2, V(x, y, z_b - 1)))
add("Bruecke_Grundplatte_15", plate, "alu", "Fuss")
z_top = z_b + bt
for i, x in enumerate(BOLT_X):
    for j, y in enumerate(BOLT_Y):
        sl = Part.makeCylinder(7.0, SLEEVE_H, V(x, y, 760.0)).cut(Part.makeCylinder(4.2, SLEEVE_H + 2, V(x, y, 759)))
        add("Distanzhuelse_%d_%d" % (j, i), sl, "huelse", "Fuss")
        add("Schraube_M8_%d_%d" % (j, i), Part.makeCylinder(6.5, 8, V(x, y, z_top)), "motor", "Fuss")

# ---------------- Hilfsfunktionen ----------------
def hull(c1, r1, c2, r2, z0, h):
    dx, dy = c2[0] - c1[0], c2[1] - c1[1]
    d = math.hypot(dx, dy)
    phi = math.atan2(dy, dx)
    th = math.acos((r1 - r2) / d)
    def p(c, r, a):
        return V(c[0] + r * math.cos(a), c[1] + r * math.sin(a), z0)
    pts = [p(c1, r1, phi + th), p(c2, r2, phi + th), p(c2, r2, phi - th), p(c1, r1, phi - th)]
    face = Part.Face(Part.makePolygon(pts + [pts[0]]))
    s = face.extrude(V(0, 0, h))
    return s.fuse(Part.makeCylinder(r1, h, V(c1[0], c1[1], z0))).fuse(Part.makeCylinder(r2, h, V(c2[0], c2[1], z0)))


def belt(name, c1, r1, c2, r2, z0):
    outer = hull(c1, r1 + BELT_T, c2, r2 + BELT_T, z0, BELT_H)
    inner = hull(c1, r1, c2, r2, z0 - 1, BELT_H + 2)
    add(name, outer.cut(inner), "riemen", "Antriebe")


def pulley(name, c, r, z0, group="Antriebe"):
    s = Part.makeCylinder(r, BELT_H, V(c[0], c[1], z0))
    s = s.fuse(Part.makeCylinder(r + 3, 1.5, V(c[0], c[1], z0 - 1.5))).fuse(Part.makeCylinder(r + 3, 1.5, V(c[0], c[1], z0 + BELT_H)))
    add(name, s, "scheibe", group)


def motor(name, c, z0, length=48.0, size=42.3, group="Antriebe"):
    s = Part.makeBox(size, size, length, V(c[0] - size / 2, c[1] - size / 2, z0))
    s = s.fuse(Part.makeCylinder(2.5, 24, V(c[0], c[1], z0 + length)))
    add(name, s, "motor", group)


def bar(name, p0, p1, w, h, z0, over0, over1, kind, group, tube=3.0):
    """Glied als Rechteckrohr liegend: von p0 nach p1 (xy), Breite w, Hoehe h; over0/over1 = Ueberstand am Anfang/Ende
    (negativ = beginnt erst hinter p0, z. B. am Schlitten)."""
    L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    s = Part.makeBox(L + over0 + over1, w, h, V(-over0, -w / 2, 0))
    if tube:
        s = s.cut(Part.makeBox(L + over0 + over1 + 2, w - 2 * tube, h - 2 * tube, V(-over0 - 1, -w / 2 + tube, tube)))
    s.rotate(V(0, 0, 0), V(0, 0, 1), math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0])))
    s.translate(V(p0[0], p0[1], z0))
    add(name, s, kind, group)


def gear(name, c, n, m, z0, b, bore, phase=0.0, group="Antriebe"):
    """Stirnrad (vereinfachte Trapezzaehne), n Zaehne, Modul m; phase in Grad (Zahn zeigt in diese Richtung)."""
    r = m * n / 2.0
    ra, rf = r + m, r - 1.25 * m
    p = 2 * math.pi / n
    ph = math.radians(phase)
    pts = []
    for i in range(n):
        a0 = ph + i * p
        for rr, da in ((rf, -0.27), (ra, -0.12), (ra, 0.12), (rf, 0.27)):
            pts.append(V(c[0] + rr * math.cos(a0 + da * p), c[1] + rr * math.sin(a0 + da * p), z0))
    s = Part.Face(Part.makePolygon(pts + [pts[0]])).extrude(V(0, 0, b))
    if bore:
        s = s.cut(Part.makeCylinder(bore / 2, b + 2, V(c[0], c[1], z0 - 1)))
    add(name, s, "stahl", group)
    return r


def mesh_phase(n_a, n_b, c_a, c_b):
    """Phasen, damit Zahn von A in eine Luecke von B greift."""
    phi = math.degrees(math.atan2(c_b[1] - c_a[1], c_b[0] - c_a[0]))
    return phi, phi + 180.0 + 180.0 / n_b


def bearing(name, c, z0, d_out, d_in, b, group="Antriebe"):
    s = Part.makeCylinder(d_out / 2, b, V(c[0], c[1], z0)).cut(Part.makeCylinder(d_in / 2, b + 2, V(c[0], c[1], z0 - 1)))
    add(name, s, "lager", group)


def shaft(name, c, z0, h, d, kind="stahl", group="Antriebe"):
    add(name, Part.makeCylinder(d / 2, h, V(c[0], c[1], z0)), kind, group)


def housing(name, circles, z0, h, wall=4.0, holes=(), group="Antriebe"):
    """Gedruckter Getriebekasten: Huelle um Kreise [(c, r), ...], hohl, durchsichtig."""
    def body(dr, za, hh):
        sh = None
        for (c1, r1), (c2, r2) in zip(circles[:-1], circles[1:]):
            part = hull(c1, r1 + dr, c2, r2 + dr, za, hh)
            sh = part if sh is None else sh.fuse(part)
        return sh
    s = body(0, z0, h).cut(body(-wall, z0 + wall, h - 2 * wall))
    for c, d in holes:
        s = s.cut(Part.makeCylinder(d / 2, h + 2, V(c[0], c[1], z0 - 1)))
    add(name, s.removeSplitter(), "druck", group, transp=55)


def printed_link(name, p0, p1, z0, group="Arm"):
    s = hull(p0, LINK_R, p1, LINK_R, z0, LINK_H)
    add(name, s, "druck", group)


def unit(v):
    n = math.sqrt(sum(a * a for a in v))
    return [a / n for a in v]

# ---------------- Pose (inverse Kinematik) ----------------
t, a = math.radians(TILT), math.radians(AZ)
u = unit((math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), math.cos(t)))   # vom Ziel zur Kamera
cam = [TARGET[i] + WD * u[i] for i in range(3)]
W = [TARGET[i] + (WD + A_CAM) * u[i] for i in range(3)]                           # J5-Achse
rx, ry = W[0] - BASE[0], W[1] - BASE[1]
r = math.hypot(rx, ry)
c2 = (r * r - L1 * L1 - L2 * L2) / (2 * L1 * L2)
if abs(c2) > 1:
    raise ValueError("Pose ausserhalb der Reichweite: r = %.0f mm" % r)
best = None
for sgn in (1, -1):
    q2 = sgn * math.acos(c2)
    q1 = math.atan2(ry, rx) - math.atan2(L2 * math.sin(q2), L1 + L2 * math.cos(q2))
    elbow = (BASE[0] + L1 * math.cos(q1), BASE[1] + L1 * math.sin(q1))
    if best is None or elbow[1] > best[2][1]:          # Ellbogen nach hinten (weg vom Sitzplatz)
        best = (q1, q2, elbow)
q1, q2, ELBOW = best
WXY = (W[0], W[1])
Z_FORE_BOT = W[2] + 110.0           # Unterkante Unterarm
Z_FORE = (Z_FORE_BOT, Z_FORE_BOT + LINK_H)
Z_UPPER = (Z_FORE_BOT + LINK_H, Z_FORE_BOT + 2 * LINK_H)
DIR1 = (math.cos(q1), math.sin(q1))                              # Richtung Oberarm

# ---------------- J1: Lager, Antrieb, Saeule ----------------
zj = z_top
add("J1_Lagergehaeuse", Part.makeCylinder(60, 40, V(BASE[0], BASE[1], zj)), "alu", "Arm")
if DRIVE == "riemen":
    z_s2 = zj + 43.0                    # Ebene Stufe 2 (grosse Scheibe an J1)
    z_s1 = z_s2 + BELT_H + 8.0          # Ebene Stufe 1 (am Motor)
    MID1 = (BASE[0], BASE[1] + 130.0)   # Zwischenwelle J1
    MOT1 = (BASE[0] - 90.0, BASE[1] + 130.0)   # Motor neben der Zwischenwelle, frei von den M8-Schrauben
    pulley("J1_Scheibe_Abtrieb_d178", BASE, R_J1, z_s2)
    pulley("J1_Ritzel_Stufe2", MID1, R_PIN, z_s2)
    belt("J1_Riemen_Stufe2_AT5_16_Stahlcord", BASE, R_J1, MID1, R_PIN, z_s2)
    pulley("J1_Scheibe_Stufe1", MID1, R_S1, z_s1)
    motor("J1_Motor_NEMA17_60", MOT1, zj, length=60.0)
    pulley("J1_Ritzel_Stufe1", MOT1, R_PIN, z_s1)
    belt("J1_Riemen_Stufe1_AT5_16_Stahlcord", MID1, R_S1, MOT1, R_PIN, z_s1)
    add("J1_Zwischenwelle", Part.makeCylinder(6, z_s1 + BELT_H - zj, V(MID1[0], MID1[1], zj)).fuse(
        Part.makeCylinder(20, 10, V(MID1[0], MID1[1], zj))), "alu", "Antriebe")
    z_col0 = z_s2 + BELT_H + 2

else:
    m, bw = GEAR_J1["m"], GEAR_J1["b"]
    a2 = m * (16 + 120) / 2.0                 # Achsabstand Stufe 2
    a1 = m * (15 + 60) / 2.0                  # Achsabstand Stufe 1
    MID1 = (BASE[0], BASE[1] + a2)
    MOT1 = (MID1[0] - a1, MID1[1])
    z_g1 = zj + 67.0                          # Stufe 1 (ueber dem stehenden Motor, Boden des Kastens auf dem Motor)
    z_g2 = z_g1 + bw + 5.0                    # Stufe 2 (grosses Rad an der Saeule)
    motor("J1_Motor_NEMA17_60", MOT1, zj, length=60.0)
    p_a, p_b = mesh_phase(15, 60, MOT1, MID1)
    gear("J1_Ritzel_15Z_m1.5", MOT1, 15, m, z_g1, bw, 5.0, p_a)
    gear("J1_Zahnrad_60Z_m1.5", MID1, 60, m, z_g1, bw, 10.0, p_b)
    p_a, p_b = mesh_phase(16, 120, MID1, BASE)
    gear("J1_Ritzel_16Z_m1.5", MID1, 16, m, z_g2, bw, 10.0, p_a)
    gear("J1_Zahnrad_120Z_m1.5_spielarm", BASE, 120, m, z_g2, bw, 0.0, p_b)
    shaft("J1_Nabe_Saeule", BASE, zj + 40.0, z_g2 - zj - 40.0, 60.0, "alu")
    z_h0, z_h1 = z_g1 - 6.0, z_g2 + bw + 6.0
    shaft("J1_Zwischenwelle_d10", MID1, z_h0 - 2, z_h1 - z_h0 + 4, 10.0)
    for k, zb in enumerate((z_h0, z_h1 - 8.0)):
        bearing("J1_Lager_6000_Zwischenwelle_%d" % k, MID1, zb, 26.0, 10.0, 8.0)
    housing("J1_Getriebekasten_gedruckt", [(BASE, 98.0), (MID1, 52.0), (MOT1, 26.0)], z_h0, z_h1 - z_h0,
            holes=[(BASE, 122.0), (MOT1, 24.0)])
    for k, pp in enumerate(((412.0, 720.0), (588.0, 720.0), (474.0, 918.0), (540.0, 925.0))):
        shaft("J1_Stuetze_%d" % k, pp, zj, z_h0 - zj, 12.0, "alu")
    z_col0 = z_g2 + bw + 2.0
col = Part.makeBox(COL_W, COL_W, COL_TOP - z_col0, V(BASE[0] - COL_W / 2, BASE[1] - COL_W / 2, z_col0))
add("Saeule_8080", col, "alu", "Arm")
# Z-Achse: Schienen, Spindel, Motor oben, Schlitten
for dx in (-25, 25):
    add("Z_Schiene_MGN12_%+d" % dx, Part.makeBox(12, 8, COL_TOP - z_col0 - 40, V(BASE[0] + dx - 6, BASE[1] + COL_W / 2, z_col0 + 20)), "motor", "Arm")
add("Z_Spindel_TR8", Part.makeCylinder(4, COL_TOP - z_col0 - 30, V(BASE[0], BASE[1] + COL_W / 2 + 14, z_col0 + 15)), "scheibe", "Arm")
motor("Z_Motor_NEMA17", (BASE[0], BASE[1] + COL_W / 2 + 14), COL_TOP, group="Arm")
carr = Part.makeBox(130, 130, Z_UPPER[1] - Z_FORE[0] + 20, V(BASE[0] - 65, BASE[1] - 65, Z_FORE[0] + 10))
carr = carr.cut(Part.makeBox(COL_W + 34, COL_W + 34, 400, V(BASE[0] - COL_W / 2 - 17, BASE[1] - COL_W / 2 - 17, Z_FORE[0])))
add("Z_Schlitten", carr, "rohr", "Arm")

# ---------------- Glieder ----------------
if LINKS == "rohr":
    bar("Oberarm_Rohr_80x40x3", BASE, ELBOW, 80, 40, Z_UPPER[0], -65, 45, "rohr", "Arm")   # beginnt am Schlitten
    bar("Unterarm_Rohr_80x40x3", ELBOW, WXY, 80, 40, Z_FORE[0], 45, 45, "rohr", "Arm")
    add("J2_Lager_Ellbogen", Part.makeCylinder(40, 80, V(ELBOW[0], ELBOW[1], Z_FORE[0])), "alu", "Arm")
else:
    root = (BASE[0] + 115 * DIR1[0], BASE[1] + 115 * DIR1[1])          # beginnt am Schlitten
    printed_link("Oberarm_gedruckt_PETG_PA-CF", root, ELBOW, Z_UPPER[0])
    printed_link("Unterarm_gedruckt_PETG_PA-CF", ELBOW, WXY, Z_FORE[0])
    shaft("J2_Hohlwelle_d30", ELBOW, Z_FORE[0] + 4, Z_UPPER[1] - Z_FORE[0] + 8, 30.0)
    for k, zb in enumerate((Z_UPPER[0] + 2, Z_UPPER[1] - 15)):
        bearing("J2_Lager_6006_Ellbogen_%d" % k, ELBOW, zb, 55.0, 30.0, 13.0)

if DRIVE == "riemen":
    # J2-Antrieb: Motor und Zwischenwelle auf dem Oberarm vor dem Schlitten, Stufe 2 am Oberarm entlang zum Ellbogen
    back = (BASE[0] + 120 * math.cos(q1), BASE[1] + 120 * math.sin(q1))
    mot2 = (back[0] + 75 * math.sin(q1), back[1] - 75 * math.cos(q1))
    z_b2 = Z_UPPER[1] + 52.0
    motor("J2_Motor_NEMA17", mot2, Z_UPPER[1], length=48.0)
    pulley("J2_Ritzel_Stufe1", mot2, R_PIN, z_b2 + BELT_H + 6)
    pulley("J2_Scheibe_Stufe1", back, R_S1, z_b2 + BELT_H + 6)
    belt("J2_Riemen_Stufe1_AT5_16_Stahlcord", back, R_S1, mot2, R_PIN, z_b2 + BELT_H + 6)
    pulley("J2_Ritzel_Stufe2", back, R_PIN, z_b2)
    add("J2_Zwischenwelle", Part.makeCylinder(6, z_b2 + 2 * BELT_H + 6 - Z_UPPER[1], V(back[0], back[1], Z_UPPER[1])), "alu", "Antriebe")
    pulley("J2_Scheibe_Ellbogen_d150", ELBOW, R_J2, z_b2)
    add("J2_Welle_Ellbogen", Part.makeCylinder(10, z_b2 - Z_UPPER[1], V(ELBOW[0], ELBOW[1], Z_UPPER[1])), "alu", "Antriebe")
    belt("J2_Riemen_Stufe2_AT5_16_Stahlcord", back, R_PIN, ELBOW, R_J2, z_b2)


else:
    # Getriebekasten auf dem Oberarm am Ellbogen; Motor kopfueber oben drauf
    m, bw = GEAR_J2["m"], GEAR_J2["b"]
    a2 = m * (16 + 120) / 2.0
    a1 = m * (15 + 60) / 2.0
    MID2 = (ELBOW[0] - a2 * DIR1[0], ELBOW[1] - a2 * DIR1[1])
    MOT2 = (MID2[0] + a1 * DIR1[1], MID2[1] - a1 * DIR1[0])
    z2 = Z_UPPER[1] + 6.0
    z1 = z2 + bw + 5.0
    p_a, p_b = mesh_phase(16, 120, MID2, ELBOW)
    gear("J2_Ritzel_16Z_m1", MID2, 16, m, z2, bw, 10.0, p_a)
    gear("J2_Zahnrad_120Z_m1_spielarm", ELBOW, 120, m, z2, bw, 30.0, p_b)
    p_a, p_b = mesh_phase(15, 60, MOT2, MID2)
    gear("J2_Ritzel_15Z_m1", MOT2, 15, m, z1, bw, 5.0, p_a)
    gear("J2_Zahnrad_60Z_m1", MID2, 60, m, z1, bw, 10.0, p_b)
    z_top2 = z1 + bw + 6.0
    shaft("J2_Zwischenwelle_d10", MID2, Z_UPPER[1] - 2, z_top2 - Z_UPPER[1] + 4, 10.0)
    for k, zb in enumerate((Z_UPPER[1], z_top2 - 8.0)):
        bearing("J2_Lager_6000_Zwischenwelle_%d" % k, MID2, zb, 26.0, 10.0, 8.0)
    housing("J2_Getriebekasten_gedruckt", [(ELBOW, 66.0), (MID2, 36.0), (MOT2, 26.0)], Z_UPPER[1], z_top2 - Z_UPPER[1],
            holes=[(MOT2, 24.0), (ELBOW, 32.0)])
    mb = Part.makeBox(42.3, 42.3, 48.0, V(MOT2[0] - 21.15, MOT2[1] - 21.15, z_top2))
    add("J2_Motor_NEMA17_kopfueber", mb.fuse(Part.makeCylinder(2.5, z_top2 - z1 + 2, V(MOT2[0], MOT2[1], z1))), "motor", "Antriebe")

# ---------------- Handgelenk und Sensorkopf ----------------
add("J4_Gehaeuse", Part.makeCylinder(32, Z_FORE[0] - (W[2] + 30), V(W[0], W[1], W[2] + 30)), "alu", "Handgelenk")
yaw = math.degrees(math.atan2(u[1], u[0])) + 180.0           # Kopf schaut zum Ziel
q2d = math.degrees(q2)
fdir = math.atan2(WXY[1] - ELBOW[1], WXY[0] - ELBOW[0])
m4 = (W[0] - 70 * math.cos(fdir), W[1] - 70 * math.sin(fdir))
motor("J4_Motor_NEMA17_kurz", m4, Z_FORE[1], length=34.0, group="Handgelenk")
# J5: Achse waagerecht, quer zur Blickrichtung
pitch_axis = V(-math.sin(a), math.cos(a), 0)
j5 = Part.makeCylinder(20, 80, V(0, 0, -40), V(0, 0, 1))
j5.rotate(V(0, 0, 0), V(0, 0, 1).cross(pitch_axis) if V(0, 0, 1).cross(pitch_axis).Length > 1e-6 else V(1, 0, 0),
          math.degrees(V(0, 0, 1).getAngle(pitch_axis)))
j5.translate(V(*W))
add("J5_Gehaeuse", j5, "alu", "Handgelenk")
add("J4_J5_Gabel", Part.makeBox(30, 30, 40, V(W[0] - 15, W[1] - 15, W[2] + 10)), "alu", "Handgelenk")
m5 = Part.makeBox(35, 35, 35, V(-17.5, -17.5, 0))
m5.translate(V(W[0], W[1], W[2]) + pitch_axis * 42 + V(0, 0, -17.5) - pitch_axis * 0)
add("J5_Motor_NEMA14", m5, "motor", "Handgelenk")
# Kopf im eigenen System: z-Achse = u (Rueckseite), Kamera blickt nach -u
rot = App.Rotation(V(0, 0, 1), V(*u))
def placed(shape, origin):
    s = shape.copy()
    s.Placement = App.Placement(V(*origin), rot).multiply(s.Placement)
    return s
head = Part.makeBox(90, 60, 50, V(-45, -30, -25))
add("Sensorkopf_Kamera_Waermebild_ToF", placed(head, cam), "kopf", "Sensorkopf")
add("Sensorkopf_Objektiv", placed(Part.makeCylinder(15, 30, V(-18, 0, -55)), cam), "motor", "Sensorkopf")
add("Sensorkopf_Waermebild", placed(Part.makeCylinder(9, 12, V(25, 0, -37)), cam), "motor", "Sensorkopf")
add("Sensorkopf_IMU_Schwingungssensor", placed(Part.makeBox(16, 16, 6, V(-8, 18, 25)), cam), "imu", "Sensorkopf")
add("Sensorkopf_Halter", placed(Part.makeBox(30, 20, A_CAM - 25, V(-15, -10, 25)), cam), "alu", "Sensorkopf")
cone = Part.makeCone(8, math.tan(math.radians(28)) * (WD - 55) + 8, WD - 55, V(-18, 0, -55), V(0, 0, -1))
add("Sichtkegel", placed(cone, cam), "sicht", "Anzeige", transp=80, check=False)

# ---------------- Objekt und Arbeitsbereich ----------------
pcb = Part.makeBox(160, 100, 1.6, V(TARGET[0] - 80, TARGET[1] - 50, TARGET[2] - 1.6))
add("Platine_Beispiel_ueber_P0", pcb, "platine", "Anzeige", check=False)
for i, (sx, sy) in enumerate(((-70, -40), (70, -40), (-70, 40), (70, 40))):
    add("Platine_Stuetze_%d" % i, Part.makeCylinder(3, TARGET[2] - 1.6 - MAT_TOP, V(TARGET[0] + sx, TARGET[1] + sy, MAT_TOP)), "alu", "Anzeige", check=False)
ring = Part.makeCylinder(L1 + L2, 0.5, V(BASE[0], BASE[1], MAT_TOP + 0.2)).cut(Part.makeCylinder(abs(L1 - L2) + 60, 1, V(BASE[0], BASE[1], MAT_TOP)))
ring = ring.common(Part.makeBox(1000, 1000, 5, V(0, 0, MAT_TOP - 1)))
add("Reichweite_Handgelenk", ring, "bereich", "Anzeige", transp=85, check=False)
add("Praesentationszone_P0", Part.makeBox(200, 200, 0.6, V(400, 350, MAT_TOP + 0.4)), "platine", "Anzeige", transp=70, check=False)
doc.recompute()

# ---------------- Pruefung ----------------
print("=== Pose ===")
print("Ziel (%.0f, %.0f, %.0f), Blick %.0f Grad aus Richtung %.0f Grad, Abstand %.0f mm" % (TARGET + (TILT, AZ, WD)))
print("J1 %.1f Grad, J2 %.1f Grad, Handgelenk-Radius %.0f mm, Unterkante Unterarm z %.0f (%.0f ueber Matte)"
      % (math.degrees(q1), q2d, r, Z_FORE[0], Z_FORE[0] - MAT_TOP))
print("Kamera bei (%.0f, %.0f, %.0f), J5 bei (%.0f, %.0f, %.0f)" % tuple(cam + W))
print("\n=== Ueberschneidungen Arm/Fuss gegen Tisch ===")
hits = 0
for an, ash in parts.items():
    for tn, tsh in table.items():
        if not ash.BoundBox.intersect(tsh.BoundBox):
            continue
        vol = ash.common(tsh).Volume
        if vol > 1.0:
            hits += 1
            print("KOLLISION  %-36s %-30s %8.0f mm3" % (an, tn, vol))
names = list(parts)
for i in range(len(names)):
    for j in range(i + 1, len(names)):
        s1, s2 = parts[names[i]], parts[names[j]]
        fit = ("Zahnrad", "Ritzel", "welle", "Welle", "Lager", "Nabe", "Motor")
        if any(f in names[i] for f in fit) and any(f in names[j] for f in fit):
            continue                                  # gewollte Passungen und Zahneingriff
        if s1.BoundBox.intersect(s2.BoundBox):
            vol = s1.common(s2).Volume
            if vol > 50.0:
                print("im Arm    %-36s %-30s %8.0f mm3" % (names[i], names[j], vol))
print("Kollisionen mit dem Tisch: %d" % hits)

def wait(sec=1.2):
    """Kamerafahrten (Animation) abwarten."""
    import time
    import FreeCADGui as Gui
    t0 = time.time()
    while time.time() - t0 < sec:
        Gui.updateGui()
        time.sleep(0.02)


def save_views():
    import FreeCADGui as Gui
    v = Gui.ActiveDocument.ActiveView
    img_dir = os.path.join(REPO, "docs", "images")
    def shot(view_fn, fname, select=None):
        view_fn()
        wait()
        Gui.Selection.clearSelection()
        if select:
            for g in select:
                for o in groups[g].Group:
                    Gui.Selection.addSelection(o)
            Gui.SendMsgToActiveView("ViewSelection")
        else:
            Gui.SendMsgToActiveView("ViewFit")
        wait()
        Gui.Selection.clearSelection()
        wait(0.3)
        v.saveImage(os.path.join(img_dir, fname), 1600, 1100, "White")
    arm = ("Arm", "Antriebe", "Handgelenk", "Sensorkopf", "Fuss", "Anzeige")
    shot(v.viewIsometric, "arm_sensor_konzept%s_iso.png" % SUFFIX)
    shot(v.viewIsometric, "arm_sensor_konzept%s_nah.png" % SUFFIX, arm)
    shot(v.viewLeft, "arm_sensor_konzept%s_links.png" % SUFFIX, arm)
    shot(v.viewRear, "arm_sensor_konzept%s_hinten.png" % SUFFIX, arm)
    v.viewIsometric()
    wait()
    Gui.SendMsgToActiveView("ViewFit")


try:
    save_views()
except Exception as e:
    print("Bilder:", e)
# ---------------- Kaufteile Zahnrad-Variante ----------------
if DRIVE == "zahnrad":
    rows = [["Pos", "Artikel", "Spezifikation", "Menge", "Einheit", "Bemerkung"],
        [0, "Stirnrad Stahl, Modul 1,5, 15 Zaehne", "Zahnbreite 15, Bohrung 5 (Motorwelle)", 1, "Stk", "J1 Stufe 1"],
        [0, "Stirnrad Stahl, Modul 1,5, 60 Zaehne", "Zahnbreite 15, Bohrung 10", 1, "Stk", "J1 Stufe 1"],
        [0, "Stirnrad Stahl, Modul 1,5, 16 Zaehne", "Zahnbreite 15, Bohrung 10", 1, "Stk", "J1 Stufe 2"],
        [0, "Stirnrad Stahl, Modul 1,5, 120 Zaehne, spielarm", "Zahnbreite 15, Nabe an die Saeule", 1, "Stk", "J1 Stufe 2; verspannt (geteiltes Rad mit Feder) oder Vorspannung"],
        [0, "Stirnrad Stahl, Modul 1, 15 Zaehne", "Zahnbreite 12, Bohrung 5", 1, "Stk", "J2 Stufe 1"],
        [0, "Stirnrad Stahl, Modul 1, 60 Zaehne", "Zahnbreite 12, Bohrung 10", 1, "Stk", "J2 Stufe 1"],
        [0, "Stirnrad Stahl, Modul 1, 16 Zaehne", "Zahnbreite 12, Bohrung 10", 1, "Stk", "J2 Stufe 2"],
        [0, "Stirnrad Stahl, Modul 1, 120 Zaehne, spielarm", "Zahnbreite 12, Bohrung 30", 1, "Stk", "J2 Stufe 2; verspannt oder Vorspannung"],
        [0, "Rillenkugellager 6000-2RS", "10 x 26 x 8", 4, "Stk", "Zwischenwellen J1 und J2"],
        [0, "Rillenkugellager 6006-2RS", "30 x 55 x 13", 2, "Stk", "Ellbogen J2, angestellt"],
        [0, "Rillenkugellager 6010-2RS (oder Vierpunktlager)", "50 x 80 x 16", 2, "Stk", "J1 Saeule, Abstand >= 80 mm"],
        [0, "Welle Silberstahl h9", "Durchmesser 10, Laenge ca. 60", 2, "Stk", "Zwischenwellen"],
        [0, "Hohlwelle Stahl", "30 x 25, Laenge ca. 140", 1, "Stk", "Ellbogen, Kabel durch die Welle"],
        [0, "Schrittmotor NEMA17, 60 mm", "Haltemoment ca. 0,65 Nm", 1, "Stk", "J1"],
        [0, "Schrittmotor NEMA17, 48 mm", "Haltemoment ca. 0,45 Nm", 1, "Stk", "J2, kopfueber am Ellbogen"],
        [0, "Absolutgeber am Abtrieb", "z. B. Magnet-Encoder 14 Bit", 2, "Stk", "J1, J2: Spiel und Position messen"],
        [0, "Druckteil Oberarm", "PETG oder PA-CF, 100 x 60, Wand 4, Rippen", 1, "Stk", "Lagersitze nachbearbeiten oder Alu-Einsatz"],
        [0, "Druckteil Unterarm", "PETG oder PA-CF, 100 x 60, Wand 4, Rippen", 1, "Stk", ""],
        [0, "Druckteil Getriebekasten J1", "PETG/ASA/PA-CF, Lagersitze mit Passung", 1, "Stk", "Achsabstand pruefen, ggf. Alu-Lagerplatte"],
        [0, "Druckteil Getriebekasten J2", "PETG/ASA/PA-CF", 1, "Stk", ""],
    ]
    for i, rr in enumerate(rows[1:], 1):
        rr[0] = i
    import csv
    bom = os.path.join(REPO, "bom", "arm_sensor%s_bom.csv" % SUFFIX)
    with open(bom, "w", newline="", encoding="utf-8") as f:
        csv.writer(f, delimiter=";").writerows(rows)
    print("Kaufteile:", bom)

out = os.path.join(REPO, "cad", "frame", DOC_NAME + ".FCStd")
doc.saveAs(out)
print("gespeichert:", out)
