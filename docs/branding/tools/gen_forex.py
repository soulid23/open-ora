"""open-ora | docs/branding/tools/gen_forex.py
Druckvorlagen der Forex-Platten + forex_layout.json (von den Tisch-Makros gelesen) aus logo_geometry.json.
Erst gen_logo.py laufen lassen. Aufruf: python docs/branding/tools/gen_forex.py
"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, ".."))
INK, LIGHT, ACC, GREY2 = "#16181B", "#F4F2EE", "#E8743B", "#C9C6C0"
geo = json.load(open(os.path.join(OUT, "logo_geometry.json")))
bx0, by0, bx1, by1 = geo["bbox"]

def place(em, W, H):
    ox = (W - (bx1 - bx0) * em) / 2 - bx0 * em          # mittig
    oy = (H - (by1 - by0) * em) / 2 - by0 * em
    return [{"color": f["color"], "loops": [[[round(ox + x * em, 3), round(oy + y * em, 3)] for x, y in l] for l in f["loops"]]}
            for f in geo["faces"]]

PANELS = {
    # Zuschnitt (mm); sichtbar ca. 8 mm weniger je Kante (Nut); Logo mittig
    "seite":  dict(W=936.0, H=150.4, em=min(118.0, (936.0 - 2 * 60) / (bx1 - bx0))),
    "hinten": dict(W=225.0, H=150.4, em=(225.0 - 2 * 20) / (bx1 - bx0)),
}
layout = {"einheit": "mm, Ursprung unten links der Platte (Zuschnitt), y nach oben",
          "farben": {"ink": LIGHT, "tag": GREY2, "accent": ACC, "grund": INK}}
for k, p in PANELS.items():
    faces = place(p["em"], p["W"], p["H"])
    layout[k] = {"w": p["W"], "h": p["H"], "faces": faces}
    W, H = p["W"], p["H"]
    groups = {}
    for f in faces:
        groups.setdefault(f["color"], []).append(" ".join("M" + " L".join(f"{x:.3f} {H - y:.3f}" for x, y in l) + " Z" for l in f["loops"]))
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}">',
           f'<rect width="{W}" height="{H}" fill="{INK}"/>']
    for c, ps in groups.items():
        svg.append(f'<path fill="{layout["farben"][c]}" d="{" ".join(ps)}"/>')
    svg.append("</svg>")
    open(os.path.join(OUT, "forex-seite-936x150.svg" if k == "seite" else "forex-hinten-225x150.svg"), "w").write("\n".join(svg))
    print(k, "Schriftgroesse %.1f mm, Logo %.0f x %.0f mm" % (p["em"], (bx1 - bx0) * p["em"], (by1 - by0) * p["em"]))
json.dump(layout, open(os.path.join(OUT, "forex_layout.json"), "w"))
