"""open-ora | docs/branding/web/build_kategorien.py
Erzeugt die Kategorie-Seiten der Website (tische/, verbinder/, werkzeuge/, module/, kleinteile/) aus docs/sortiment.csv.
Stil kommt aus dem <style>-Block von index.html, damit alle Seiten gleich aussehen.
Aufruf (normales Python, keine Pakete noetig):  python docs/branding/web/build_kategorien.py
Danach hochladen: die fuenf Ordner mit ihrer index.html und /images/kategorie-*.png (siehe README.md).
"""
import csv
import html
import os
import re

WEB = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(WEB, "..", "..", ".."))
GH = "https://github.com/soulid23/open-ora/blob/main/"

KAT = [  # Pfad, Name im Sortiment, Kurztext, Bild
    ("tische", "Tische",
     "Der Tisch ist die Plattform: schwere Ausführung mit oberem Rahmen 80 × 80, leichte mit 40 × 80, "
     "dazu Optionen wie Schubladen vorn, 19\"-Rack hinten, Verkleidung und gebohrte Platte.",
     "kategorie-tische.png"),
    ("verbinder", "Verbinder & Abstandshalter",
     "Tische lassen sich zu einer Werkbank verbinden: direkt (Stoß), mit 10 mm Schmalfuge oder mit 80 mm Fuge, "
     "in der eine eigene Werkzeugschiene oder eine gemeinsame Stütze sitzt. Verbunden wird nie zwischen zwei "
     "Flächen, sondern immer über eine dritte, damit das Werkzeug hinkommt.",
     "kategorie-verbinder.png"),
    ("werkzeuge", "Werkzeuge & Montagehilfen",
     "Hilfen für Aufbau und Umbau: Ausrichthilfen für Nutensteine, Lehren für das 40-mm-Raster und das "
     "19\"-Lochbild, Bohrschablonen und die passenden Innensechskant-Schlüssel.",
     "kategorie-werkzeuge.png"),
    ("module", "Module",
     "Was auf und an den Tisch kommt: Kamera- und Rechnerhalter, Sensorkopf und Sensorarm, Lichtrahmen und die "
     "Adapterplatte, mit der jedes Modul an jede Stelle der Nuten passt.",
     "kategorie-module.png"),
    ("kleinteile", "Kleinteile & Ersatzteile",
     "Nutensteine, Winkel, Verbinder, Stellfüße und Schrauben, die im Tisch und in den Modulen stecken.",
     "kategorie-kleinteile.png"),
]
STATUS_ORDER = ["lieferbar", "getestet", "Muster", "Entwurf", "Idee"]
EXTRA_CSS = """
  .crumb { color: var(--muted); font-size: 14px; margin: 40px 0 8px; }
  .crumb a { color: var(--muted); }
  .kat-head { display: grid; grid-template-columns: 1.2fr 1fr; gap: 40px; align-items: center; padding-bottom: 40px; }
  .kat-head img { width: 100%; max-height: 380px; object-fit: contain; height: auto; border-radius: 14px; border: 1px solid var(--line); background: #1F1F1F; }
  .items { display: grid; gap: 12px; margin: 0 0 24px; }
  .item { display: grid; grid-template-columns: 120px 1fr auto; gap: 16px; align-items: baseline; padding: 14px 18px; background: var(--ink-2); border: 1px solid var(--line); border-radius: 12px; }
  .item .nr { color: var(--muted); font-size: 13px; font-family: ui-monospace, Consolas, monospace; }
  .item .name { font-weight: 500; }
  .item .meta { color: var(--muted); font-size: 14px; }
  .item .tags { display: flex; gap: 6px; flex-wrap: wrap; justify-content: flex-end; }
  .tag.st-Entwurf { border-color: #5B8DEF; color: #9DB9F5; }
  .tag.st-Muster { border-color: #E6C14A; color: #E6C14A; }
  .tag.st-getestet, .tag.st-lieferbar { border-color: var(--copper); color: var(--copper); }
  h3.unter { font-size: 15px; color: var(--muted); font-weight: 500; letter-spacing: .08em; text-transform: uppercase; margin: 32px 0 12px; }
  @media (max-width: 820px) { .kat-head { grid-template-columns: 1fr; } .item { grid-template-columns: 1fr; } .item .tags { justify-content: flex-start; } }
"""


def style_from_index():
    t = open(os.path.join(WEB, "index.html"), encoding="utf-8").read()
    m = re.search(r"<style>(.*?)</style>", t, re.S)
    return m.group(1) + EXTRA_CSS


def slug(t):
    t = t.lower().replace("ä", "ae").replace("ö", "oe").replace("ü", "ue").replace("ß", "ss")
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")


def datei_link(d):
    d = (d or "").strip()
    if re.match(r"^(cad|docs|bom)/\S+$", d) and not d.endswith(".stl") and os.path.exists(os.path.join(REPO, d)):
        return '<a href="%s%s">%s</a>' % (GH, d, html.escape(os.path.basename(d)))
    return ""


def seite(pfad, name, text, bild, rows, style):
    unter = []
    for r in rows:
        if r["unterkategorie"] not in unter:
            unter.append(r["unterkategorie"])
    teile = []
    for u in unter:
        teile.append('<h3 class="unter" id="%s">%s</h3>\n<div class="items">' % (slug(u), html.escape(u)))
        for r in sorted([r for r in rows if r["unterkategorie"] == u], key=lambda r: r["artikelnr"]):
            tags = '<span class="tag st-%s">%s</span>' % (r["status"], html.escape(r["status"]))
            if r["herstellung"]:
                tags += '<span class="tag">%s</span>' % html.escape(r["herstellung"])
            link = datei_link(r["datei"])
            teile.append('<div class="item"><span class="nr">%s</span><div><div class="name">%s</div>%s</div>'
                         '<div class="tags">%s</div></div>'
                         % (r["artikelnr"], html.escape(r["name"]),
                            ('<div class="meta">%s</div>' % link) if link else "", tags))
        teile.append("</div>")
    andere = [k for k in KAT if k[0] != pfad]
    return """<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%(name)s – open-ora</title>
<meta name="description" content="%(desc)s">
<link rel="icon" href="/open-ora-favicon.svg" type="image/svg+xml">
<style>%(style)s</style>
</head>
<body>
<header>
  <div class="wrap nav">
    <a class="brand" href="/" aria-label="open-ora Startseite"><img src="/open-ora-logo-hell.svg" alt="open-ora – offener Reparatur-Assistent" height="44"></a>
    <nav class="nav-links">
      <a href="/#sortiment">Sortiment</a>
      <a href="/#stand">Stand</a>
      <a class="keep" href="https://github.com/soulid23/open-ora">GitHub</a>
    </nav>
  </div>
</header>
<main>
  <div class="wrap">
    <p class="crumb"><a href="/">Start</a> / <a href="/#sortiment">Sortiment</a> / %(name)s</p>
    <div class="kat-head">
      <div>
        <h1>%(name)s</h1>
        <p class="lead">%(text)s</p>
        <p class="sub" style="margin:0">Status: <b>Idee</b> = geplant, <b>Entwurf</b> = konstruiert, <b>Muster</b> = gebaut,
        <b>getestet</b>, <b>lieferbar</b>. Konstruktion und Stücklisten liegen offen auf GitHub.</p>
      </div>
      <img src="/images/%(bild)s" alt="%(name)s" loading="lazy">
    </div>
  </div>
  <section>
    <div class="wrap">
      %(items)s
    </div>
  </section>
  <section id="weitere">
    <div class="wrap">
      <h2>Weitere Kategorien</h2>
      <p class="sub">Alles passt zum selben Tisch und zum selben 40-mm-Raster.</p>
      %(tiles)s
    </div>
  </section>
</main>
<footer>
  <div class="wrap">
    <span>© 2026 open-ora · offener Reparatur-Assistent</span>
    <span><a href="https://github.com/soulid23/open-ora">GitHub</a> · <a href="/#impressum">Impressum</a> · <a href="/#datenschutz">Datenschutz</a></span>
  </div>
</footer>
</body>
</html>
""" % dict(name=html.escape(name), desc=html.escape(text[:150]), style=style, text=html.escape(text), bild=bild,
           items="\n".join(teile), tiles=kat_tiles_list(andere))


def kat_tiles_list(kats):
    out = ['<div class="kats">']
    for pfad, name, _, bild in kats:
        out.append('<a class="kat" href="/%s/"><img src="/images/%s" alt="" loading="lazy"><span>%s</span></a>'
                   % (pfad, bild, html.escape(name)))
    out.append("</div>")
    return "\n".join(out)


def main():
    rows = list(csv.DictReader(open(os.path.join(REPO, "docs", "sortiment.csv"), encoding="utf-8"), delimiter=";"))
    style = style_from_index()
    for pfad, name, text, bild in KAT:
        r = [x for x in rows if x["kategorie"] == name]
        os.makedirs(os.path.join(WEB, pfad), exist_ok=True)
        with open(os.path.join(WEB, pfad, "index.html"), "w", encoding="utf-8", newline="\n") as f:
            f.write(seite(pfad, name, text, bild, r, style))
        print("%-11s %2d Artikel" % (pfad, len(r)))


if __name__ == "__main__":
    main()
