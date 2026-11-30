# open-ora | cad/analysis/arm_sensor_sizing.py | v1 (Entwurf 2026-11-29)
# Ueberschlags-Auslegung Sensorarm (ADR 0012, vorgeschlagen): Lage der Basis, Reichweite fuer Sensor-Posen,
# Massen, Lastmomente, Steifigkeit/Eigenfrequenz (Bildschaerfe), Kippmoment am Fuss.
# Kinematik: SCARA mit Hubsaeule + 2-Achs-Handgelenk (wie Arm 1, ADR 0007, aber ohne J6)
#   J1 Drehung Saeule | Z Hub (TR8x2) | J2 Ellbogen | J4 Gieren | J5 Nicken | Sensorkopf (ADR 0011)
# Koordinaten wie frame_4040.py: X 0..1000 links->rechts (Blick von vorn), Y 0 vorn (Sitzseite) .. 1000 hinten.
# ALLE Massen, Wirkungsgrade und Steifigkeiten sind ANNAHMEN fuer die Groessenordnung, keine Herstellerwerte.
# Start: python cad/analysis/arm_sensor_sizing.py  (schreibt docs/images/arm_sensor_arbeitsraum.png)

import math
import os

G = 9.81
DESK_H = 780.0                      # Oberkante ESD-Matte (ADR 0010)

# ---------------- Aufgabe (Sensor-Posen) ----------------
P0 = (500.0, 450.0)                 # Praesentationspunkt (ADR 0007)
ZONE = 100.0                        # +- um P0
T_Z = (30.0, 130.0, 230.0)          # Objektoberseite ueber Matte (ADR 0007)
TILT = (0, 30, 45, 60)              # Blickneigung gegen die Senkrechte, Grad
AZ = range(0, 360, 30)              # Richtung, aus der die Kamera schaut
WD = (150.0, 250.0)                 # Arbeitsabstand Kamera - Objekt, mm
A_CAM = 70.0                        # J5-Achse bis Kamera-Hauptpunkt
SEAT_Y = 250.0                      # Kamera nie vor y = 250 (Raum der sitzenden Person, Annahme)

BASES = {
    "hinten Mitte": (500.0, 960.0),  # Fuss-Modul auf X_oben_hinten (8080), Vorschlag
    "hinten links": (80.0, 920.0),   # Spiegelung von Arm 1, Vorgabe "linker Arm"
}
LINKS = ((300.0, 300.0), (350.0, 300.0), (350.0, 350.0))
CHOICE = ("hinten Mitte", (350.0, 350.0))

# ---------------- Massen (kg, ANNAHMEN) ----------------
M_HEAD = 0.30                       # Sensorkopf (ADR 0011, Ziel <= 300 g)
M_PAY = 0.50                        # Auslegung: Kopf + Kabel + Reserve oder spaeteres Werkzeug (Prober-Spitze)
M_COUPLING = 0.15                   # Schnellwechsel-Kupplung (3 Kugeln / 3 Nuten, wie Arm 1)
M_J5 = 0.45                         # NEMA14 + Schnecke 1:30 + Gehaeuse
M_J4 = 0.55                         # Gleichteil Arm 1 (NEMA17 kurz, Schnecke 1:30)
M_L1, M_L2 = 0.80, 0.60             # Ober-/Unterarm 2040 hochkant, 350 mm
M_J2_MOT = 0.40
M_COLUMN = 1.80                     # Saeule 4080, 300 mm Hub
M_BASE = 1.20

T_N17, T_N17L, T_N14 = 0.45, 0.65, 0.18
SF = 2.0
I_J1, I_J2, I_J4, I_J5 = 20.0, 12.0, 30.0, 30.0
ETA_BELT, ETA_WORM = 0.9, 0.40

lines = []
def out(s=""):
    print(s)
    lines.append(s)

def poses():
    for sx in (-1, 0, 1):
        for sy in (-1, 0, 1):
            T = (P0[0] + sx * ZONE, P0[1] + sy * ZONE)
            for tz in T_Z:
                for th in TILT:
                    for ph in AZ:
                        for d in WD:
                            yield T, tz, th, ph, d

def wrist(T, tz, th, ph, d):
    t, p = math.radians(th), math.radians(ph)
    u = (math.sin(t) * math.cos(p), math.sin(t) * math.sin(p), math.cos(t))
    r = d + A_CAM
    cam = (T[0] + d * u[0], T[1] + d * u[1])
    return (T[0] + r * u[0], T[1] + r * u[1], tz + r * u[2]), cam

def reachable(base, L, W, cam):
    rad = math.hypot(W[0] - base[0], W[1] - base[1])
    rmin = abs(L[0] - L[1]) + 60.0           # Ellbogen kann nicht ganz einklappen
    return rmin <= rad <= L[0] + L[1] and -40 <= W[0] <= 1040 and W[1] <= 1000 + 40

# ---------------- 1. Lage und Gliedlaengen ----------------
out("1) LAGE DER BASIS UND GLIEDLAENGEN (Anteil erreichbarer Sensor-Posen)")
out("   Posen: 9 Punkte in der Zone x 3 Hoehen x Neigung 0/30/45/60 Grad x 12 Richtungen x Abstand 150/250 mm")
out("   ohne Posen, bei denen die Kamera vor y = %.0f in den Raum der sitzenden Person ragt" % SEAT_Y)
for bn, b in BASES.items():
    out("   %s (x %.0f, y %.0f), Abstand zu P0 %.0f mm:" % (bn, b[0], b[1], math.hypot(P0[0] - b[0], P0[1] - b[1])))
    for L in LINKS:
        tot = ok = 0
        for ps in poses():
            W, cam = wrist(*ps)
            if cam[1] < SEAT_Y:
                continue
            tot += 1
            ok += reachable(b, L, W, cam)
        out("      Glieder %3.0f + %3.0f mm: %5.1f %%" % (L[0], L[1], 100.0 * ok / tot))

base, (L1, L2) = BASES[CHOICE[0]], CHOICE[1]
zs = [wrist(*ps)[0][2] for ps in poses() if wrist(*ps)[1][1] >= SEAT_Y and reachable(base, (L1, L2), *wrist(*ps))]
out("   Wahl: %s, %.0f + %.0f mm. Handgelenk J5 noetig von %.0f bis %.0f mm ueber der Matte"
    % (CHOICE[0], L1, L2, min(zs), max(zs)))
out("   -> Hub 300 mm (J5 150..450 ueber Matte); hohe Draufsichten mit kurzem Arbeitsabstand.")

# ---------------- 2. Massen ----------------
m_wrist = M_J4 + M_J5 + M_COUPLING
m_arm = M_BASE + M_COLUMN + M_L1 + M_J2_MOT + M_L2 + m_wrist
m_z = M_L1 + M_J2_MOT + M_L2 + m_wrist + M_PAY
out("\n2) MASSEN")
out("   Arm ohne Nutzlast %.1f kg, Handgelenk %.2f kg, bewegt an Z inkl. %.1f kg Nutzlast %.1f kg"
    % (m_arm, m_wrist, M_PAY, m_z))

# ---------------- 3. Handgelenk ----------------
t5 = G * (M_COUPLING * 0.03 + M_PAY * (A_CAM + 20) / 1000)
t4 = 0.0
out("\n3) HANDGELENK")
avail5 = T_N14 * I_J5 * ETA_WORM
out("   J5 Nicken: Lastmoment %.2f Nm, mit SF %.0f %.2f Nm | NEMA14 x %d x %.2f = %.2f Nm -> Reserve %.1fx"
    % (t5, SF, t5 * SF, I_J5, ETA_WORM, avail5, avail5 / (t5 * SF)))
out("   J4 Gieren: keine Schwerkraftlast, Gleichteil Arm 1. Beide Schnecken selbsthemmend, Kopf haelt ohne Strom.")
out("   Kein J6: Drehung um die Blickachse macht die Software (Bild drehen).")

# ---------------- 4. J1 / Kippmoment ----------------
r1, r2 = L1 / 1000, (L1 + L2) / 1000
r3 = r2 + (A_CAM + 40) / 1000
J1 = M_L1 * r1 ** 2 / 3 + M_L2 * ((r1 + r2) / 2) ** 2 + m_wrist * r2 ** 2 + M_PAY * r3 ** 2
V_DEG, T_ACC = 60.0, 0.6
t_j1 = J1 * math.radians(V_DEG) / T_ACC * SF / I_J1 / ETA_BELT
m_tilt = G * (M_L1 * r1 / 2 + M_L2 * (r1 + r2) / 2 + m_wrist * r2 + M_PAY * r3)
out("\n4) J1 UND FUSS")
out("   J1-Traegheit ausgestreckt %.2f kgm2 -> Motor %.2f Nm fuer %.0f Grad/s in %.1f s (NEMA17 60 mm nutzbar %.2f)"
    % (J1, t_j1, V_DEG, T_ACC, T_N17L * 0.6))
out("   Kippmoment am Fuss ausgestreckt: %.0f Nm (Arm 1: ca. 26 Nm)" % m_tilt)
# Torsion X_oben_hinten (8080) bei Fuss in der Mitte, beidseitig an den Ecken gehalten
G_AL, IT_8080 = 26000.0, 5.0e5      # mm4, ANNAHME (Alux-Datenblatt pruefen)
k_t = 2 * G_AL * IT_8080 / 500.0    # Nmm/rad, zwei Haelften je 500 mm
phi = m_tilt * 1000 / k_t
out("   Torsion des hinteren 8080-Holms (It %.0e mm4 angenommen): %.2f mrad -> %.2f mm am Kopf"
    % (IT_8080, phi * 1000, phi * r3 * 1000))
out("   -> reicht rechnerisch; Eckverbindungen geben mehr nach. Option: Stuetze 4040 vom Fuss zur unteren")
out("      Rueckstrebe (Zone Z8, vor dem Aufbau planen).")

# ---------------- 5. Bildschaerfe und Beruhigung ----------------
out("\n5) BILDSCHAERFE (Kopf steht still, dann Aufnahme)")
PIX, F_LENS = 1.55e-3, 12.0         # IMX477-Pixel, Objektiv 12 mm (ADR 0011)
for d in WD:
    out("   Arbeitsabstand %.0f mm: %.3f mm je Pixel" % (d, PIX * d / F_LENS))
k_step = T_N17 * 50
k_tcp = k_step * I_J1 ** 2 / r3 ** 2          # N/m tangential am Kopf durch J1
m_eff = m_wrist + M_PAY + M_L2 / 3
f1 = math.sqrt(k_tcp / m_eff) / 2 / math.pi
for zeta in (0.02, 0.05):
    t_settle = 4 / (zeta * 2 * math.pi * f1)
    out("   J1-Nachgiebigkeit: Eigenfrequenz ca. %.0f Hz, Daempfung %.2f -> Beruhigung (2 %%) ca. %.1f s"
        % (f1, zeta, t_settle))
out("   -> Ablauf: anfahren, Beschleunigungssensor im Kopf meldet Ruhe, dann kurz belichten (LED hell, <= 2 ms).")

# ---------------- Bild ----------------
here = os.path.dirname(os.path.abspath(__file__))
try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle, Circle
    fig, ax = plt.subplots(figsize=(7, 7))
    ax.add_patch(Rectangle((0, 0), 1000, 1000, fill=False, lw=1.5, ec="#444"))
    ax.add_patch(Rectangle((0, 920), 1000, 80, color="#ddd"))          # X_oben_hinten 8080
    ax.add_patch(Rectangle((0, 600), 1000, 40, fill=False, ls=":", ec="#999"))
    ax.add_patch(Rectangle((0, 0), 1000, SEAT_Y, color="#f4e3d7", alpha=0.6))
    ax.add_patch(Rectangle((400, 900), 200, 170, fill=False, ls="--", ec="#c60"))
    ax.add_patch(Circle(base, L1 + L2, fill=False, ec="#b5541c", lw=1.8))
    ax.add_patch(Circle(base, abs(L1 - L2) + 60, fill=False, ec="#b5541c", ls=":", lw=0.8))
    ax.add_patch(Circle((920, 920), 600, fill=False, ec="#999", ls="-.", lw=1))
    ax.add_patch(Rectangle((P0[0] - ZONE, P0[1] - ZONE), 2 * ZONE, 2 * ZONE, color="#2a9d55", alpha=0.25))
    ax.plot(*P0, "o", color="#2a9d55")
    ax.plot(*base, "s", color="#b5541c", ms=10)
    ax.plot(920, 920, "s", color="#999", ms=8)
    ax.plot(80, 920, "x", color="#777", ms=8)
    ax.text(base[0], base[1] + 125, "Sensorarm (Vorschlag hinten Mitte)", ha="center", color="#b5541c")
    ax.text(920, 870, "Arm 1 Halter", ha="center", color="#777", fontsize=8)
    ax.text(80, 870, "hinten links\n(Alternative)", ha="center", color="#777", fontsize=8)
    ax.text(P0[0], P0[1] - ZONE - 25, "Praesentationszone", ha="center", color="#2a9d55")
    ax.text(500, 120, "vorn: Raum der sitzenden Person\n(keine Kamera-Posen)", ha="center", color="#8a5a3c", fontsize=8)
    ax.set_xlim(-60, 1100); ax.set_ylim(-60, 1120); ax.set_aspect("equal")
    ax.set_xlabel("X [mm]"); ax.set_ylabel("Y [mm]")
    ax.set_title("Sensorarm, Draufsicht: Handgelenk bis %.0f mm (Glieder %.0f + %.0f)" % (L1 + L2, L1, L2), fontsize=9)
    img = os.path.normpath(os.path.join(here, "..", "..", "docs", "images", "arm_sensor_arbeitsraum.png"))
    os.makedirs(os.path.dirname(img), exist_ok=True)
    fig.savefig(img, dpi=110, bbox_inches="tight")
    out("\nBild: %s" % img)
except ImportError:
    pass
