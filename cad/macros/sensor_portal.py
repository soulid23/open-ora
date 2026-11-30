# open-ora | cad/macros/sensor_portal.py | v1 (2026-11-30, Vorschlag)
# Licht- und Sensorportal auf dem Analysetisch (Tisch 8080 mit vorhandener Platte).
#   Portal: 4 Stuetzen 8080 aussen an den Ecken des Tischrahmens, Rahmen oben 4040, LED-Panel oben
#   Y: zwei Seitentraeger 4080 mit Linearfuehrung MGN15, Bruecke 4080 liegend (Antrieb: Stahlcord, beidseitig)
#   X: Linearfuehrung an der Vorderseite der Bruecke, Wagenplatte
#   Z: Pinole 4080 senkrecht, selbsthemmende Spindel
#   RCM-Kopf: Azimut (Drehteller unter der Pinole) + Viertelbogen r 340 bis 75 Grad; die Kamera zeigt immer
#             auf den Drehpunkt (Remote Center of Motion), Objektiv 200 mm vor dem Drehpunkt
#   Kopf: Kamera 12 mm (Detail) + Kamera 6 mm (Uebersicht), Ringlicht kreuzpolarisiert, Waermebild, IMU
#   Objekt: ATX-Mainboard 305 x 244 auf einem Traeger mit Passmarken-Rahmen (ChArUco), drei Referenzkugeln am Tisch
# Rechnung: cad/analysis/bewegung_praezision.py. Konzeptmodell, keine Fertigungsmasse.
# Start in FreeCAD: exec(open(r"C:\dev\open-ora\cad\macros\sensor_portal.py", encoding="utf-8").read())

import math
import os
import FreeCAD as App
import Part
from FreeCAD import Vector as V

REPO = r"C:\dev\open-ora"
TABLE_DOC = "OpenORA_Tisch8080"
DOC_NAME = "OpenORA_Sensorportal"

PLATE_TOP, MAT_TOP = 778.0, 780.0
ZB = MAT_TOP + 100.0                 # Oberseite Board
BOARD = (305.0, 244.0)
B0 = (500.0 - BOARD[0] / 2, 500.0 - BOARD[1] / 2)    # Board-Ecke vorn links
R_RCM = 340.0                        # Bogen (Mitte) um den Drehpunkt
LENS = 200.0                         # Objektiv vorn bis Drehpunkt
TILT_MAX = 75.0
RAM_L = 280.0
Z_SIDE = (1490.0, 1570.0)            # Seitentraeger 4080 hochkant
Z_BRIDGE = (1600.0, 1640.0)          # Bruecke 4080 liegend
Z_TOPFRAME = (1720.0, 1760.0)
# Pose: Ziel auf dem Board (Board-Koordinaten mm, Hoehe ueber dem Board), Neigung, Azimut
POSE = ((175.0, 150.0, 20.0), 45.0, 150.0)
GHOSTS = [((110.0, 170.0, 7.0), 0.0, 0.0), ((75.0, 60.0, 12.0), 70.0, 30.0)]

COL = {"alu": (0.80, 0.81, 0.83), "profil": (0.72, 0.74, 0.78), "motor": (0.20, 0.20, 0.22),
       "kopf": (0.78, 0.42, 0.18), "esd": (0.20, 0.45, 0.75), "platine": (0.10, 0.42, 0.20),
       "sicht": (1.0, 0.85, 0.2), "imu": (0.9, 0.1, 0.1), "licht": (1.0, 1.0, 0.85), "panel": (0.97, 0.97, 0.92),
       "schwarz": (0.08, 0.08, 0.08), "weiss": (0.96, 0.96, 0.96), "stahl": (0.62, 0.63, 0.66),
       "kuehler": (0.30, 0.30, 0.34), "ram": (0.15, 0.30, 0.15), "slot": (0.10, 0.10, 0.12)}

if TABLE_DOC not in App.listDocuments():
    exec(open(os.path.join(REPO, "cad", "macros", "tisch_8080.py"), encoding="utf-8").read(), {"__name__": "tisch_8080"})
tdoc = App.getDocument(TABLE_DOC)
if DOC_NAME in App.listDocuments():
    App.closeDocument(DOC_NAME)
doc = App.newDocument(DOC_NAME)
groups, parts, table, board_parts = {}, {}, {}, {}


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
    if check == "board":
        board_parts[name] = shape
    elif check:
        parts[name] = shape
    return o


def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def rad(a):
    return math.radians(a)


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
add("ESD_Matte_600x900", box(50, 950, 200, 800, PLATE_TOP, MAT_TOP), "esd", "Tisch", check=False)

# ---------------- Koordinatensystem: Referenzkugeln am Tisch ----------------
for i, (x, y) in enumerate(((70.0, 70.0), (930.0, 70.0), (930.0, 930.0))):
    add("Referenzkugel_%d_d20" % i, Part.makeCylinder(5, 30, V(x, y, PLATE_TOP)).fuse(
        Part.makeSphere(10, V(x, y, PLATE_TOP + 40))), "stahl", "Koordinatensystem", check="board")

# ---------------- Traeger mit Passmarken-Rahmen und ATX-Board ----------------
cx0, cx1, cy0, cy1 = B0[0] - 50, B0[0] + BOARD[0] + 50, B0[1] - 50, B0[1] + BOARD[1] + 50
add("Traeger_Platte_Alu8", box(cx0, cx1, cy0, cy1, ZB - 18, ZB - 10), "alu", "Objekt", check="board")
for i, (x, y) in enumerate(((cx0 + 20, cy0 + 20), (cx1 - 20, cy0 + 20), (cx0 + 20, cy1 - 20), (cx1 - 20, cy1 - 20))):
    add("Traeger_Fuss_%d" % i, Part.makeCylinder(12, ZB - 18 - MAT_TOP, V(x, y, MAT_TOP)), "alu", "Objekt", check="board")
# ChArUco-Rahmen: Felder 25 mm im Rand des Traegers, abwechselnd schwarz/weiss
sq = 25.0
blk, wht = [], []
nx, ny = int((cx1 - cx0) // sq), int((cy1 - cy0) // sq)
for i in range(nx):
    for j in range(ny):
        if 0 < i < nx - 1 and 0 < j < ny - 1:
            continue
        b = box(cx0 + i * sq, cx0 + (i + 1) * sq, cy0 + j * sq, cy0 + (j + 1) * sq, ZB - 10, ZB - 9.6)
        (blk if (i + j) % 2 == 0 else wht).append(b)
add("Passmarken_ChArUco_schwarz", Part.makeCompound(blk), "schwarz", "Koordinatensystem", check=False)
add("Passmarken_ChArUco_weiss", Part.makeCompound(wht), "weiss", "Koordinatensystem", check=False)
# ATX-Stuetzstifte (Lage naeherungsweise, nach ATX-Spezifikation pruefen) und Board
holes = ((6, 10), (6, 165), (6, 234), (160, 10), (160, 165), (160, 234), (280, 10), (280, 165), (280, 234))
for i, (hx, hy) in enumerate(holes):
    add("ATX_Stuetzstift_%d" % i, Part.makeCylinder(3.5, 8.4, V(B0[0] + hx, B0[1] + hy, ZB - 10)), "stahl", "Objekt", check="board")


def bb(x0, x1, y0, y1, h):
    return box(B0[0] + x0, B0[0] + x1, B0[1] + y0, B0[1] + y1, ZB, ZB + h)


add("ATX_Board_305x244", box(B0[0], B0[0] + BOARD[0], B0[1], B0[1] + BOARD[1], ZB - 1.6, ZB), "platine", "Objekt", check="board")
add("ATX_CPU_Sockel", bb(80, 140, 140, 200, 7), "stahl", "Objekt", check="board")
add("ATX_Kuehler_Spannungswandler", bb(20, 70, 140, 215, 35).fuse(bb(80, 170, 215, 240, 35)), "kuehler", "Objekt", check="board")
add("ATX_RAM_4x", Part.makeCompound([bb(185 + 10 * k, 191 + 10 * k, 60, 195, 32) for k in range(4)]), "ram", "Objekt", check="board")
add("ATX_PCIe_Steckplaetze", Part.makeCompound([bb(20, 109, y, y + 8, 11) for y in (40, 80, 110)]), "slot", "Objekt", check="board")
add("ATX_Chipsatz_Kuehler", bb(200, 240, 30, 70, 10), "kuehler", "Objekt", check="board")
add("ATX_IO_Anschluesse", bb(5, 160, 228, 250, 40), "slot", "Objekt", check="board")
add("ATX_24pol_Stecker", bb(285, 300, 120, 170, 15), "slot", "Objekt", check="board")

# ---------------- Portal ----------------
for i, (x0, y0) in enumerate(((-80.0, 0.0), (-80.0, 920.0), (1000.0, 0.0), (1000.0, 920.0))):
    add("Portal_Stuetze_8080_%d" % i, box(x0, x0 + 80, y0, y0 + 80, 680.0, Z_TOPFRAME[0]), "profil", "Portal")
z0, z1 = Z_TOPFRAME
add("Portal_Rahmen_oben_4040", box(-80, 1080, 0, 40, z0, z1).fuse(box(-80, 1080, 960, 1000, z0, z1)).fuse(
    box(-80, -40, 40, 960, z0, z1)).fuse(box(1040, 1080, 40, 960, z0, z1)).fuse(
    box(-40, 1040, 150, 190, z0, z1)).fuse(box(-40, 1040, 810, 850, z0, z1)), "profil", "Portal")
add("Portal_LED_Panel_700", box(150, 850, 150, 850, 1702.0, 1717.0), "panel", "Portal")
for i, x0 in enumerate((0.0, 960.0)):
    add("Y_Seitentraeger_4080_%d" % i, box(x0, x0 + 40, 0, 1000, Z_SIDE[0], Z_SIDE[1]), "profil", "Portal")
    add("Y_Schiene_MGN15_%d" % i, box(x0 + 12.5, x0 + 27.5, 0, 1000, Z_SIDE[1], Z_SIDE[1] + 12), "stahl", "Portal")


def portal_moving(P, tag=""):
    """Bruecke, X-Wagen, Pinole fuer einen Drehpunkt P (x, y, z)."""
    yb = P[1] + 107.0
    zA = P[2] + R_RCM + 15 + 20 + 40              # Oberkante Azimut-Drehteller
    out = {}
    out["Bruecke_4080"] = box(0, 1000, yb - 40, yb + 40, Z_BRIDGE[0], Z_BRIDGE[1])
    out["Y_Wagen"] = Part.makeCompound([box(x - 17, x + 17, yb - 30, yb + 30, Z_SIDE[1] + 12, Z_BRIDGE[0]) for x in (20.0, 980.0)])
    out["X_Schiene_MGN15"] = box(40, 960, yb - 55, yb - 40, Z_BRIDGE[0] + 5, Z_BRIDGE[0] + 20)
    out["X_Wagenplatte"] = box(P[0] - 60, P[0] + 60, yb - 67, yb - 55, Z_SIDE[0], Z_BRIDGE[1])
    out["Z_Pinole_4080"] = box(P[0] - 20, P[0] + 20, yb - 147, yb - 67, zA, zA + RAM_L)
    out["Z_Motor_NEMA17"] = box(P[0] + 25, P[0] + 67, yb - 110, yb - 68, Z_SIDE[0] + 50, Z_SIDE[0] + 98)
    out["Y_Motoren_NEMA17"] = Part.makeCompound([box(x - 21, x + 21, yb + 45, yb + 87, Z_BRIDGE[0], Z_BRIDGE[0] + 48) for x in (60.0, 940.0)])
    out["X_Motor_NEMA17"] = box(P[0] + 62, P[0] + 104, yb - 67, yb - 25, Z_BRIDGE[1] + 2, Z_BRIDGE[1] + 50)
    return out, zA


# ---------------- RCM-Kopf (lokal: x radial in Blickrichtung zurueck, z oben, Ursprung im Drehpunkt) ----------------
def head_local(e):
    r0, r1 = R_RCM - 15, R_RCM + 15
    ann = Part.makeCylinder(r1, 30, V(0, -15, 0), V(0, 1, 0)).cut(Part.makeCylinder(r0, 32, V(0, -16, 0), V(0, 1, 0)))
    wedge = Part.Face(Part.makePolygon([V(0, -20, 0), V(0, -20, 500), V(500 * math.sin(rad(TILT_MAX + 3)), -20, 500 * math.cos(rad(TILT_MAX + 3))), V(0, -20, 0)])).extrude(V(0, 40, 0))
    arc = ann.common(wedge)
    post = box(-15, 15, -15, 15, r1, r1 + 20)
    azi = Part.makeCylinder(45, 40, V(0, 0, r1 + 20))
    azm = box(50, 92, -21, 21, r1 + 20, r1 + 60)
    th = e - 90.0
    def rot(s):
        s = s.copy()
        s.rotate(V(0, 0, 0), V(0, 1, 0), th)
        return s
    car = box(-40, 40, -35, 35, -30, 30).cut(box(-19, 19, -17, 17, -40, 40))
    car = car.fuse(box(5, 47, 35, 77, -21, 21))
    car.rotate(V(0, 0, 0), V(0, 1, 0), th)
    car.translate(V(R_RCM * math.sin(rad(e)), 0, R_RCM * math.cos(rad(e))))
    head = box(LENS + 25, LENS + 95, -32, 32, -27, 27)
    bracket = box(LENS + 95, R_RCM - 40, -12, 12, -10, 10)
    lens = Part.makeCylinder(15, 25, V(LENS, -10, 0), V(1, 0, 0))
    wide = Part.makeCylinder(8, 15, V(LENS + 10, 19, 6), V(1, 0, 0))
    therm = Part.makeCylinder(7, 12, V(LENS + 13, 19, -14), V(1, 0, 0))
    ring_l = Part.makeTorus(28, 4, V(LENS + 3, -10, 0), V(1, 0, 0))
    imu = box(LENS + 50, LENS + 66, -8, 8, 27, 33)
    cone = Part.makeCone(10, math.tan(rad(22)) * LENS + 10, LENS, V(LENS, -10, 0), V(-1, 0, 0))
    return {"RCM_Bogen_r340_bis75": arc, "RCM_Steg": post, "Azimut_Drehteller": azi, "Azimut_Motor": azm,
            "Elevationswagen_mit_Motor": car, "Kopf_Halter": rot(bracket), "Kopf_Gehaeuse": rot(head),
            "Kopf_Kamera_12mm_Polfilter": rot(lens), "Kopf_Kamera_6mm_Uebersicht": rot(wide),
            "Kopf_Waermebild": rot(therm), "Kopf_Ringlicht_kreuzpolarisiert": rot(ring_l),
            "Kopf_IMU_Schwingungssensor": rot(imu), "Sichtkegel": rot(cone)}


KIND = {"RCM_Bogen_r340_bis75": "alu", "RCM_Steg": "alu", "Azimut_Drehteller": "stahl", "Azimut_Motor": "motor",
        "Elevationswagen_mit_Motor": "alu", "Kopf_Halter": "alu", "Kopf_Gehaeuse": "kopf",
        "Kopf_Kamera_12mm_Polfilter": "motor", "Kopf_Kamera_6mm_Uebersicht": "motor", "Kopf_Waermebild": "motor",
        "Kopf_Ringlicht_kreuzpolarisiert": "licht", "Kopf_IMU_Schwingungssensor": "imu", "Sichtkegel": "sicht"}


def world(shape, P, az):
    s = shape.copy()
    s.rotate(V(0, 0, 0), V(0, 0, 1), az)
    s.translate(V(*P))
    return s


def target(bpt):
    return (B0[0] + bpt[0], B0[1] + bpt[1], ZB + bpt[2])


P, el, az = target(POSE[0]), POSE[1], POSE[2]
mov, zA = portal_moving(P)
for k, s in mov.items():
    add(k, s, "motor" if "Motor" in k else ("stahl" if ("Schiene" in k or "Wagen" in k and "platte" not in k) else "profil"), "Portal_beweglich")
for k, s in head_local(el).items():
    if k == "Sichtkegel":
        add(k, world(s, P, az), "sicht", "Anzeige", transp=80, check=False)
    else:
        add(k, world(s, P, az), KIND[k], "Kopf")
for i, (bpt, ge, ga) in enumerate(GHOSTS):
    G = target(bpt)
    hl = head_local(ge)
    add("Pose_%d_Kopf" % i, world(hl["Kopf_Gehaeuse"], G, ga), "kopf", "Anzeige", transp=70, check=False)
    add("Pose_%d_Bogen" % i, world(hl["RCM_Bogen_r340_bis75"], G, ga), "alu", "Anzeige", transp=85, check=False)
    add("Pose_%d_Sicht" % i, world(hl["Sichtkegel"], G, ga), "sicht", "Anzeige", transp=88, check=False)
    for k in ("RCM_Bogen_r340_bis75", "Elevationswagen_mit_Motor", "Kopf_Gehaeuse", "Kopf_Kamera_12mm_Polfilter"):
        gs = world(hl[k], G, ga)
        for tn, tsh in board_parts.items():
            if gs.BoundBox.intersect(tsh.BoundBox) and gs.common(tsh).Volume > 1.0:
                print("KOLLISION Pose %d  %-28s %s" % (i, k, tn))
doc.recompute()

# ---------------- Pruefung ----------------
print("=== Sensorportal ===")
print("Ziel/Drehpunkt (%.0f, %.0f, %.0f), Neigung %.0f, Azimut %.0f; Azimut-Drehteller oben z %.0f, Pinole bis z %.0f"
      % (P + (el, az, zA, zA + RAM_L)))
hits = 0
for an, ash in parts.items():
    for others, label in ((table, "Tisch"), (board_parts, "Objekt")):
        for tn, tsh in others.items():
            if ash.BoundBox.intersect(tsh.BoundBox):
                vol = ash.common(tsh).Volume
                if vol > 1.0:
                    hits += 1
                    print("KOLLISION  %-30s %-30s %8.0f mm3" % (an, tn, vol))
print("Kollisionen mit Tisch und Objekt: %d" % hits)
names = list(parts)
for i in range(len(names)):
    for j in range(i + 1, len(names)):
        s1, s2 = parts[names[i]], parts[names[j]]
        if s1.BoundBox.intersect(s2.BoundBox):
            vol = s1.common(s2).Volume
            if vol > 50.0:
                print("intern    %-30s %-30s %8.0f mm3" % (names[i], names[j], vol))
pz = [s.BoundBox.ZMax for k, s in parts.items() if k.startswith("Z_Pinole")]
print("Abstand Pinole oben bis LED-Panel: %.0f mm" % (1702.0 - max(pz)))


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
    def shot(view_fn, fname, select=None, hide=()):
        for g in hide:
            for o in groups[g].Group:
                o.ViewObject.Visibility = False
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
        for g in hide:
            for o in groups[g].Group:
                o.ViewObject.Visibility = True
    near = ("Kopf", "Objekt", "Anzeige", "Koordinatensystem")
    shot(v.viewIsometric, "sensor_portal_iso.png")
    shot(v.viewIsometric, "sensor_portal_nah.png", near, hide=("Portal",))
    shot(v.viewFront, "sensor_portal_vorn.png")
    shot(v.viewTop, "sensor_portal_oben.png", hide=("Portal",))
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
