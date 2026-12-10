# -*- coding: utf-8 -*-
"""open-ora MobiRack: gedruckte 19"-Schublade mit Gridfinity-Boden (Entwurf 10.12.2026).

Aufbau je Schublade (n HE):
  - Front: gekaufte 19"-Blindblende n HE (483 breit, Stahl/Alu 2 mm), Griffe nach Wahl; die Wanne wird von hinten
    mit 4 x M4 (Einschmelzmuttern in der Wanne) an die Blende geschraubt.
  - Wanne: gedruckt in 2 Haelften (links/rechts, je ca. 227 x 383 mm -> passt auf den Qidi Max4 390 x 390),
    in der Mitte ueberlappt und mit 3 x M4 verschraubt. Boden = Gridfinity-Raster 10 x 9 Felder (420 x 378),
    Kaesten stecken direkt im Boden. Seitlich je eine Gleitzunge.
  - Laufschiene: gedruckt, je Seite eine (links/rechts gespiegelt), 447 mm lang (liegt diagonal auf dem Bett).
    Vorn steckt ein Zapfen D6 von hinten in das mittlere Loch der vorderen Rackleiste (die Blende deckt es ab),
    hinten zieht eine M6-Schraube von der Rackseite durch die mittlere Leiste in eine Einschmelzmutter.
    Die Gleitzunge der Wanne laeuft in einer Nut der Schiene -> kippt beim Ausziehen nicht.
  - Auszug: Anschlag noch offen (Vorschlag: Haken am hinteren Ende der Gleitzunge, Wanne bleibt mit ca. 90 mm in der Nut).

Ausfuehren in FreeCAD: baut das MobiRack (mobirack.py) neu, ersetzt die Platzhalter-Schubladen und prueft Kollisionen.
STL: cad/stl/mobirack_schublade_<n>he_wanne_links/rechts.stl, mobirack_laufschiene_links.stl.
"""
import os
import FreeCAD as App
import Part

V = App.Vector
REPO = r"C:\dev\open-ora"
STL_DIR = os.path.join(REPO, "cad", "stl")
MR = os.path.join(REPO, "cad", "macros", "mobirack.py")
GF = os.path.join(REPO, "cad", "macros", "gridfinity_setzkasten.py")

_mr = {"__name__": "__main__", "__file__": MR}
exec(compile(open(MR, encoding="utf-8").read(), MR, "exec"), _mr)
_gf = {"__name__": "gridfinity_lib", "__file__": GF}
exec(compile(open(GF, encoding="utf-8").read(), GF, "exec"), _gf)
loft, G = _gf["loft"], _gf["G"]

doc = App.getDocument(_mr["DOC"])
HE, W, P = _mr["HE"], _mr["W"], _mr["P"]
SCHUB, N_HE, Z_HE0, Y_MITTE = _mr["SCHUB"], _mr["N_HE"], _mr["Z_HE0"], _mr["Y_MITTE"]
LEISTE_FL, LEISTE_T, X_LOCH = _mr["LEISTE_FL"], _mr["LEISTE_T"], _mr["X_LOCH"]
XC = W / 2.0

# ---------------- Parameter ----------------
NX, NY = 10, 9                   # Gridfinity-Felder (420 x 378)
WAND, HAUT = 2.4, 1.2            # Wannenwand, Bodenhaut unter dem Raster
GF_H = 4.65                      # Rasterprofil (wie Grundplatte)
Y0 = 0.5                         # Vorderkante Wanne (hinter der Blende)
XI0 = XC - NX * G / 2            # Innenraum links
XA0, XA1 = XI0 - WAND, XC + NX * G / 2 + WAND     # Wanne aussen
YA1 = Y0 + 2 * WAND + NY * G     # Hinterkante Wanne
Z_ZUNGE, ZUNGE_T = 6.0, 4.0      # Gleitzunge ueber Schubladenunterkante
ZUNGE_X = 58.0                   # Gleitzunge reicht links bis x 58 (rechts gespiegelt)
SCH_X0, SCH_X1 = P + LEISTE_T, 64.0          # Laufschiene x 42..64
NUT_X0 = 57.0                                 # Nut x 57..64
SCH_Z0, SCH_Z1 = 1.0, 15.0                    # Schienenkoerper ueber zd
TAB_X1, TAB_Z1, TAB_L = 56.0, 30.0, 12.0      # Lasche vorn/hinten fuer Zapfen bzw. Schraube
LOCH_MITTE = 22.25                            # mittleres Rackloch einer HE ueber HE-Unterkante
SCH_Y0, SCH_Y1 = LEISTE_T + 0.5, Y_MITTE - 0.5
LUFT_OBEN = 10.0                               # Wannenoberkante unter der naechsten HE


def box(x0, y0, z0, x1, y1, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def wanne(n, zd):
    """Ganze Wanne (fuer Pruefung und Volumen); zd = Unterkante der Schublade (HE-Unterkante + 0,4)."""
    H = n * HE - LUFT_OBEN
    zb = zd + 1.0
    s = loft([(zb, XA1 - XA0, YA1 - Y0, 3.0), (zb + H, XA1 - XA0, YA1 - Y0, 3.0)], (XA0 + XA1) / 2, (Y0 + YA1) / 2)
    s = s.cut(box(XI0, Y0 + WAND, zb + HAUT + GF_H, XA1 - WAND, YA1 - WAND, zb + H + 1))
    # Gridfinity-Aufnahmen im Boden (Profil wie die offene Grundplatte, auf der Haut)
    for i in range(NX):
        for j in range(NY):
            cx, cy = XI0 + (i + 0.5) * G, Y0 + WAND + (j + 0.5) * G
            s = s.cut(loft([(zb + HAUT - 0.01, G - 2 * 2.85, G - 2 * 2.85, 1.15),
                            (zb + HAUT + 0.7, G - 2 * 2.15, G - 2 * 2.15, 1.85),
                            (zb + HAUT + 2.5, G - 2 * 2.15, G - 2 * 2.15, 1.85),
                            (zb + HAUT + GF_H + 0.01, G, G, 4.0)], cx, cy))
    # Gleitzungen links/rechts
    for xa, xb in ((ZUNGE_X, XA0 + 1), (XA1 - 1, W - ZUNGE_X)):
        s = s.fuse(box(xa, SCH_Y0 + TAB_L + 1, zd + Z_ZUNGE, xb, YA1 - 3, zd + Z_ZUNGE + ZUNGE_T))
    # Befestigung an der Blende: 4 Bohrungen D5,6 fuer Einschmelzmutter M4 in der Vorderwand
    for xx in (XA0 + 30, XC - 40, XC + 40, XA1 - 30):
        s = s.cut(Part.makeCylinder(2.8, 8.0, V(xx, Y0 - 1, zd + min(H / 2, 20.0)), V(0, 1, 0)))
    return s.removeSplitter()


def teile_wanne(s):
    """In zwei Haelften mit 10-mm-Ueberlappung in der Mitte (Stufenfuge)."""
    links = s.common(box(-100, -50, -1e4, XC + 5, 600, 1e4))
    rechts = s.common(box(XC - 5, -50, -1e4, 1000, 600, 1e4))
    zb = s.BoundBox.ZMin
    stufe = zb + HAUT + 1.0
    links = links.cut(box(XC - 5, -50, zb - 1, XC + 6, 600, stufe))       # links oben, rechts unten in der Fuge
    rechts = rechts.cut(box(XC - 6, -50, stufe, XC + 5, 600, 1e4))
    return links.removeSplitter(), rechts.removeSplitter()


def laufschiene(zd, links=True):
    s = box(SCH_X0, SCH_Y0, zd + SCH_Z0, SCH_X1, SCH_Y1, zd + SCH_Z1)
    s = s.cut(box(NUT_X0, SCH_Y0 + TAB_L, zd + Z_ZUNGE - 1.0, SCH_X1 + 1, SCH_Y1 + 1, zd + Z_ZUNGE + ZUNGE_T + 1.0))
    z_l = zd - 0.4 + LOCH_MITTE
    for y0_, y1_ in ((SCH_Y0, SCH_Y0 + TAB_L), (SCH_Y1 - TAB_L, SCH_Y1)):
        s = s.fuse(box(SCH_X0, y0_, zd + SCH_Z0, TAB_X1, y1_, zd + TAB_Z1))
    xl = X_LOCH[0]
    s = s.fuse(Part.makeCylinder(2.9, SCH_Y0 - 0.2, V(xl, 0.2, z_l), V(0, 1, 0)))          # Zapfen D5,8 vorn
    s = s.cut(Part.makeCylinder(4.0, 9.0, V(xl, SCH_Y1 - 9.0, z_l), V(0, 1, 0)))          # Einschmelzmutter M6 hinten
    s = s.removeSplitter()
    if not links:
        m = App.Matrix(); m.move(V(-XC, 0, 0)); sc = App.Matrix(); sc.scale(-1, 1, 1); b = App.Matrix(); b.move(V(XC, 0, 0))
        s = s.transformGeometry(b.multiply(sc.multiply(m)))
    return s


def blende(n, zd):
    h = n * HE - 0.8
    return box(XC - 241.5, -2.0, zd, XC + 241.5, 0.0, zd + h)


# ---------------- Einbau ins MobiRack ----------------
for o in list(doc.Objects):
    if o.Name.startswith("Schublade_"):
        doc.removeObject(o.Name)
neu = []
zt = Z_HE0 + N_HE * HE
z = zt
stl_n = set()
import Mesh
os.makedirs(STL_DIR, exist_ok=True)
for k, n in enumerate(SCHUB):
    z -= n * HE
    zd = z + 0.4
    w_ = wanne(n, zd)
    wl, wr = teile_wanne(w_)
    for nm, sh, col in (("Wanne_%d_%dHE_links" % (k + 1, n), wl, (0.85, 0.45, 0.1)),
                        ("Wanne_%d_%dHE_rechts" % (k + 1, n), wr, (0.95, 0.55, 0.15)),
                        ("Blende_%d_%dHE" % (k + 1, n), blende(n, zd), (0.08, 0.08, 0.09)),
                        ("Laufschiene_%d_links" % (k + 1), laufschiene(zd, True), (0.3, 0.3, 0.32)),
                        ("Laufschiene_%d_rechts" % (k + 1), laufschiene(zd, False), (0.3, 0.3, 0.32))):
        o = doc.addObject("Part::Feature", nm)
        o.Shape = sh
        try:
            o.ViewObject.ShapeColor = col
        except Exception:
            pass
        neu.append(o)
    if n not in stl_n:
        stl_n.add(n)
        for nm, sh in (("links", wl), ("rechts", wr)):
            c = sh.copy(); bb = c.BoundBox; c.translate(V(-bb.XMin, -bb.YMin, -bb.ZMin))
            Mesh.Mesh(c.tessellate(0.1)).write(os.path.join(STL_DIR, "mobirack_schublade_%dhe_wanne_%s.stl" % (n, nm)))
        print("Schublade %d HE: Wanne aussen %.0f x %.0f x %.0f mm, Haelfte links %.0f x %.0f, Volumen %.0f cm3 (PETG ~%.0f g), "
              "Gridfinity %d x %d, Kaesten bis %d u"
              % (n, XA1 - XA0, YA1 - Y0, n * HE - LUFT_OBEN, wl.BoundBox.XLength, wl.BoundBox.YLength,
                 w_.Volume / 1000, w_.Volume / 1000 * 1.27, NX, NY, int((n * HE - LUFT_OBEN - HAUT - GF_H - 2) // 7)))
ls = laufschiene(Z_HE0 + 0.4)
c = ls.copy(); bb = c.BoundBox; c.translate(V(-bb.XMin, -bb.YMin, -bb.ZMin))
Mesh.Mesh(c.tessellate(0.1)).write(os.path.join(STL_DIR, "mobirack_laufschiene_links.stl"))
print("Laufschiene: %.0f x %.0f x %.0f mm, Volumen %.0f cm3 (PETG ~%.0f g), Diagonale %.0f (Bett 390: %s)"
      % (bb.YLength, bb.XLength, bb.ZLength, ls.Volume / 1000, ls.Volume / 1000 * 1.27,
         (bb.YLength ** 2 + bb.XLength ** 2) ** 0.5, "passt diagonal" if bb.YLength < 540 else "zu lang"))

# ---------------- Pruefung ----------------
alt = [o for o in doc.Objects if o.TypeId == "Part::Feature" and o not in neu and not o.Shape.isNull()
       and not o.Name.startswith(("Deckel", "CM_", "Hybrid", "Kugelecke", "Butterfly", "Griff"))]
kol = []
for o in neu:
    for t in alt + [x for x in neu if x is not o]:
        if o.Name >= t.Name and t in neu:
            continue
        if not o.Shape.BoundBox.intersect(t.Shape.BoundBox):
            continue
        v = o.Shape.common(t.Shape).Volume
        if v > 0.5:
            # Zapfen der Laufschiene steckt planmaessig im Loch der vorderen Rackleiste (Loch nicht modelliert)
            geplant = o.Name.startswith("Laufschiene") and t.Name.startswith("Leiste_vorn") and v < 60
            kol.append((o.Name, t.Name, round(v, 1), "Zapfen im Rackloch (geplant)" if geplant else "KOLLISION"))
echt = [k for k in kol if k[3] == "KOLLISION"]
print("Pruefung: %d neue Teile, Kollisionen: %d, Zapfen im Rackloch: %d" % (len(neu), len(echt), len(kol) - len(echt)))
for k in echt:
    print("   ", k)
doc.recompute()
