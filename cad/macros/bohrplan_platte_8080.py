"""open-ora | cad/macros/bohrplan_platte_8080.py
Bohrplan Siebdruckplatte Tisch 8080 v2 (1050 x 1000, Platte 970 x 920), A3 quer, Massstab 1:4.
Lochbild = HOLES_* aus cad/macros/tisch_8080_motedis.py, in Plattenkoordinaten (Tisch minus 40 mm).
Kein FreeCAD-Makro: laeuft mit normalem Python + reportlab (pip install reportlab).
Aufruf: python cad/macros/bohrplan_platte_8080.py [Ausgabe.pdf]  (Standard: docs/build-guide/bohrplan_platte_8080.pdf)"""
from reportlab.lib.pagesizes import A3, landscape
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import sys

import os
_FONTS = {"DV": ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", r"C:\Windows\Fonts\arial.ttf"),
          "DVB": ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", r"C:\Windows\Fonts\arialbd.ttf"),
          "DVM": ("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", r"C:\Windows\Fonts\consola.ttf")}
for _n, _ps in _FONTS.items():
    pdfmetrics.registerFont(TTFont(_n, next(p for p in _ps if os.path.exists(p))))

W, D, INSET, ROW_IN = 1050.0, 1000.0, 40.0, 60.0
PW, PD = W - 2 * INSET, D - 2 * INSET
HX = [round(ROW_IN + k * (W - 2 * ROW_IN) / 6) for k in range(7)]
HSY = (180, 320, 460, 620, 780)
MID_Y = 620
holes = [(x, ROW_IN) for x in HX] + [(x, D - ROW_IN) for x in HX] + [(ROW_IN, y) for y in HSY] + \
        [(W - ROW_IN, y) for y in HSY] + [(x, MID_Y) for x in HX[1:-1]]
holes = sorted({(int(x - INSET), int(y - INSET)) for x, y in holes}, key=lambda p: (p[1], p[0]))
assert len(holes) == 29, len(holes)

out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "docs", "build-guide", "bohrplan_platte_8080.pdf")
c = canvas.Canvas(out, pagesize=landscape(A3))
c.setTitle("open-ora Bohrplan Siebdruckplatte Tisch 8080 v2 (970 x 920)")
c.setAuthor("open-ora")
S = 0.25 * mm                       # 1:4
ox, oy = 35 * mm, 40 * mm           # Ecke vorn links
X = lambda v: ox + v * S
Y = lambda v: oy + v * S

# Nutreihen (getoent) und Platte
c.setFillColor(colors.HexColor("#F7E1CB")); c.setStrokeColor(colors.HexColor("#F7E1CB"))
band = 40.0
for (x0, y0, w, h) in ((0, 0, PW, band), (0, PD - band, PW, band), (0, 0, band, PD), (PW - band, 0, band, PD),
                       (0, MID_Y - INSET - 20, PW, 40)):
    c.rect(X(x0), Y(y0), w * S, h * S, fill=1, stroke=0)
c.setStrokeColor(colors.black); c.setLineWidth(1.2)
c.rect(X(0), Y(0), PW * S, PD * S, fill=0, stroke=1)
c.setFont("DV", 7.5); c.setFillColor(colors.HexColor("#9A5B00"))
c.drawCentredString(X(PW / 2), Y(MID_Y - INSET + 24), "feste Querstrebe 4080 (darunter)")
c.drawCentredString(X(PW / 2), Y(band + 6), "8080 vorn (darunter), dort hängen die Schubladenschienen")

# Bohrungen
c.setFillColor(colors.black)
for (x, y) in holes:
    c.setLineWidth(0.8); c.circle(X(x), Y(y), 6.6 * S * 1.5, fill=0, stroke=1)
    c.circle(X(x), Y(y), 3.3 * S * 1.5, fill=1, stroke=0)

# Bemassung
c.setLineWidth(0.4); c.setStrokeColor(colors.HexColor("#555555")); c.setFont("DV", 7)
xs = sorted({x for x, _ in holes}); ys = sorted({y for _, y in holes})
for x in xs:
    c.line(X(x), Y(0) - 2 * mm, X(x), Y(0) - 12 * mm)
    c.saveState(); c.translate(X(x) + 1 * mm, Y(0) - 14 * mm); c.rotate(90); c.drawRightString(0, 0, str(x)); c.restoreState()
for y in ys:
    c.line(X(0) - 2 * mm, Y(y), X(0) - 12 * mm, Y(y))
    c.drawRightString(X(0) - 13 * mm, Y(y) - 2.5, str(y))
c.line(X(0), Y(0) - 10 * mm, X(PW), Y(0) - 10 * mm)
c.setFont("DVB", 8); c.drawRightString(X(0) - 2 * mm, Y(0) - 6 * mm, "0/0")
c.setFont("DV", 7); c.drawCentredString(X(PW / 2), Y(0) - 24 * mm, "Breite %d mm" % PW)
c.saveState(); c.translate(X(PW) + 6 * mm, Y(PD / 2)); c.rotate(90); c.drawCentredString(0, 0, "Tiefe %d mm" % PD); c.restoreState()
c.setFont("DVB", 11)
c.drawCentredString(X(PW / 2), Y(PD) + 8 * mm, "HINTEN (Rack)")
c.drawCentredString(X(PW / 2), Y(0) - 31 * mm, "VORN (Sitzseite, Schubladen 1 HE unter der Platte)")

# Text rechts
tx, ty = 305 * mm, 275 * mm
lines = [
    ("DVB", "open-ora | Bohrplan Siebdruckplatte"),
    ("DVB", "Tisch 8080 v2, 1050 x 1000 mm (ADR 0010, 0017)"),
    ("DVM", ""),
    ("DVM", "Platte: Siebdruck 18 mm, %d x %d mm," % (PW, PD)),
    ("DVM", "Siebseite oben. Massstab 1:4 auf A3"),
    ("DVM", "(Masse gelten, nicht abgreifen)."),
    ("DVM", "Bezug: Ecke vorn links = 0/0, Masse in mm,"),
    ("DVM", "Lochmitte."),
    ("DVM", ""),
    ("DVM", "29 Bohrungen: Durchgang 6,6 mm,"),
    ("DVM", "Senkung 90 Grad auf 13,2 mm."),
    ("DVM", "Schraube DIN 7991 M6x25 + Nutenstein"),
    ("DVM", "mit Steg I-Typ Nut 8 M6 (S8ISMONM6)."),
    ("DVM", "Kopf bündig oder 0,5 mm tiefer (ESD-Matte)."),
    ("DVM", ""),
    ("DVM", "Lage: Platte 40 mm vom Rahmenrand"),
    ("DVM", "eingerückt. Löcher auf der INNEREN"),
    ("DVM", "Nutreihe des 8080 (60 mm vom Rand) und"),
    ("DVM", "auf der Querstrebe (Nutmitte y = 620 Tisch)."),
    ("DVM", "Teilung vorn/hinten gleichmäßig 155 mm."),
    ("DVM", "Äußere Nutreihe bleibt frei für Anbauten."),
    ("DVM", ""),
    ("DVM", "Toleranz quer zur Nut: +-1 mm (M6 in Nut 8),"),
    ("DVM", "längs zur Nut unkritisch."),
    ("DVM", ""),
    ("DVM", "Vorgehen:"),
    ("DVM", "1. Platte Siebseite oben auflegen, Ecke vorn"),
    ("DVM", "   links festlegen, Diagonalen gleich prüfen"),
    ("DVM", "   (Soll %s mm)." % ("%.1f" % ((PW ** 2 + PD ** 2) ** 0.5)).replace(".", ",")),
    ("DVM", "2. Lochmitten anreißen, ankörnen, 3 mm"),
    ("DVM", "   vorbohren, dann 6,6 mm senkrecht."),
    ("DVM", "3. Senken auf 13,2 mm, Probeschraube setzen."),
    ("DVM", "4. Nutensteine einschwenken, Platte auflegen,"),
    ("DVM", "   erst die 4 Ecken, dann über Kreuz anziehen."),
    ("DVM", "5. Erste Schraube prüfen: darf den Nutgrund"),
    ("DVM", "   nicht berühren, sonst Länge anpassen."),
    ("DVM", ""),
    ("DVM", "Lochliste (x / y, Plattenkoordinaten):"),
]
for i in range(0, len(holes), 3):
    lines.append(("DVM", "   ".join("%2d: %3d / %3d" % (j + 1, holes[j][0], holes[j][1]) for j in range(i, min(i + 3, len(holes))))))
lines += [("DVM", ""), ("DVM", "Erzeugt aus cad/macros/tisch_8080_motedis.py"), ("DVM", "(HOLES_X, HOLES_SIDE_Y, HOLES_MID_X), 07.12.2026")]
for f, t in lines:
    c.setFont(f, 8.6 if f == "DVB" else 7.6); c.setFillColor(colors.black)
    c.drawString(tx, ty, t); ty -= 11.2 if f == "DVB" else 9.6
c.showPage(); c.save()
print(holes)
