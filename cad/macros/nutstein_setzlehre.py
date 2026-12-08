# -*- coding: utf-8 -*-
"""
open-ora: Nutenstein-Setzlehre (OO-WZ-001), 3D-Druck.

Eine Leiste, die auf die Nut 8 (I-Typ, Motedis) gesetzt wird. Eine Zunge in der
Nutöffnung führt sie mittig, Zapfen im Rastermaß greifen von oben in die Gewinde
der Nutensteine und ziehen sie auf Abstand. Danach werden die Bauteile
(Winkel, Adapterplatte, Tischplatte) aufgesetzt, die Lehre vorher abgenommen
oder (bei Winkeln) neben dem Bauteil stehen gelassen.

Weitersetzen: Für lange Reihen (z. B. Tischplatte, 7 Bohrungen im Raster 155)
steckt man den ersten Zapfen in den zuletzt gesetzten Nutenstein und setzt die
nächsten. Der erste Zapfen ist dafür etwas länger (Führungszapfen).

Optional: Anschlag am Profilende (ANSCHLAG_E > 0), Abstand Profilende -> erster
Nutenstein.

Maße der Nut aus Motedis-STEP P40L_N8_I.stp (gemessen 08.12.2026):
  Öffnung 8,0 mm, Lippen 2,0 mm dick (1,5..3,5 unter der Fläche),
  darüber schräge Fase von 11,0 mm (Fläche) auf 8,0 mm (1,5 tief).
Nutensteine S8ISMONM8 / S8ISMONM6: Gewindeloch Ø 6,76 / Ø 5,0 (Kerndurchmesser),
  Flügel oben flach, Lippen-Unterseite bei 4,5 unter der Fläche: angezogen liegt die
  Oberkante des Steins (Steg) 3,7 unter der Fläche (Abgleich im Modell, keine Kollision).

Läuft in FreeCAD (Makro) und schreibt STL nach cad/stl/.
"""
import os
import FreeCAD as App
import Part

# ------------------------------------------------------------------ Parameter
VARIANTEN = [
    # name,                 raster, anzahl zapfen, gewinde, anschlag_e (0 = ohne)
    ("setzlehre_n8_probe_m8", 40.0, 3, "M8", 0.0),   # Probedruck: kurz, prüft Zunge, Zapfen, Raster
    ("setzlehre_n8_r40_m8",   40.0, 7, "M8", 0.0),   # Modulraster, Winkel, Adapterplatten
    ("setzlehre_n8_r40_m6",   40.0, 7, "M6", 0.0),
    ("setzlehre_n8_r155_m6", 155.0, 3, "M6", 0.0),   # Tischplatte (Hammermuttern M6)
]

NUT_OEFFNUNG = 8.0     # Breite der Nutöffnung
FASE_B = 11.0          # Breite der Fase an der Oberfläche
FASE_T = 1.5           # Tiefe der Fase
LIPPE = 2.0            # Dicke der Nutenlippe
SPIEL = 0.25           # Spiel je Seite in der Öffnung (Druck)

KOERPER_B = 24.0       # Breite der Leiste auf der Profilfläche
KOERPER_H = 7.0        # Höhe der Leiste
UEBERSTAND = 14.0      # Leiste über den äußeren Zapfen hinaus
STEIN_OK = 3.7        # Oberkante Nutenstein (Steg) unter der Profilfläche
ZUNGE_T = 3.0        # Zunge endet 0,5 über der Lippen-Unterseite
KERN = {"M8": 6.76, "M6": 5.0}
ZAPFEN_SPIEL = 0.35    # Durchmesser kleiner als Kernloch
ZAPFEN_IN_STEIN = 4.0  # so tief greift der Zapfen ins Gewinde
FUEHRUNG_EXTRA = 2.0   # erster Zapfen länger
SPITZE = 1.2           # Fase an der Zapfenspitze

STL_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "stl") \
    if "__file__" in globals() else r"C:\dev\open-ora\cad\stl"


def zapfen(x, d, laenge):
    """Zapfen nach unten (z negativ) ab z=0, mit Fase an der Spitze."""
    c = Part.makeCylinder(d / 2, laenge - SPITZE, App.Vector(x, 0, -(laenge - SPITZE)))
    k = Part.makeCone(d / 2, d / 2 - SPITZE * 0.8, SPITZE,
                      App.Vector(x, 0, -(laenge - SPITZE)), App.Vector(0, 0, -1))
    return c.fuse(k)


def lehre(raster, n, gewinde, anschlag_e):
    laenge = (n - 1) * raster + 2 * UEBERSTAND
    x0 = -UEBERSTAND
    # Leiste auf der Profilfläche (z = 0 ist die Profiloberfläche)
    k = Part.makeBox(laenge, KOERPER_B, KOERPER_H, App.Vector(x0, -KOERPER_B / 2, 0))
    # Griffmulde oben (leicht), Kanten fasen
    try:
        k = k.makeChamfer(1.0, [e for e in k.Edges if abs(e.BoundBox.ZMin - KOERPER_H) < 1e-6
                               and abs(e.BoundBox.ZMax - KOERPER_H) < 1e-6])
    except Exception:
        pass
    # Zunge in der Fase/Öffnung: oben Fasenbreite, darunter Öffnungsbreite
    # Zunge: gerade, so breit wie die Nutöffnung (die schräge Fase darüber bleibt frei,
    # sie ist am Profil leicht gewölbt; geführt wird nur in der Öffnung)
    b1 = NUT_OEFFNUNG / 2 - SPIEL
    zunge = Part.makeBox(laenge, 2 * b1, ZUNGE_T, App.Vector(x0, -b1, -ZUNGE_T))
    teil = k.fuse(zunge)
    # Zapfen
    d = KERN[gewinde] - ZAPFEN_SPIEL
    lz = STEIN_OK + ZAPFEN_IN_STEIN
    for i in range(n):
        teil = teil.fuse(zapfen(i * raster, d, lz + (FUEHRUNG_EXTRA if i == 0 else 0.0)))
    # Anschlag am Profilende (optional)
    if anschlag_e > 0:
        a = Part.makeBox(5.0, KOERPER_B, KOERPER_H + 12.0,
                         App.Vector(-anschlag_e - 5.0, -KOERPER_B / 2, -12.0))
        brueck = Part.makeBox(anschlag_e - UEBERSTAND + 5.0 if anschlag_e > UEBERSTAND else 0.1,
                              KOERPER_B, KOERPER_H, App.Vector(-anschlag_e - 5.0, -KOERPER_B / 2, 0))
        teil = teil.fuse([a, brueck])
    # Beschriftung vertieft oben
    try:
        txt = "R%g %s" % (raster, gewinde)
        font = os.path.join(App.getResourceDir(), "Mod", "TechDraw", "Resources", "fonts", "osifont-lgpl3fe.ttf")
        if os.path.exists(font):
            w = Part.makeWireString(txt, font, 6.0, 0)
            faces = [Part.Face(Part.Wire(c)) for ch in w for c in ch]
            if faces:
                comp = Part.Compound(faces)
                bb = comp.BoundBox
                # mittig zwischen erstem und zweitem Zapfen
                comp.translate(App.Vector(raster / 2 - bb.XLength / 2 - bb.XMin,
                                          -bb.YLength / 2 - bb.YMin, KOERPER_H - 0.6))
                teil = teil.cut(comp.extrude(App.Vector(0, 0, 1.0)))
    except Exception:
        pass
    return teil.removeSplitter()


def main():
    doc = App.newDocument("Nutstein_Setzlehre")
    import Mesh
    os.makedirs(STL_DIR, exist_ok=True)
    y = 0.0
    out = []
    for name, raster, n, gew, e in VARIANTEN:
        s = lehre(raster, n, gew, e)
        o = doc.addObject("Part::Feature", name)
        o.Shape = s
        o.Placement.Base = App.Vector(0, y, 0)
        y += 40.0
        # zum Drucken auf den Rücken legen (Oberseite nach unten -> Zapfen zeigen nach oben)
        p = s.copy()
        p.rotate(App.Vector(0, 0, 0), App.Vector(1, 0, 0), 180)
        bb = p.BoundBox
        p.translate(App.Vector(-bb.XMin, -bb.YMin, -bb.ZMin))
        m = Mesh.Mesh(p.tessellate(0.05))
        m.write(os.path.join(STL_DIR, name + ".stl"))
        out.append((name, round(s.BoundBox.XLength, 1), round(s.BoundBox.ZLength, 1), round(s.Volume / 1000, 1)))
    doc.recompute()
    try:
        import FreeCADGui as Gui
        Gui.ActiveDocument.ActiveView.viewIsometric()
        Gui.SendMsgToActiveView("ViewFit")
    except Exception:
        pass
    for r in out:
        print("%-24s Länge %6.1f mm  Höhe %5.1f mm  Volumen %5.1f cm3" % r)
    return doc


if __name__ == "__main__" or True:
    main()
