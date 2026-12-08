# open-ora Logo für die Webseite

Alle Logos sind reine Vektorpfade (Schrift in Umrisse umgewandelt), sie brauchen keine installierte Schrift.

Logo seit 08.12.2026: **„open-ora.de“** in einer Zeile (Space Grotesk SemiBold), beide „o“ identisch,
der Bauteil-Punkt in Kupfer sitzt nur im „o“ von „ora“, „.de“ in Grau. Keine Unterzeile mehr.

| Datei | Wofür |
|---|---|
| `open-ora-logo.svg` | Logo auf hellem Grund (Ink #16181B, „.de“ #5B5E63) |
| `open-ora-logo-hell.svg` | Logo auf dunklem Grund (Off-White #F4F2EE, „.de“ #C9C6C0) – Seitenkopf der Webseite |
| `open-ora-favicon.svg` | Favicon: „o“ mit Punkt auf dunklem Quadrat |
| `open-ora-app-icon.svg` | App-Icon / Avatar (wie Favicon) |

## Einbinden

```html
<link rel="icon" href="/open-ora-favicon.svg" type="image/svg+xml">

<a class="brand" href="/" aria-label="open-ora Startseite">
  <img src="/open-ora-logo-hell.svg" alt="open-ora.de" height="44">
</a>
```

Mindestgröße: Logo ab ca. 24 px Höhe gut lesbar; darunter das Icon (`open-ora-favicon.svg`) verwenden.

## Farben

```css
:root {
  --ora-ink:    #16181B;
  --ora-light:  #F4F2EE;
  --ora-accent: #E8743B;
  --ora-grey:   #5B5E63;  /* Text auf Hell */
  --ora-grey-2: #C9C6C0;  /* Text auf Dunkel */
}
```

Schrift für Fließtext und Überschriften: Space Grotesk (Google Fonts oder `../fonts/`).

Neu erzeugen: `python docs/branding/tools/gen_logo.py` (Logo-SVGs) und
`python docs/branding/tools/gen_forex.py` (Druckvorlagen + `forex_layout.json` für das FreeCAD-Makro); benötigt `fontTools`.

## Webseite (www.open-ora.de)

`index.html` ist die Startseite, `.htaccess` leitet alles auf `https://www.open-ora.de` um
(nur hochladen, wenn das SSL-Zertifikat aktiv ist, wegen HSTS).

Auf den Server (Hetzner, Webroot) kommen:

```
/index.html
/.htaccess
/open-ora-logo-hell.svg
/open-ora-favicon.svg
/images/open-ora-tisch.png         (Bild Tisch von vorn, liegt hier in web/images/)
/images/open-ora-tisch-hinten.png  (Bild Tisch von hinten)
/images/open-ora-tisch-seite.png   (Bild Tisch von der Seite)
/images/open-ora-tisch-schubladen.png (Bild Ausbaustufe: Schubladen vorn bis zum Boden)
/images/open-ora-verbund.png       (Startseite: Tisch im Verbund mit angedeuteten Nachbartischen)
/images/kategorie-tische.png, kategorie-verbinder.png, kategorie-werkzeuge.png, kategorie-module.png, kategorie-kleinteile.png
/tische/index.html, /verbinder/index.html, /werkzeuge/index.html, /module/index.html, /kleinteile/index.html
/fonts/SpaceGrotesk-Medium.ttf     (aus docs/branding/fonts/)
/fonts/SpaceGrotesk-SemiBold.ttf   (aus docs/branding/fonts/)
```

Die Tischbilder erzeugt `cad/macros/tisch_8080_motedis.py` (FreeCAD, schwere Ausführung); Ansichten vorn, hinten, Seite (FRONT_MODE "1HE") und Ausbaustufe (FRONT_MODE "voll") auf Hintergrund #1F1F1F, 1336 px breit.
Kategorie-Seiten: Quelle ist `docs/sortiment.csv` (öffentlicher Auszug aus der Tabelle „open-ora Sortiment und Bestand“,
ohne Bestand und Preise). Neu erzeugen mit `python docs/branding/web/build_kategorien.py`; der Stil kommt aus `index.html`.
Bild Startseite: `tisch_8080_motedis.py` plus zwei angedeutete Nachbartische (Transparenz 80 %) und Fugen 80 mm in Kupfer,
Seiten per CSS-Maske ausgeblendet. Kategoriebilder: Renders aus FreeCAD (Werkzeuge, Kleinteile mit Motedis-STEP),
Verbinder und Module aus `docs/images/` mit weißem Hintergrund freigestellt.
Alte Dateien `open-ora-tisch-v1.png` und `open-ora-tisch.png` im Webroot vom Server löschen (Bilder liegen jetzt in `/images/`).

Keine Google Fonts, keine Cookies, keine externen Inhalte (Datenschutz). Impressum und
Datenschutz stehen unten in `index.html`.
