# -*- coding: utf-8 -*-
"""open-ora Setzkasten nach Gridfinity (offenes 42-mm-Raster, Zack Freedman).

Erzeugt Grundplatte und Kaesten als FreeCAD-Koerper und STL (cad/stl/gridfinity_*.stl).
Masse nach der Gridfinity-Spezifikation:
  Raster 42 mm, Kasten 0,5 mm kleiner (41,5), Hoeheneinheit 7 mm (u), Fussprofil 0,8 / 1,8 / 2,15 (45 Grad),
  Grundplatte offen ("lite"), Profil 0,7 / 1,8 / 2,15, Eckradius aussen 4 / 3,75.
Kaesten ohne Stapelrand (flach fuer die 1-HE-Schublade): Standard 3 u = 21 mm, mit Grundplatte 25,7 mm.
Stapelrand optional (rand=True, +4,4 mm): Innenprofil = Fussprofil + 0,25 mm Spiel je Seite (20.12.2026;
  die Version vom 14./15.12. hatte 0 Spiel und klemmte beim Probedruck).
Leichtes Einrasten: am Fuss aussen je Seite eine flache Rastrippe (R 0,8, 8 mm lang, z 1,7 im senkrechten
  Abschnitt), die RAST mm in Grundplatte bzw. Stapelrand drueckt. RAST nach dem Probedruck anpassen.
Faecher: nx x ny Raster, fx x fy Faecher; vorn eine schraege Griffmulde, hinten eine Etikettenleiste.
"""
import os
import FreeCAD as App
import Part

V = App.Vector
G, SPIEL, U = 42.0, 0.5, 7.0
WAND, BODEN = 1.2, 1.0
RAND_H, RAND_SPIEL = 4.4, 0.25          # Stapelrand: Hoehe, Spiel je Seite zum Fuss
RAST = 0.05                             # Ueberdeckung der Rastrippe (0 = aus); 1. Probe 20.12.: 0,10 am besten, aber noch zu fest
RIPPEN_SEITEN = "x"                     # "x": nur links/rechts (2 gegenueberliegende Seiten), "xy": alle vier Seiten
RIPPE_R, RIPPE_L, RIPPE_Z = 0.8, 8.0, 1.7
REPO = r"C:\dev\open-ora"
STL_DIR = os.path.join(REPO, "cad", "stl")
DOC = "OpenORA_Gridfinity"


def rrect(w, d, r, z, cx=0.0, cy=0.0):
    """Gerundetes Rechteck als Wire auf Hoehe z, Mitte (cx, cy)."""
    r = max(min(r, w / 2 - 0.01, d / 2 - 0.01), 0.05)
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2
    e = []
    pts = [(x0 + r, y0), (x1 - r, y0), (x1, y0 + r), (x1, y1 - r), (x1 - r, y1), (x0 + r, y1), (x0, y1 - r), (x0, y0 + r)]
    P = [V(p[0], p[1], z) for p in pts]
    e.append(Part.LineSegment(P[0], P[1]).toShape())
    e.append(Part.Arc(P[1], V(x1 - r + r * 0.7071, y0 + r - r * 0.7071, z), P[2]).toShape())
    e.append(Part.LineSegment(P[2], P[3]).toShape())
    e.append(Part.Arc(P[3], V(x1 - r + r * 0.7071, y1 - r + r * 0.7071, z), P[4]).toShape())
    e.append(Part.LineSegment(P[4], P[5]).toShape())
    e.append(Part.Arc(P[5], V(x0 + r - r * 0.7071, y1 - r + r * 0.7071, z), P[6]).toShape())
    e.append(Part.LineSegment(P[6], P[7]).toShape())
    e.append(Part.Arc(P[7], V(x0 + r - r * 0.7071, y0 + r - r * 0.7071, z), P[0]).toShape())
    return Part.Wire(e)


def loft(profile, cx=0.0, cy=0.0):
    """profile: Liste (z, breite, tiefe, radius) von unten nach oben -> Koerper (Ruled Loft)."""
    ws = [rrect(w, d, r, z, cx, cy) for z, w, d, r in profile]
    return Part.makeLoft(ws, True, True)


def fuss(cx, cy):
    """Gridfinity-Fuss eines Rasterfeldes (Kasten), 4,75 hoch."""
    a = G - SPIEL                       # 41,5
    return loft([(0.0, a - 2 * 2.95, a - 2 * 2.95, 0.8),
                 (0.8, a - 2 * 2.15, a - 2 * 2.15, 1.6),
                 (2.6, a - 2 * 2.15, a - 2 * 2.15, 1.6),
                 (4.75, a, a, 3.75)], cx, cy)


def rippen(nx, ny, rast, seiten=None):
    """Rastrippen an den aussen liegenden Fussseiten (liegende Zylinder, ragen 0,25 + rast ueber die Fussflaeche)."""
    seiten = RIPPEN_SEITEN if seiten is None else seiten
    hv = (G - SPIEL) / 2 - 2.15                     # senkrechte Fussflaeche ab Feldmitte (18,6)
    a = hv + RAND_SPIEL + rast - RIPPE_R            # Achsabstand
    out = []
    for i in range(nx):
        for j in range(ny):
            cx, cy = (i + 0.5) * G - nx * G / 2, (j + 0.5) * G - ny * G / 2
            if i == 0:
                out.append(Part.makeCylinder(RIPPE_R, RIPPE_L, V(cx - a, cy - RIPPE_L / 2, RIPPE_Z), V(0, 1, 0)))
            if i == nx - 1:
                out.append(Part.makeCylinder(RIPPE_R, RIPPE_L, V(cx + a, cy - RIPPE_L / 2, RIPPE_Z), V(0, 1, 0)))
            if "y" in seiten and j == 0:
                out.append(Part.makeCylinder(RIPPE_R, RIPPE_L, V(cx - RIPPE_L / 2, cy - a, RIPPE_Z), V(1, 0, 0)))
            if "y" in seiten and j == ny - 1:
                out.append(Part.makeCylinder(RIPPE_R, RIPPE_L, V(cx - RIPPE_L / 2, cy + a, RIPPE_Z), V(1, 0, 0)))
    return out


def stapelrand(nx, ny, H):
    """Ring auf dem Kasten: innen Fuss-Huellprofil + RAND_SPIEL, unten 45-Grad-Stuetze zur Innenwand."""
    W, D = nx * G - SPIEL, ny * G - SPIEL
    c, s = RAND_SPIEL, RAND_SPIEL               # Versatz s nach oben = Spiel auf der 45-Grad-Flaeche -> Kasten sitzt auf H
    ex, ey = (nx - 1) * G, (ny - 1) * G         # Huelle ueber alle Fuesse
    f0, f1, f2 = (G - SPIEL) - 2 * 2.95, (G - SPIEL) - 2 * 2.15, (G - SPIEL)
    d = ((W - 2 * WAND) - (ex + f0 + 2 * c)) / 2
    z0 = H + s - d
    ring = loft([(z0, W, D, 3.75), (H + RAND_H, W, D, 3.75)])
    wz = H + s + 4.75 + 1.0
    w3 = f2 + 2.0                               # oberhalb weiter offen (45 Grad weitergefuehrt)
    werkzeug = loft([(z0 - 0.01, W - 2 * WAND, D - 2 * WAND, 2.55),
                     (H + s, ex + f0 + 2 * c, ey + f0 + 2 * c, 0.8 + c),
                     (H + s + 0.8, ex + f1 + 2 * c, ey + f1 + 2 * c, 1.6 + c),
                     (H + s + 2.6, ex + f1 + 2 * c, ey + f1 + 2 * c, 1.6 + c),
                     (wz, ex + w3 + 2 * c, ey + w3 + 2 * c, 4.75 + c)])
    return ring.cut(werkzeug)


def kasten(nx, ny, u=3, fx=1, fy=1, mulde=True, etikett=True, rand=False, rast=None, seiten=None):
    rast = RAST if rast is None else rast
    W, D = nx * G - SPIEL, ny * G - SPIEL
    H = u * U
    s = None
    for i in range(nx):
        for j in range(ny):
            f = fuss((i + 0.5) * G - nx * G / 2, (j + 0.5) * G - ny * G / 2)
            s = f if s is None else s.fuse(f)
    if rast > 0:
        s = s.fuse(rippen(nx, ny, rast, seiten))
    koerper = loft([(4.75, W, D, 3.75), (H, W, D, 3.75)])
    s = s.fuse(koerper)
    z0 = 4.75 + BODEN
    innen = loft([(z0, W - 2 * WAND, D - 2 * WAND, 2.55), (H + 1, W - 2 * WAND, D - 2 * WAND, 2.55)])
    s = s.cut(innen)
    # Trennwaende
    tw = 1.0
    for k in range(1, fx):
        x = -W / 2 + WAND + k * (W - 2 * WAND) / fx
        s = s.fuse(Part.makeBox(tw, D - 2 * WAND, H - z0 - 0.5, V(x - tw / 2, -D / 2 + WAND, z0)))
    for k in range(1, fy):
        y = -D / 2 + WAND + k * (D - 2 * WAND) / fy
        s = s.fuse(Part.makeBox(W - 2 * WAND, tw, H - z0 - 0.5, V(-W / 2 + WAND, y - tw / 2, z0)))
    # Griffmulde vorn (y-): Keil ueber die ganze Breite, damit Kleinteile herausgleiten
    if mulde:
        m = 10.0
        keil = Part.makePolygon([V(0, -D / 2 + WAND, z0), V(0, -D / 2 + WAND + m, z0), V(0, -D / 2 + WAND, z0 + m), V(0, -D / 2 + WAND, z0)])
        keil = Part.Face(keil).extrude(V(W - 2 * WAND, 0, 0))
        keil.translate(V(-W / 2 + WAND, 0, 0))
        s = s.fuse(keil)
    # Etikettenleiste hinten (y+): 12 mm tief, oben buendig, 45 Grad abgestuetzt
    if etikett:
        t = min(12.0, H - z0)              # bei 2 u sonst unter dem Boden aus dem Fuss heraus
        prof = Part.makePolygon([V(0, D / 2 - WAND, H), V(0, D / 2 - WAND - t, H), V(0, D / 2 - WAND - t, H - 1.2),
                                 V(0, D / 2 - WAND - 1.2, H - t), V(0, D / 2 - WAND, H - t), V(0, D / 2 - WAND, H)])
        le = Part.Face(prof).extrude(V(W - 2 * WAND, 0, 0))
        le.translate(V(-W / 2 + WAND, 0, 0))
        s = s.fuse(le)
    if rand:
        s = s.fuse(stapelrand(nx, ny, H))
    return s.removeSplitter()


def grundplatte(nx, ny):
    W, D = nx * G, ny * G
    s = loft([(0.0, W, D, 4.0), (4.65, W, D, 4.0)])
    for i in range(nx):
        for j in range(ny):
            cx, cy = (i + 0.5) * G - W / 2, (j + 0.5) * G - D / 2
            loch = loft([(-0.01, G - 2 * 2.85, G - 2 * 2.85, 1.15),
                         (0.7, G - 2 * 2.15, G - 2 * 2.15, 1.85),
                         (2.5, G - 2 * 2.15, G - 2 * 2.15, 1.85),
                         (4.66, G, G, 4.0)], cx, cy)
            s = s.cut(loch)
    return s.removeSplitter()


# Satz fuer die Tisch-Kleinteile (Vorschlag): Name, nx, ny, u, Faecher x, y
SATZ = [
    ("kasten_1x1_3u", 1, 1, 3, 1, 1),        # z. B. Schneidhuelsen, Hammermutter M6
    ("kasten_1x2_3u_2fach", 1, 2, 3, 1, 2),  # z. B. M6x12 | M6x40
    ("kasten_2x1_3u_2fach", 2, 1, 3, 2, 1),  # z. B. Nutenstein B-Typ M6 | Rackschrauben
    ("kasten_2x2_3u", 2, 2, 3, 1, 1),        # z. B. M8x16 (200 Stk)
    ("kasten_2x2_3u_4fach", 2, 2, 3, 2, 2),  # gemischt
]
GRUND = [("grundplatte_4x3", 4, 3)]
# Probedruck Rasten: 1x1-Kasten 1 u mit Stapelrand (flach, wenig Material) + 1x1-Grundplattenstueck
# 1. Probe 20.12. (2 u, Rippen 4 Seiten): 0,10 / 0,15 / 0,20 -> alle zu fest. 2. Probe: ohne Rippen (Grundpassung) und 2 Seiten
PROBE_RAST = ((0.00, "x"), (0.05, "x"), (0.10, "x"))

if __name__ == "__main__" or __name__ == "gridfinity":
    if DOC in App.listDocuments():
        App.closeDocument(DOC)
    doc = App.newDocument(DOC)
    import Mesh
    os.makedirs(STL_DIR, exist_ok=True)
    x = 0.0
    for name, nx, ny, u, fx, fy in SATZ:
        sh = kasten(nx, ny, u, fx, fy)
        o = doc.addObject("Part::Feature", name)
        sh.translate(V(x + nx * G / 2, 0, 10))
        o.Shape = sh
        Mesh.Mesh(kasten(nx, ny, u, fx, fy).tessellate(0.05)).write(os.path.join(STL_DIR, "gridfinity_%s.stl" % name))
        print("%-24s %d x %d Raster, %d u = %.0f mm hoch, Volumen %.1f cm3 (PETG ~%.0f g)"
              % (name, nx, ny, u, u * U, sh.Volume / 1000, sh.Volume / 1000 * 1.27))
        x += nx * G + 10
    for name, nx, ny in GRUND:
        sh = grundplatte(nx, ny)
        o = doc.addObject("Part::Feature", name)
        sh.translate(V(nx * G / 2, -ny * G / 2 - 80, 0))
        o.Shape = sh
        Mesh.Mesh(grundplatte(nx, ny).tessellate(0.05)).write(os.path.join(STL_DIR, "gridfinity_%s.stl" % name))
        print("%-24s %d x %d Raster = %.0f x %.0f mm, Volumen %.1f cm3" % (name, nx, ny, nx * G, ny * G, sh.Volume / 1000))
    # Passprobe: 1x1-Kasten in der Grundplatte und gestapelt; Ueberdeckung darf nur aus den Rastrippen kommen
    gp = grundplatte(1, 1)
    k0 = kasten(1, 1, 3, rand=True, rast=0)
    print("Passprobe ohne Rippen: in Grundplatte %.3f mm3, Luft %.2f mm" % (k0.common(gp).Volume, k0.distToShape(gp)[0]))
    oben = k0.copy(); oben.translate(V(0, 0, 3 * U))
    print("Passprobe ohne Rippen: gestapelt %.3f mm3, Luft %.2f mm" % (k0.common(oben).Volume, k0.distToShape(oben)[0]))
    for r, sei in PROBE_RAST:
        k = kasten(1, 1, 1, mulde=False, etikett=False, rand=True, rast=r, seiten=sei)
        name = "gridfinity_probe2_rast_%03d_%s" % (int(round(r * 100)), sei)
        Mesh.Mesh(k.tessellate(0.05)).write(os.path.join(STL_DIR, name + ".stl"))
        o2 = k.copy(); o2.translate(V(0, 0, 1 * U))
        print("%s: Ueberdeckung in Grundplatte %.2f mm3, gestapelt %.2f mm3" % (name, k.common(gp).Volume, k.common(o2).Volume))
    Mesh.Mesh(gp.tessellate(0.05)).write(os.path.join(STL_DIR, "gridfinity_probe_grundplatte_1x1.stl"))
    doc.recompute()
