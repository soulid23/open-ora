# open-ora | cad/analysis/arm_sensor_lage.py | v1 (2026-11-29)
# Sensorarm (ADR 0012): Wo sitzt der Fuss am steifsten? Vergleich der Befestigungen
#   A  aussen an X_oben_hinten (y 960), Glieder 350 + 350           (Entwurf ADR 0012)
#   B  Bruecke auf der Platte von der Querstrebe 4080 (y 620) zum hinteren 8080 (y 940), J1 bei y 780,
#      durch die Siebdruckplatte in beide Profile verschraubt, Glieder 300 + 300
#   C  nur ueber der Querstrebe (y 620), durch die Platte in die Querstrebe, Glieder 300 + 250
# Federmodell in Reihe fuer eine waagerechte Kraft am Kopf: Fuss (Kippen) + Saeule + Antrieb J1 + Antrieb J2 + Glieder.
#   D  Analysetisch (Vorgabe Nutzer 2026-11-30: Tisch nur zum Analysieren, Praezision vor Flexibilitaet):
#      B + Glieder 4040 + J2 1:20 + Klemmung J1/J2 waehrend der Aufnahme
#   E  D + Saeule 4040 vor dem Rackkasten (x 500, y 560..600) vom Boden bis unter die Querstrebe 4080,
#      an Querstrebe oben/unten und Rackkasten angeschlossen (Option des Nutzers)
# ALLE Steifigkeiten sind ANNAHMEN fuer die Groessenordnung (Datenblaetter pruefen, am Aufbau messen).
# Start: python cad/analysis/arm_sensor_lage.py  (schreibt docs/images/arm_sensor_steifigkeit.png)

import math
import os

E_AL, G_AL = 70e9, 26e9             # Pa
# Profile (m^4), Alux-Werte aus der Projektnotiz 2026-11-27, Rest ANNAHME
I_4080_W, I_4080_S = 1.48e-7, 5.88e-7     # 4080 schwach / stark
I_8080 = 1.3e-6                           # ANNAHME
I_4040 = 7.56e-8
I_2040_W = 1.2e-8                         # 2040 um die schwache Achse (waagerechte Kraft bei hochkant), ANNAHME
IT_8080, IT_4080 = 3.0e-7, 1.5e-7         # Torsion, ANNAHME (offene Nutprofile sind torsionsweich)
K_SLOT = 2e7                              # N/m je M8 mit Nutenstein (Nut-Lippe), ANNAHME
E_WOOD_PERP, PLATE_T = 5e8, 0.018         # Birke-Multiplex quer zur Platte, ANNAHME
STEP_K = 0.45 * 50                        # Nm/rad Haltesteifigkeit NEMA17 (T_hold x Polpaare)
H_HEAD = 0.40                             # Kopf ueber der Fussplatte (Kipp-Hebel), m
H_COL = 0.45                              # Saeule bis Glieder, m
P0 = (500.0, 450.0)

def coverage(by, L):
    """Anteil erreichbarer Sensor-Posen und mittlerer Radius (wie arm_sensor_sizing.py, mit Saeulenfreiraum 80 mm)."""
    ok, n, rs = 0, 0, []
    for sx in (-1, 0, 1):
        for sy in (-1, 0, 1):
            T = (P0[0] + sx * 100, P0[1] + sy * 100)
            for th in (0, 30, 45, 60):
                for ph in range(0, 360, 30):
                    for d in (150.0, 250.0):
                        for _tz in (30, 130, 230):
                            t, p = math.radians(th), math.radians(ph)
                            ux, uy = math.sin(t) * math.cos(p), math.sin(t) * math.sin(p)
                            cam = (T[0] + d * ux, T[1] + d * uy)
                            if cam[1] < 250:
                                continue
                            n += 1
                            W = (T[0] + (d + 70) * ux, T[1] + (d + 70) * uy)
                            r = math.hypot(W[0] - 500, W[1] - by)
                            rc = math.hypot(cam[0] - 500, cam[1] - by)
                            if abs(L[0] - L[1]) + 60 <= r <= L[0] + L[1] and rc > 80 and r > 120:
                                ok += 1
                                rs.append(r)
    return 100.0 * ok / n, sum(rs) / len(rs) / 1000.0

# ---------- Fuss: Kippsteifigkeit (Nm/rad) um die waagerechte Achse ----------
def k_fuss_A():
    # Torsion des hinteren 8080 zwischen den Rackkasten-Waenden (x 255 / 745), in Reihe mit der Schraubverbindung
    # an der Rueckseite (Nutreihen z 700/740 + Oberseite y 980, Hebel ca. 30 mm, 6 Schrauben)
    k_tors = 2 * G_AL * IT_8080 / 0.245
    k_joint = 6 * K_SLOT * 0.03 ** 2
    return 1 / (1 / k_tors + 1 / k_joint)

def k_fuss_B(saeule=False):
    # Kraeftepaar zwischen Querstrebe (y 620) und hinterem Holm (y 940): Hebel 0,32 m
    a = 0.32
    k1 = 48 * E_AL * I_4080_S / 0.84 ** 3          # Querstrebe 840 mm, Last in der Mitte (gelenkig, ungunstig)
    if saeule:
        # Saeule 4040 (A 505 mm2, 680 mm) stuetzt die Querstrebe in der Mitte auf den Boden, Anschluss ca. 1e7 N/m
        k_post = 70e9 * 5.05e-4 / 0.68
        k1 = k1 + 1 / (1 / k_post + 1 / 1e7)
    k2 = 48 * E_AL * I_8080 / 1.00 ** 3            # hinterer Holm 1000 mm
    k_prof = a ** 2 / (1 / k1 + 1 / k2)
    k_bolt = 8 * K_SLOT * (a / 2) ** 2              # je 4 Schrauben in beiden Profilen
    k_wood = 2 * (E_WOOD_PERP * 0.04 * 0.20 / PLATE_T) * (a / 2) ** 2   # Platte unter 40 x 200 je Linie, vorgespannt
    return 1 / (1 / k_prof + 1 / k_bolt + 1 / k_wood)

def k_fuss_C():
    # nur eine Schraubenreihe auf der Querstrebe: Kippen ueber Torsion der 4080 (Waende stuetzen bei x 255 / 745)
    # plus Holzduebel/Einschlagmuttern in der Platte (Hebel 0,1 m, weich)
    k_tors = 2 * G_AL * IT_4080 / 0.245
    k_plate = 4 * 1e6 * 0.10 ** 2      # Einschlagmuttern im Holz, kriechen
    return k_tors + k_plate

VARIANTS = [
    # Name, Basis-y, Glieder, Fuss, Uebersetzung J1, J2, I_Glieder, Klemmung J1/J2 bei der Aufnahme
    ("A aussen am Holm, 350+350", 960, (350, 350), k_fuss_A, 20, 12, I_2040_W, False),
    ("B Bruecke Querstrebe-Holm, 300+300", 780, (300, 300), k_fuss_B, 20, 12, I_2040_W, False),
    ("C nur Querstrebe, 300+250", 620, (300, 250), k_fuss_C, 20, 12, I_2040_W, False),
    ("B + Glieder 4040, J2 1:20", 780, (300, 300), k_fuss_B, 20, 20, I_4040, False),
    ("D Analysetisch: B + 4040 + J2 1:20 + Klemmung", 780, (300, 300), k_fuss_B, 20, 20, I_4040, True),
    ("E wie D + Saeule vor dem Rackkasten", 780, (300, 300), lambda: k_fuss_B(True), 20, 20, I_4040, True),
]
PARTS = ("Fuss", "Saeule", "Antrieb J1", "Antrieb J2", "Glieder")

rows = []
print("Nachgiebigkeit am Kopf fuer eine waagerechte Kraft, typische Pose (mittlerer Radius der erreichbaren Posen)")
print("%-46s %5s %6s %8s | %s | %7s %6s %6s" % ("Variante", "Posen", "r [m]", "Fuss kNm/rad",
      " ".join("%10s" % p for p in PARTS), "um/N", "f [Hz]", "t [s]"))
for name, by, L, kf, i1, i2, I_l, clamp in VARIANTS:
    cov, r = coverage(by, L)
    k_f = kf()
    r2 = (L[1] + 110) / 1000.0
    k_j1 = STEP_K * i1 ** 2 * (10 if clamp else 1)       # Klemmung: ca. 10-fach steifer (ANNAHME)
    k_j2 = STEP_K * i2 ** 2 * (10 if clamp else 1)
    c = {
        "Fuss": H_HEAD ** 2 / k_f,
        "Saeule": H_COL ** 3 / (3 * E_AL * I_4080_W),
        "Antrieb J1": r ** 2 / k_j1,
        "Antrieb J2": r2 ** 2 / k_j2,
        "Glieder": r ** 3 / (3 * E_AL * I_l),
    }
    ctot = sum(c.values())
    m_eff = 1.15 + 0.5 + (0.0014 * sum(L)) / 3 * (1.6 if I_l == I_4040 else 1.0)
    f = math.sqrt(1 / (ctot * m_eff)) / 2 / math.pi
    t = 4 / (0.05 * 2 * math.pi * f)
    rows.append((name, c, ctot, f, t, cov))
    print("%-46s %4.0f%% %6.2f %8.0f    | %s | %7.1f %6.1f %6.2f" % (name, cov, r, k_f / 1000,
          " ".join("%10.1f" % (c[p] * 1e6) for p in PARTS), ctot * 1e6, f, t))
print("um/N = Mikrometer je Newton (kleiner = steifer). f = erste Eigenfrequenz am Kopf, t = Beruhigung auf 2 % bei Daempfung 0,05.")

here = os.path.dirname(os.path.abspath(__file__))
try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    colors = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac"]
    fig, ax = plt.subplots(figsize=(9.5, 4.8))
    names = [r[0] for r in rows][::-1]
    data = rows[::-1]
    left = [0.0] * len(data)
    for p, col in zip(PARTS, colors):
        vals = [d[1][p] * 1e6 for d in data]
        ax.barh(names, vals, left=left, color=col, height=0.55, edgecolor="#ffffff", linewidth=2, label=p)
        left = [a + b for a, b in zip(left, vals)]
    for i, d in enumerate(data):
        ax.text(left[i] + 2, i, "%.0f um/N, %.0f Hz, %.1f s" % (d[2] * 1e6, d[3], d[4]), va="center",
                color="#191919", fontsize=8)
    ax.set_xlabel("Nachgiebigkeit am Kopf [um/N] (kleiner = steifer)", color="#666666")
    ax.set_xlim(0, max(left) * 1.45)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.spines["left"].set_color("#cccccc"); ax.spines["bottom"].set_color("#cccccc")
    ax.tick_params(colors="#666666", labelsize=8)
    ax.grid(axis="x", color="#eeeeee"); ax.set_axisbelow(True)
    ax.legend(ncol=5, fontsize=8, frameon=False, loc="lower center", bbox_to_anchor=(0.45, 1.0))
    ax.set_title("Sensorarm: Wer gibt nach? Waagerechte Kraft am Kopf, typische Pose (Annahmen)", fontsize=9,
                 color="#191919", pad=24)
    img = os.path.normpath(os.path.join(here, "..", "..", "docs", "images", "arm_sensor_steifigkeit.png"))
    fig.savefig(img, dpi=110, bbox_inches="tight")
    print("Bild: %s" % img)
except ImportError:
    pass
