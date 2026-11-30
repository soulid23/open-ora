# open-ora | cad/analysis/bewegung_praezision.py | v1 (2026-11-30)
# Beste erreichbare Bewegungsfreiheit und Praezision fuer den Sensorkopf auf dem Analysetisch.
# Vergleich: SCARA (ADR 0012), Sensorbogen + XY-Kreuztisch (ADR 0013), Portal XYZ + RCM-Kopf (Vorschlag 2026-11-30).
#  1) Bewegungsfreiheit: Anteil der Paare (Punkt auf einem ATX-Mainboard, Blickrichtung), die erreichbar sind.
#  2) Praezision: Budget aus Steifigkeit, Wiederholgenauigkeit, Rest-Schwingung bei der Aufnahme und Lage des Bildes
#     im Tisch-Koordinatensystem (Passmarken im Bild, Schwingungssensor im Kopf).
# ALLE Werte mit ANNAHME sind Groessenordnungen; am Prototyp messen.
# Start: python cad/analysis/bewegung_praezision.py  (schreibt docs/analysis/bewegung_praezision.csv)

import math
import os

MAT = 780.0
BOARD = (305.0, 244.0)               # ATX
BC = (500.0, 500.0)                  # Mitte des Boards
ZB = MAT + 100.0                     # Oberseite Board (Traeger / Kreuztisch)
HEIGHTS = (0.0, 50.0)                # Bauteilhoehe ueber dem Board (Punkte auf dem Board und auf hohen Bauteilen)
TILTS = (0, 30, 45, 60, 75)          # Blick gegen die Senkrechte
AZS = range(0, 360, 30)
WDS = (150.0, 200.0, 250.0)
SEAT_Y = 250.0                       # Kamera nie vor y = 250 (Sitzplatz)


def targets():
    nx, ny = 7, 6
    for i in range(nx):
        for j in range(ny):
            x = BC[0] - BOARD[0] / 2 + BOARD[0] * i / (nx - 1)
            y = BC[1] - BOARD[1] / 2 + BOARD[1] * j / (ny - 1)
            for h in HEIGHTS:
                yield (x, y, ZB + h)


def directions():
    yield (0, 0)
    for t in TILTS[1:]:
        for a in AZS:
            yield (t, a)


def cam_pos(T, t, a, d):
    tr, ar = math.radians(t), math.radians(a)
    u = (math.sin(tr) * math.cos(ar), math.sin(tr) * math.sin(ar), math.cos(tr))
    return tuple(T[k] + d * u[k] for k in range(3)), u


# ---------- Erreichbarkeit je Konzept ----------
def scara_ok(T, t, a, d):
    base, L1, L2, a_cam = (500.0, 780.0), 300.0, 300.0, 70.0
    c, u = cam_pos(T, t, a, d)
    W = tuple(T[k] + (d + a_cam) * u[k] for k in range(3))
    r = math.hypot(W[0] - base[0], W[1] - base[1])
    rc = math.hypot(c[0] - base[0], c[1] - base[1])
    zw = W[2] - MAT
    return (abs(L1 - L2) + 60 <= r <= L1 + L2 and rc > 80 and r > 120 and 150 <= zw <= 450 and c[1] >= SEAT_Y)


def bogen_ok(T, t, a, d, travel=(155.0, 125.0), tmax=80.0, z_adj=60.0):
    # Kreuztisch bringt T in den Zielpunkt (Tischmitte); Z: Tisch senkt um bis zu z_adj fuer hohe Bauteile
    dx, dy = T[0] - 500.0, T[1] - 500.0
    if abs(dx) > travel[0] or abs(dy) > travel[1] or (T[2] - ZB) > z_adj or t > tmax:
        return False
    if 225.0 < (a % 360) < 315.0 and t > 0:        # vorn offen (Ring 270 Grad)
        return False
    return 150 <= d <= 250


def portal_ok(T, t, a, d, tmax=60.0, box=((80.0, 920.0), (200.0, 900.0), (MAT + 150.0, MAT + 520.0))):
    c, u = cam_pos(T, t, a, d)
    if t > tmax or c[1] < SEAT_Y:
        return False
    return all(box[k][0] <= c[k] <= box[k][1] for k in range(3))


CONCEPTS = {
    "SCARA (Bruecke, 300+300)": scara_ok,
    "Sensorbogen + XY-Kreuztisch": bogen_ok,
    "Portal XYZ + RCM-Kopf bis 60 Grad": portal_ok,
    "Portal XYZ + RCM-Kopf bis 75 Grad": lambda T, t, a, d: portal_ok(T, t, a, d, tmax=75.0),
}


def coverage(fn):
    tot = ok = 0
    by_t = {t: [0, 0] for t in TILTS}
    for T in targets():
        for t, a in directions():
            # Richtungen, die schon wegen des Sitzplatzes fuer alle Konzepte ausscheiden, nicht zaehlen
            if all(cam_pos(T, t, a, d)[0][1] < SEAT_Y for d in WDS):
                continue
            tot += 1
            by_t[t][1] += 1
            if any(fn(T, t, a, d) for d in WDS):
                ok += 1
                by_t[t][0] += 1
    return 100.0 * ok / tot, {t: 100.0 * v[0] / v[1] for t, v in by_t.items() if v[1]}


# ---------- Praezision ----------
# Steifigkeit am Kopf (um/N) und erste Eigenfrequenz (Hz) aus den bisherigen Rechnungen
STIFF = {
    "SCARA (Bruecke, 300+300)": (31.4, 20.0),           # arm_sensor_vergleich.py S4 (Stahlcord)
    "Sensorbogen + XY-Kreuztisch": (3.4 + 1.5, 53.0),   # sensor_bogen.py, 45 Grad, + Kreuztisch ca. 1,5 um/N (ANNAHME)
    "Portal XYZ + RCM-Kopf bis 60 Grad": (7.5, 40.0),   # Ueberschlag 2026-11-30 (steif: 8080-Stuetzen, Stahlcord)
    "Portal XYZ + RCM-Kopf bis 75 Grad": (8.5, 38.0),   # groesserer RCM-Bogen
}
# Wiederholgenauigkeit am Kopf (um), ANNAHME: Geber am Abtrieb 19 bit bzw. Magnetband 1 um, Lagerspiel, Reibung
REPEAT = {
    "SCARA (Bruecke, 300+300)": 15.0,                    # 2 Drehgelenke in Reihe, Hebel 0,36 m
    "Sensorbogen + XY-Kreuztisch": 6.0,                  # Messung am grossen Radius + Kreuztisch mit Spindel
    "Portal XYZ + RCM-Kopf bis 60 Grad": 8.0,            # Linearfuehrungen + Magnetband X/Y, Gelenk am Kopf
    "Portal XYZ + RCM-Kopf bis 75 Grad": 8.0,
}
F_CABLE = 0.5            # N, Kabelzug und Reibung, aendert sich mit der Pose
ZETA = 0.03
A0_IS = 15.0             # um Rest-Amplitude nach einem Stopp mit Input Shaping (ANNAHME)
GATE = 2.0               # um: Aufnahme erst, wenn der Schwingungssensor weniger zeigt
IMU_NOISE = 70e-6 * 9.81  # m/s^2/sqrt(Hz), z. B. ICM-42688 (Datenblatt-Groessenordnung)
IMU_BW = 500.0
PX = 20.0                # um je Pixel bei 150 mm Abstand (IMX477, 12 mm)
FID = 6.0                # um: Lage des Bildes aus Passmarken im Bild (ChArUco, ca. 0,3 px), ANNAHME
THERMAL = 23e-6 * 0.5 * 2.0 * 1e6   # um: Alu, 0,5 m, 2 K


def budget(name):
    c, f = STIFF[name]
    w = 2 * math.pi * f
    imu_floor = IMU_NOISE * math.sqrt(IMU_BW) / w ** 2 * 1e6
    t_gate = math.log(A0_IS / GATE) / (ZETA * w)
    static = c * F_CABLE
    rep = REPEAT[name]
    # ohne Koordinatensystem: Lage = Wiederholgenauigkeit + statischer Versatz + Waerme + Kalibrierrest (ANNAHME 50 um)
    abs_no_fid = math.sqrt(rep ** 2 + static ** 2 + THERMAL ** 2 + 50.0 ** 2)
    # mit Passmarken im Bild: Lage aus dem Bild selbst, Arm muss nur stillstehen
    abs_fid = math.sqrt(FID ** 2 + GATE ** 2)
    return dict(imu_floor=imu_floor, t_gate=t_gate, static=static, rep=rep, abs_no_fid=abs_no_fid, abs_fid=abs_fid)


rows = []
print("=== Bewegungsfreiheit: Paare (Punkt auf ATX-Board, Blickrichtung), Sitzplatz-Richtungen ausgenommen ===")
for name, fn in CONCEPTS.items():
    cov, by_t = coverage(fn)
    print("%-36s %5.1f %%   je Neigung: %s" % (name, cov, ", ".join("%d Grad %.0f %%" % (t, v) for t, v in by_t.items())))
    b = budget(name)
    rows.append([name, "%.0f" % cov] + ["%.0f" % by_t[t] for t in TILTS] +
                ["%.1f" % b["static"], "%.0f" % b["rep"], "%.2f" % b["imu_floor"], "%.2f" % b["t_gate"],
                 "%.0f" % b["abs_no_fid"], "%.1f" % b["abs_fid"]])
print("\n=== Praezision (um, ANNAHMEN) ===")
print("%-36s %8s %8s %9s %8s %10s %10s" % ("", "statisch", "wiederh.", "IMU-Grenze", "t bis 2um", "Lage ohne", "Lage mit"))
for r in rows:
    print("%-36s %8s %8s %9s %8s %10s %10s" % (r[0], r[7], r[8], r[9], r[10], r[11], r[12]))
print("statisch = Versatz bei %.1f N Kabelzug; IMU-Grenze = kleinste messbare Schwingung bei der Eigenfrequenz;" % F_CABLE)
print("t bis 2um = Wartezeit nach dem Stopp (mit Input Shaping) bis der Sensor < %.0f um zeigt;" % GATE)
print("Lage ohne/mit = Lage des Bildes im Tisch-Koordinatensystem ohne bzw. mit Passmarken im Bild. 1 px = %.0f um." % PX)

here = os.path.dirname(os.path.abspath(__file__))
out = os.path.normpath(os.path.join(here, "..", "..", "docs", "analysis", "bewegung_praezision.csv"))
os.makedirs(os.path.dirname(out), exist_ok=True)
with open(out, "w", encoding="utf-8") as fh:
    fh.write("Konzept;Abdeckung_%;" + ";".join("Neigung_%d_%%" % t for t in TILTS) +
             ";statisch_um;wiederholung_um;IMU_Grenze_um;Wartezeit_s;Lage_ohne_Marken_um;Lage_mit_Marken_um\n")
    for r in rows:
        fh.write(";".join(r) + "\n")
print("Tabelle:", out)
