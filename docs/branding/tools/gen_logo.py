"""open-ora | docs/branding/tools/gen_logo.py
Erzeugt das Logo „open-ora.de“ als reine Vektorpfade (Space Grotesk SemiBold in Umrissen):
beide o identisch (Buchstabe der Schrift), Bauteil-Punkt (Kupfer) nur im o von „ora“, „.de“ in Grau.
Ausgabe in docs/branding/: Logo-SVGs, Icons, logo_geometry.json (fuer gen_forex.py / FreeCAD).
Aufruf: python docs/branding/tools/gen_logo.py   (braucht fontTools)
"""
import json, os
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, ".."))
SB = TTFont(os.path.join(OUT, "fonts", "SpaceGrotesk-SemiBold.ttf"))
UPM = 1000.0
GS = SB.getGlyphSet(); CMAP = SB.getBestCmap()
INK, LIGHT, ACC, GREY, GREY2 = "#16181B", "#F4F2EE", "#E8743B", "#5B5E63", "#C9C6C0"
LS = -0.03          # Laufweite (em)
DOT_R = 0.065       # Radius Bauteil-Punkt (em)

def gname(ch): return CMAP[ord(ch)]
def adv(ch): return SB["hmtx"][gname(ch)][0] / UPM

def kern_pairs():
    pairs, classes = {}, []
    gpos = SB["GPOS"].table
    for fr in gpos.FeatureList.FeatureRecord:
        if fr.FeatureTag != "kern": continue
        for idx in fr.Feature.LookupListIndex:
            lk = gpos.LookupList.Lookup[idx]
            for st in lk.SubTable:
                if lk.LookupType == 9: st = st.ExtSubTable
                if not hasattr(st, "Format") or not hasattr(st, "Coverage"): continue
                if st.Format == 1 and hasattr(st, "PairSet"):
                    for i, g1 in enumerate(st.Coverage.glyphs):
                        for r in st.PairSet[i].PairValueRecord:
                            v = getattr(r.Value1, "XAdvance", 0) if r.Value1 else 0
                            pairs.setdefault((g1, r.SecondGlyph), v or 0)
                elif st.Format == 2 and hasattr(st, "Class1Record"):
                    classes.append(st)
    return pairs, classes
KP = kern_pairs()
def kern(g1, g2):
    if (g1, g2) in KP[0]: return KP[0][(g1, g2)] / UPM
    for st in KP[1]:
        if g1 not in st.Coverage.glyphs: continue
        rec = st.Class1Record[st.ClassDef1.classDefs.get(g1, 0)].Class2Record[st.ClassDef2.classDefs.get(g2, 0)]
        v = getattr(rec.Value1, "XAdvance", 0) if rec.Value1 else 0
        if v: return v / UPM
    return 0.0

# o-Mitte (Punkt) aus dem Glyphen
bp = BoundsPen(GS); GS[gname("o")].draw(bp)
O_CX, O_CY = (bp.bounds[0] + bp.bounds[2]) / 2 / UPM, (bp.bounds[1] + bp.bounds[3]) / 2 / UPM

# Satz: "open-ora.de", Farben je Zeichen
TEXT = "open-ora.de"
COLS = ["ink"] * 8 + ["tag"] * 3
items, x, prev = [], 0.0, None
for i, (ch, col) in enumerate(zip(TEXT, COLS)):
    g = gname(ch)
    if prev: x += kern(prev, g)
    items.append(dict(ch=ch, x=x, color=col))
    if i == 5:  # o von "ora"
        DOT = (x + O_CX, O_CY)
    x += adv(ch) + LS
    prev = g

class FlatPen(BasePen):
    def __init__(self, gs, xf, n=10):
        super().__init__(gs); self.xf, self.n, self.loops, self.cur = xf, n, [], None
    def _moveTo(self, p): self.cur = [self.xf(p)]; self.last = p
    def _lineTo(self, p): self.cur.append(self.xf(p)); self.last = p
    def _curveToOne(self, a, b, c):
        p0 = self.last
        for i in range(1, self.n + 1):
            t = i / self.n; m = 1 - t
            self.cur.append(self.xf((m**3*p0[0] + 3*m*m*t*a[0] + 3*m*t*t*b[0] + t**3*c[0],
                                     m**3*p0[1] + 3*m*m*t*a[1] + 3*m*t*t*b[1] + t**3*c[1])))
        self.last = c
    def _closePath(self):
        if self.cur and len(self.cur) > 2:
            if self.cur[0] == self.cur[-1]: self.cur.pop()
            self.loops.append(self.cur)
        self.cur = None
    _endPath = _closePath

def loops_of(it):
    pen = FlatPen(GS, lambda p: (it["x"] + p[0] / UPM, p[1] / UPM))
    GS[gname(it["ch"])].draw(pen)
    return pen.loops

import math
def dot_loop(cx, cy, r, n=64):
    return [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)]

faces = [{"color": it["color"], "loops": loops_of(it)} for it in items]
faces.append({"color": "accent", "loops": [dot_loop(DOT[0], DOT[1], DOT_R)]})
pts = [p for f in faces for l in f["loops"] for p in l]
BB = (min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts))
rnd = lambda l: [[round(a, 5), round(b, 5)] for a, b in l]
json.dump({"text": TEXT, "units": "em, Grundlinie y=0, y nach oben", "bbox": BB, "dot": [DOT[0], DOT[1], DOT_R],
           "faces": [{"color": f["color"], "loops": [rnd(l) for l in f["loops"]]} for f in faces]},
          open(os.path.join(OUT, "logo_geometry.json"), "w"))

def path_d(ch, ox, oy, S):
    pen = SVGPathPen(GS)
    GS[gname(ch)].draw(TransformPen(pen, (S / UPM, 0, 0, -S / UPM, ox, oy)))
    return pen.getCommands()

def logo_svg(name, ink, tag, bg=None, pad=0.14):
    S = 100.0
    x0, y0, x1, y1 = BB
    w, h = (x1 - x0 + 2 * pad) * S, (y1 - y0 + 2 * pad) * S
    X = lambda ex: (ex - x0 + pad) * S
    Y = lambda ey: (y1 - ey + pad) * S
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.1f} {h:.1f}" width="{w:.0f}" height="{h:.0f}" role="img" aria-label="open-ora.de">']
    if bg: out.append(f'<rect width="100%" height="100%" fill="{bg}"/>')
    for col, fill in (("ink", ink), ("tag", tag)):
        d = " ".join(path_d(it["ch"], X(it["x"]), Y(0), S) for it in items if it["color"] == col)
        out.append(f'<path fill="{fill}" d="{d}"/>')
    out.append(f'<circle cx="{X(DOT[0]):.2f}" cy="{Y(DOT[1]):.2f}" r="{DOT_R * S:.2f}" fill="{ACC}"/>')
    out.append("</svg>")
    open(os.path.join(OUT, name), "w", encoding="utf-8").write("\n".join(out))

def icon_svg(name, bg, fg, rx=28, transparent=False):
    # o mit Punkt, zentriert in 120 x 120
    S = 150.0                       # o ca. 77 px breit
    ox = 60 - O_CX * S; oy = 60 + O_CY * S
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120" role="img" aria-label="open-ora">']
    if not transparent: out.append(f'<rect width="120" height="120" rx="{rx}" fill="{bg}"/>')
    out.append(f'<path fill="{fg}" d="{path_d("o", ox, oy, S)}"/>')
    out.append(f'<circle cx="60" cy="60" r="{DOT_R * S:.2f}" fill="{ACC}"/>')
    out.append("</svg>")
    open(os.path.join(OUT, name), "w", encoding="utf-8").write("\n".join(out))

logo_svg("open-ora-logo.svg", INK, GREY)                       # auf hellem Grund
logo_svg("open-ora-logo-hell.svg", LIGHT, GREY2)               # auf dunklem Grund (Webseite)
logo_svg("open-ora-logo-dunkel.svg", LIGHT, GREY2, bg=INK)     # mit dunklem Hintergrund
icon_svg("open-ora-favicon.svg", INK, LIGHT)
icon_svg("open-ora-app-icon.svg", INK, LIGHT, rx=27)
icon_svg("open-ora-zeichen.svg", None, INK, transparent=True)        # o mit Punkt, ohne Grund (auf Hell)
icon_svg("open-ora-zeichen-dunkel.svg", INK, LIGHT, rx=0)            # o mit Punkt auf dunklem Quadrat
print("bbox em", [round(v, 3) for v in BB], "Punkt", [round(v, 4) for v in DOT])
