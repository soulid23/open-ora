# -*- coding: utf-8 -*-
"""open-ora MobiRack: Zurrhaken fuer Aufsatz-Cases (OO-MR-010) - ein Teil, ohne Schrauben.

Haengt in beiden freien Nuten des oberen 8080-Rings:
  - Seitennut (z 746): massive Lasche mit Hals durch die Nutoeffnung und einer Lippe, die hinter der
    oberen Nutlippe nach oben greift. Einsetzen: Haken oben nach aussen gekippt, Lippe in die Nut,
    dann nach innen schwenken.
  - obere Aussennut (x 20): waagerechter Steg mit Zunge, die beim Einschwenken gerade so einrastet
    (Zunge 8,0 in Oeffnung 8,2, Rastnasen 0,4 hinter den Nutlippen) -> sichert gegen Zurueckschwenken.
  - Gurtbuegel auf der Profilkante direkt neben dem Case; der Gurt zieht schraeg nach oben zum Haken hin:
    nach oben stuetzt sich der Hals an der Nutoeffnung ab, nach aussen haelt die Lippe hinter der Nutlippe.
Nutmasse Nut 8 (Annahme: Oeffnung 8,2, Lippe 2,3, Innenhoehe 16) -> am Probedruck pruefen.
Druck PETG/PA-CF, liegend (Seitenansicht auf dem Bett), 100 % Fuellung; Last ~1 kN je Haken.
"""
import FreeCAD as App
import Part

DOC = "OpenORA_Zurrhaken"
ZT, PLATTE, W = 766.0, 12.0, 570.0
Z_PL = ZT + PLATTE
X_NUT_O, NUT_OEFF, NUT_LIPPE, NUT_INNEN = 20.0, 8.2, 2.3, 16.0
Z_NUT_S = 746.0

CASE_B, CASE_T, CASE_H, CASE_Y0 = 545.0, 450.0, 200.0, 120.0
HAKEN_Y = (CASE_Y0 + 60.0, CASE_Y0 + CASE_T - 60.0)

B = 34.0            # Breite in Nutrichtung (y); Schlitz innen 28 fuer 25-mm-Gurt
T_STEG = 8.0        # Steg ueber der Profilkante: 4 mm Luft bis Case-Unterseite
T_LASCHE = 12.0     # massive Lasche an der Seitenflaeche
Z_LASCHE0 = 738.0   # Hybridprofil der Seitenwand endet bei z 734,5
BG_X0, BG_X1 = -12.0, 2.0                 # Buegel ueber der Lasche/Profilkante (Case beginnt bei x >= 5)
BG_Z = 802.0                              # Oberkante Buegel; Fenster fuer den Gurthaken z 774..788
BG_WANGE = 4.0
ZUNGE_B, ZUNGE_T = 8.0, 5.0
HALS_H, LIPPE_X, LIPPE_Z1 = 6.0, 3.5, 753.0      # Hals in der Seitennut, Lippe hinter der oberen Nutlippe
RAST = 0.4

if DOC in App.listDocuments():
    App.closeDocument(DOC)
doc = App.newDocument(DOC)


def box(x0, y0, z0, x1, y1, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, App.Vector(x0, y0, z0))


def add(name, shp, col, tr=0):
    o = doc.addObject("Part::Feature", name)
    o.Shape = shp
    if App.GuiUp:
        o.ViewObject.ShapeColor = col
        o.ViewObject.Transparency = tr
    return o


def haken(yc):
    ya, yb = yc - B / 2, yc + B / 2
    steg = box(-T_LASCHE, ya, ZT, X_NUT_O + 8.0, yb, ZT + T_STEG)
    zunge = box(X_NUT_O - ZUNGE_B / 2, yc - B / 2 + 3, ZT - ZUNGE_T, X_NUT_O + ZUNGE_B / 2, yc + B / 2 - 3, ZT)
    lasche = box(-T_LASCHE, ya, Z_LASCHE0, 0.0, yb, ZT + T_STEG)
    # Buegel auf der Aussenkante: Wangen an den y-Enden, runder Quersteg oben, darunter Fenster fuer den Gurthaken
    wl = box(BG_X0, ya, ZT + T_STEG, BG_X1, ya + BG_WANGE, BG_Z)
    wr = box(BG_X0, yb - BG_WANGE, ZT + T_STEG, BG_X1, yb, BG_Z)
    xm = (BG_X0 + BG_X1) / 2
    quer = Part.makeCylinder((BG_X1 - BG_X0) / 2, B, App.Vector(xm, ya, BG_Z - (BG_X1 - BG_X0) / 2), App.Vector(0, 1, 0))
    quer = quer.fuse(box(BG_X0, ya, BG_Z - (BG_X1 - BG_X0) / 2, BG_X1, yb, BG_Z - (BG_X1 - BG_X0) / 4))
    # Hals + Lippe in der Seitennut
    zh0 = Z_NUT_S - HALS_H / 2
    hals = box(0.0, ya + 3, zh0, NUT_LIPPE + 0.2, yb - 3, zh0 + HALS_H)
    lippe = box(NUT_LIPPE + 0.2, ya + 3, zh0, NUT_LIPPE + 0.2 + LIPPE_X, yb - 3, LIPPE_Z1)
    # Rastnasen an der Zunge unterhalb der oberen Nutlippen
    rast = box(X_NUT_O - ZUNGE_B / 2 - RAST, ya + 3, ZT - ZUNGE_T, X_NUT_O + ZUNGE_B / 2 + RAST, yb - 3, ZT - NUT_LIPPE - 0.3)
    h = steg.fuse([zunge, rast, lasche, wl, wr, quer, hals, lippe]).removeSplitter()
    return h


xc0 = (W - CASE_B) / 2
case = box(xc0, CASE_Y0, Z_PL, xc0 + CASE_B, CASE_Y0 + CASE_T, Z_PL + CASE_H)
add("Case_19_3HE_Beispiel", case, (0.15, 0.15, 0.15), 60)

m = App.Matrix()
m.move(App.Vector(-W / 2, 0, 0))
s = App.Matrix()
s.scale(-1, 1, 1)
b = App.Matrix()
b.move(App.Vector(W / 2, 0, 0))
spiegel = b.multiply(s.multiply(m))

hk = []
for i, yc in enumerate(HAKEN_Y):
    h = haken(yc)
    hk.append(add("Zurrhaken_links%d" % (i + 1), h, (0.9, 0.45, 0.1)))
    hk.append(add("Zurrhaken_rechts%d" % (i + 1), h.transformGeometry(spiegel), (0.9, 0.45, 0.1)))


# Nut-Hohlraum (Annahme) fuer die Pruefung, dass der Kopf hineinpasst
nut = box(X_NUT_O - NUT_INNEN / 2, 0, ZT - 12.0, X_NUT_O + NUT_INNEN / 2, 700, ZT - NUT_LIPPE).fuse(
    box(X_NUT_O - NUT_OEFF / 2, 0, ZT - NUT_LIPPE - 0.01, X_NUT_O + NUT_OEFF / 2, 700, ZT + 0.01))

konflikte = []
if "OpenORA_MobiRack" in App.listDocuments():
    mr = App.getDocument("OpenORA_MobiRack")
    ctx = []
    for nm in ("Rahmen", "Siebdruck", "Caseprofile"):
        o = mr.getObject(nm)
        if o is None:
            continue
        sh = o.Shape
        if nm == "Caseprofile":
            sh = sh.common(box(-100, -100, 0, W + 100, 800, 727.0))   # Deckel ist ab
        if nm == "Rahmen":
            sh = sh.cut(nut).cut(nut.transformGeometry(spiegel))
            # Seitennut (Annahme: Oeffnung 8,2, Innenhoehe 16, Tiefe 12) ausnehmen
            sn = box(-1, 0, Z_NUT_S - NUT_OEFF / 2, NUT_LIPPE + 0.01, 700, Z_NUT_S + NUT_OEFF / 2).fuse(
                box(NUT_LIPPE, 0, Z_NUT_S - NUT_INNEN / 2, 12.0, 700, Z_NUT_S + NUT_INNEN / 2))
            sh = sh.cut(sn).cut(sn.transformGeometry(spiegel))
        ctx.append((nm, sh))
        add("MR_" + nm, sh, (0.55, 0.45, 0.3) if nm == "Siebdruck" else (0.7, 0.7, 0.72), 50)
    for o in hk:
        for nm, sh in ctx:
            if o.Shape.BoundBox.intersect(sh.BoundBox):
                v = o.Shape.common(sh).Volume
                if v > 0.5:
                    konflikte.append((o.Name, nm, round(v, 1)))
        v = o.Shape.common(case).Volume
        if v > 0.5:
            konflikte.append((o.Name, "Case", round(v, 1)))
print("Kollisionen:", konflikte if konflikte else 0)
print("Luft Steg/Case-Unterseite: %.1f mm" % (Z_PL - ZT - T_STEG))
print("Volumen je Haken %.1f cm3 (PETG ~%.0f g, Alu ~%.0f g)" % (hk[0].Shape.Volume / 1000,
      hk[0].Shape.Volume / 1000 * 1.27, hk[0].Shape.Volume / 1000 * 2.7))
doc.recompute()
if App.GuiUp:
    import FreeCADGui as Gui
    Gui.ActiveDocument.ActiveView.viewIsometric()
    Gui.SendMsgToActiveView("ViewFit")
