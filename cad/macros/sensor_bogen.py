# open-ora | cad/macros/sensor_bogen.py | v1 (2026-11-30, Entwurf ADR 0013)
# "Sensorbogen": idealer Sensorarm fuer den Analysetisch, neu gedacht ohne die bisherigen Annahmen.
# Nur die Tischplatte (Tisch 8080) ist gesetzt. Prinzip: Kugelkoordinaten um einen festen Zielpunkt
# (Remote Center of Motion). Die Kamera zeigt durch die Geometrie immer auf den Zielpunkt.
#   A  Azimut: Wagen mit Stahl-V-Rollen auf einem C-Ring (Alu 12 mm, Radius 360..440, 270 Grad, vorn 90 Grad offen)
#   E  Elevation: Wagen auf einem Viertelbogen (Kastenprofil aus zwei Blechen, Radius 420), 0 bis 80 Grad
#   R  Abstand: Linearachse zum Zielpunkt hin, Arbeitsabstand 150 bis 250 mm (auch Fokus-Stapel)
#   Antriebe A und E: Stahlcord-Riemen als Omega-Antrieb, Weg direkt am grossen Radius per Magnetband gemessen
#   Kopf: Kamera mit Ringlicht (Kreuzpolarisation), Waermebild, ToF, Schwingungssensor (IMU)
# Rechnung: cad/analysis/sensor_bogen.py
# Start in FreeCAD: exec(open(r"C:\dev\open-ora\cad\macros\sensor_bogen.py", encoding="utf-8").read())

import math
import os
import FreeCAD as App
import Part
from FreeCAD import Vector as V

REPO = r"C:\dev\open-ora"
TABLE_DOC = "OpenORA_Tisch8080"
DOC_NAME = "OpenORA_Sensorbogen"

# ---------------- Parameter (mm) ----------------
PLATE_TOP, MAT_TOP = 778.0, 780.0
C = (500.0, 500.0)                  # Zielpunkt in der Tischmitte
ZT = MAT_TOP + 100.0                # Hoehe des Zielpunkts (Objektoberseite, vom Objekthalter eingestellt)
R_ARC = 420.0                       # Bogenmitte (Platz fuer Kopf + Linearachse bei 250 mm Abstand)
ARC_T, ARC_W = 40.0, 40.0           # Bogen: radiale Hoehe, Breite (zwei Bleche 8 mm + Abstandshalter)
RING = (360.0, 440.0, 12.0)         # C-Ring innen, aussen, Dicke
RING_Z = MAT_TOP + 20.0             # Unterkante Ring (auf Distanzhuelsen ueber der Matte)
RING_OPEN = (225.0, 315.0)          # offener Bereich vorn (Grad, 270 = Richtung Sitzplatz)
WD_RANGE = (150.0, 250.0)
POSE = (140.0, 45.0, 200.0)         # Azimut (Grad), Elevation (Grad gegen die Senkrechte), Arbeitsabstand
GHOSTS = [(90.0, 0.0, 200.0), (20.0, 60.0, 170.0), (200.0, 70.0, 240.0)]   # weitere Posen, durchsichtig
MAT = (50.0, 40.0, 900.0, 600.0)

COL = {"alu": (0.80, 0.81, 0.83), "ring": (0.72, 0.74, 0.78), "riemen": (0.12, 0.12, 0.12),
       "motor": (0.20, 0.20, 0.22), "kopf": (0.78, 0.42, 0.18), "huelse": (0.85, 0.68, 0.25),
       "esd": (0.20, 0.45, 0.75), "platine": (0.10, 0.45, 0.20), "sicht": (1.0, 0.85, 0.2),
       "imu": (0.9, 0.1, 0.1), "licht": (1.0, 1.0, 0.85), "band": (0.55, 0.35, 0.15), "stahl": (0.62, 0.63, 0.66)}

# ---------------- Tisch holen (nur Rahmen und Platte) ----------------
if TABLE_DOC not in App.listDocuments():
    exec(open(os.path.join(REPO, "cad", "macros", "tisch_8080.py"), encoding="utf-8").read(), {"__name__": "tisch_8080"})
tdoc = App.getDocument(TABLE_DOC)
if DOC_NAME in App.listDocuments():
    App.closeDocument(DOC_NAME)
doc = App.newDocument(DOC_NAME)
groups, parts, table = {}, {}, {}


def grp(name):
    if name not in groups:
        groups[name] = doc.addObject("App::DocumentObjectGroup", name)
    return groups[name]


def add(name, shape, kind, group, transp=0, check=True):
    o = doc.addObject("Part::Feature", name)
    o.Shape = shape
    try:
        o.ViewObject.ShapeColor = COL[kind]
        o.ViewObject.Transparency = transp
    except Exception:
        pass
    grp(group).addObject(o)
    if check:
        parts[name] = shape
    return o


def rad(a):
    return math.radians(a)


def wedge(a0, a1, r, z0, h):
    """Kreissektor als Koerper um C (Winkel in Grad, gegen den Uhrzeigersinn)."""
    pts = [V(C[0], C[1], z0)]
    n = max(4, int(abs(a1 - a0) / 5))
    for i in range(n + 1):
        a = rad(a0 + (a1 - a0) * i / n)
        pts.append(V(C[0] + r * math.cos(a), C[1] + r * math.sin(a), z0))
    pts.append(pts[0])
    return Part.Face(Part.makePolygon(pts)).extrude(V(0, 0, h))


# Spacer-Positionen fuer den Ring (Winkel)
SPACER_A = (-40.0, 0.0, 45.0, 90.0, 135.0, 180.0, 220.0)
spacer_holes = [Part.makeCylinder(8, 30, V(C[0] + 400 * math.cos(rad(a)), C[1] + 400 * math.sin(rad(a)), 770)) for a in SPACER_A]

for o in tdoc.Objects:
    if o.TypeId != "Part::Feature" or o.Name == "ESD_Matte":
        continue
    n = doc.addObject("Part::Feature", "T_" + o.Name)
    n.Shape = o.Shape.copy()
    try:
        n.ViewObject.ShapeColor = o.ViewObject.ShapeColor
        n.ViewObject.Transparency = o.ViewObject.Transparency
    except Exception:
        pass
    grp("Tisch").addObject(n)
    table[n.Name] = n.Shape

mx, my, mw, md = MAT
mat = Part.makeBox(mw, md, 2.0, V(mx, my, PLATE_TOP))
for h in spacer_holes:
    mat = mat.cut(h)
add("ESD_Matte_600x900", mat, "esd", "Tisch", check=False)

# ---------------- C-Ring (Azimut) ----------------
ri, ro, rt = RING
a_open0, a_open1 = RING_OPEN
ring = Part.makeCylinder(ro, rt, V(C[0], C[1], RING_Z)).cut(Part.makeCylinder(ri, rt + 2, V(C[0], C[1], RING_Z - 1)))
ring = ring.cut(wedge(a_open0, a_open1, ro + 10, RING_Z - 1, rt + 2))
add("Ring_C_Alu12_r360-440_270Grad", ring, "ring", "Ring")
belt = Part.makeCylinder(ro - 6, 3, V(C[0], C[1], RING_Z + rt)).cut(Part.makeCylinder(ro - 22, 5, V(C[0], C[1], RING_Z + rt - 1)))
belt = belt.cut(wedge(a_open0 - 3, a_open1 + 3, ro + 20, RING_Z, 22))      # flach auf dem Ring, Enden geklemmt
add("Ring_Riemen_AT5_Stahlcord_Omega", belt, "riemen", "Ring")
band = Part.makeCylinder(ri + 16, 1.5, V(C[0], C[1], RING_Z + rt)).cut(Part.makeCylinder(ri + 6, 4, V(C[0], C[1], RING_Z + rt - 1)))
band = band.cut(wedge(a_open0, a_open1, ro, RING_Z, 20))
add("Ring_Magnetband_Wegmessung", band, "band", "Ring", check=False)
for i, a in enumerate(SPACER_A):
    p = V(C[0] + 400 * math.cos(rad(a)), C[1] + 400 * math.sin(rad(a)), PLATE_TOP)
    sl = Part.makeCylinder(7, RING_Z - PLATE_TOP, p).cut(Part.makeCylinder(3.3, RING_Z - PLATE_TOP + 2, p - V(0, 0, 1)))
    add("Ring_Distanzhuelse_%d" % i, sl, "huelse", "Ring")


# ---------------- Bogen, Wagen, Kopf (lokal: x radial in Richtung Azimut, z nach oben, Ursprung im Zielpunkt) ----------------
def to_world(shape, az):
    s = shape.copy()
    s.rotate(V(0, 0, 0), V(0, 0, 1), az)
    s.translate(V(C[0], C[1], ZT))
    return s


def arc_local():
    r0, r1 = R_ARC - ARC_T / 2, R_ARC + ARC_T / 2
    ann = Part.makeCylinder(r1, ARC_W, V(0, -ARC_W / 2, 0), V(0, 1, 0)).cut(
        Part.makeCylinder(r0, ARC_W + 2, V(0, -ARC_W / 2 - 1, 0), V(0, 1, 0)))
    quad = ann.common(Part.makeBox(r1 + 5, ARC_W + 4, r1 + 5, V(0, -ARC_W / 2 - 2, 0)))   # 0 (oben) bis 90 Grad
    z_leg0 = RING_Z + rt + 28 - ZT                                                       # Oberkante Azimutwagen
    leg = Part.makeBox(ARC_T, ARC_W, -z_leg0 + 1, V(r0, -ARC_W / 2, z_leg0))
    return quad.fuse(leg).removeSplitter()


def az_carriage_local():
    z0 = RING_Z - ZT
    top = Part.makeBox(120, 170, 16, V(R_ARC - 60, -85, z0 + rt + 12))
    for sy in (-60, 60):
        for rr in (ri - 14, ro + 14):
            top = top.fuse(Part.makeCylinder(12, 26, V(rr, sy, z0 - 7)))         # Stahl-V-Rollen innen und aussen
    top = top.fuse(Part.makeBox(14, 170, 30, V(ri - 30, -85, z0 - 7))).fuse(Part.makeBox(14, 170, 30, V(ro + 16, -85, z0 - 7)))
    return top


def az_motor_local():
    z0 = RING_Z - ZT + rt + 28                                    # steht auf dem Wagen neben dem Bein
    return Part.makeBox(42.3, 42.3, 48, V(R_ARC - 21.15, 30, z0))


def e_carriage_local(e):
    """Elevationswagen auf dem Bogen, Linearachse nach innen, Kopf. e: Grad gegen die Senkrechte."""
    th = e - 90.0
    car = Part.makeBox(90, ARC_W + 40, 70, V(-45, -ARC_W / 2 - 20, -35))           # x radial, z tangential
    car = car.cut(Part.makeBox(ARC_T + 8, ARC_W + 4, 80, V(-ARC_T / 2 - 4, -ARC_W / 2 - 2, -40)))   # greift um den Bogen
    car = car.fuse(Part.makeBox(42.3, 42.3, 34, V(10, ARC_W / 2 + 20, -21)))        # Motor seitlich
    car.rotate(V(0, 0, 0), V(0, 1, 0), th)
    car.translate(V(R_ARC * math.sin(rad(e)), 0, R_ARC * math.cos(rad(e))))
    return car


def head_local(e, wd):
    th = e - 90.0
    def radial(shape):
        s = shape.copy()
        s.rotate(V(0, 0, 0), V(0, 1, 0), th)
        return s
    back = wd + 95                                                    # Kopf 70 mm lang hinter dem Objektiv
    rail = Part.makeBox(max(R_ARC - 45 - back, 8.0), 12, 20, V(back, -6, 25))
    slider = Part.makeBox(40, 30, 14, V(back - 10, -15, 18))
    head = Part.makeBox(70, 60, 50, V(wd + 25, -30, -25))
    lens = Part.makeCylinder(15, 25, V(wd, 0, 0), V(1, 0, 0))
    ring_l = Part.makeTorus(26, 5, V(wd + 3, 0, 0), V(1, 0, 0))
    imu = Part.makeBox(16, 16, 6, V(wd + 40, -8, 25))
    return {"Linearachse_R_Hub100": radial(rail.fuse(slider)), "Kopf_Kamera_Waermebild_ToF": radial(head),
            "Kopf_Objektiv_Polfilter": radial(lens), "Kopf_Ringlicht_kreuzpolarisiert": radial(ring_l),
            "Kopf_IMU_Schwingungssensor": radial(imu)}


def cone_local(e, wd):
    s = Part.makeCone(10, math.tan(rad(25)) * wd + 10, wd, V(wd, 0, 0), V(-1, 0, 0))
    s.rotate(V(0, 0, 0), V(0, 1, 0), e - 90.0)
    return s


kinds = {"Linearachse_R_Hub100": "alu", "Kopf_Kamera_Waermebild_ToF": "kopf", "Kopf_Objektiv_Polfilter": "motor",
         "Kopf_Ringlicht_kreuzpolarisiert": "licht", "Kopf_IMU_Schwingungssensor": "imu"}

az, el, wd = POSE
add("Bogen_Kastenprofil_r420", to_world(arc_local(), az), "alu", "Bogen")
add("Azimutwagen_Stahl-V-Rollen", to_world(az_carriage_local(), az), "stahl", "Bogen")
add("Azimut_Motor_NEMA17", to_world(az_motor_local(), az), "motor", "Bogen")
arc_belt = Part.makeCylinder(R_ARC + ARC_T / 2 + 3, 16, V(0, -8, 0), V(0, 1, 0)).cut(
    Part.makeCylinder(R_ARC + ARC_T / 2 + 0.5, 18, V(0, -9, 0), V(0, 1, 0)))
arc_belt = arc_belt.common(Part.makeBox(500, 30, 500, V(0, -15, 0)))
add("Bogen_Riemen_AT5_Stahlcord_Omega", to_world(arc_belt, az), "riemen", "Bogen")
add("Elevationswagen_mit_Motor", to_world(e_carriage_local(el), az), "alu", "Kopf")
for k, sh in head_local(el, wd).items():
    add(k, to_world(sh, az), kinds[k], "Kopf")
add("Sichtkegel", to_world(cone_local(el, wd), az), "sicht", "Anzeige", transp=80, check=False)
for i, (ga, ge, gw) in enumerate(GHOSTS):
    for k, sh in head_local(ge, gw).items():
        if k.startswith("Kopf_Kamera"):
            add("Pose_%d_Kopf" % i, to_world(sh, ga), "kopf", "Anzeige", transp=70, check=False)
    add("Pose_%d_Bogen" % i, to_world(arc_local(), ga), "alu", "Anzeige", transp=88, check=False)
    add("Pose_%d_Sicht" % i, to_world(cone_local(ge, gw), ga), "sicht", "Anzeige", transp=90, check=False)

# Objekt auf einem Praesentationsstaender (Objekthalter-Arm hier nicht gezeichnet)
add("Objekt_Platine", Part.makeBox(160, 100, 1.6, V(C[0] - 80, C[1] - 50, ZT - 1.6)), "platine", "Anzeige", check=False)
add("Objekt_Staender", Part.makeCylinder(10, ZT - 1.6 - MAT_TOP, V(C[0], C[1], MAT_TOP)).fuse(
    Part.makeCylinder(40, 6, V(C[0], C[1], MAT_TOP))), "alu", "Anzeige", check=False)
doc.recompute()

# ---------------- Pruefung ----------------
print("=== Sensorbogen ===")
print("Zielpunkt (%.0f, %.0f, %.0f), Pose Azimut %.0f, Elevation %.0f, Abstand %.0f mm" % (C + (ZT,) + POSE))
cam = (C[0] + (wd) * math.sin(rad(el)) * math.cos(rad(az)), C[1] + wd * math.sin(rad(el)) * math.sin(rad(az)),
       ZT + wd * math.cos(rad(el)))
print("Objektiv vorn bei (%.0f, %.0f, %.0f); Bogenscheitel z %.0f (%.0f ueber Matte)" % (cam + (ZT + R_ARC + ARC_T / 2, ZT + R_ARC + ARC_T / 2 - MAT_TOP)))
hits = 0
for an, ash in parts.items():
    for tn, tsh in table.items():
        if ash.BoundBox.intersect(tsh.BoundBox):
            vol = ash.common(tsh).Volume
            if vol > 1.0:
                hits += 1
                print("KOLLISION  %-34s %-28s %8.0f mm3" % (an, tn, vol))
names = list(parts)
for i in range(len(names)):
    for j in range(i + 1, len(names)):
        s1, s2 = parts[names[i]], parts[names[j]]
        if s1.BoundBox.intersect(s2.BoundBox):
            vol = s1.common(s2).Volume
            if vol > 50.0:
                print("intern    %-34s %-28s %8.0f mm3" % (names[i], names[j], vol))
print("Kollisionen mit dem Tisch: %d" % hits)


def wait(sec=1.2):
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
    sel = ("Ring", "Bogen", "Kopf", "Anzeige")
    shot(v.viewIsometric, "sensor_bogen_iso.png")
    shot(v.viewIsometric, "sensor_bogen_nah.png", sel)
    shot(v.viewTop, "sensor_bogen_oben.png", sel)
    shot(v.viewFront, "sensor_bogen_vorn.png", sel)
    v.viewIsometric()
    wait()
    Gui.SendMsgToActiveView("ViewFit")


try:
    save_views()
except Exception as e:
    print("Bilder:", e)
out = os.path.join(REPO, "cad", "frame", DOC_NAME + ".FCStd")
doc.saveAs(out)
print("gespeichert:", out)
