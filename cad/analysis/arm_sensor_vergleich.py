# open-ora | cad/analysis/arm_sensor_vergleich.py | v1 (2026-11-30)
# Sensorarm (ADR 0012): Ausbaustufen gegen Schwingung im Vergleich. Erweitert arm_sensor_lage.py um
#   - Riemensteifigkeit beider Stufen (dort als ideal angenommen), - Massen der Profile, - Daempfung, Input Shaping.
# Federmodell in Reihe fuer eine waagerechte Kraft am Kopf in typischer Pose (Bruecke, J1 bei x 500 / y 780).
# ALLE Werte mit "ANNAHME" sind Groessenordnungen, keine Herstellerwerte; am Prototyp messen.
# Start: python cad/analysis/arm_sensor_vergleich.py  (schreibt bom-freie Tabelle docs/analysis/arm_sensor_vergleich.csv)

import math
import os

E_AL = 70e9
STEP_K = 0.45 * 50          # Nm/rad Haltesteifigkeit NEMA17 am Motor (T_hold x Polpaare), ANNAHME
R_TYP = 0.36                # m, mittlerer Radius der erreichbaren Posen (Bruecke, 300 + 300)
R2 = 0.41                   # m, Ellbogen bis Kopf
H_COL = 0.45                # m, Saeule bis Glieder
K_FUSS = 182e3              # Nm/rad, Bruecke (arm_sensor_lage.py)
H_HEAD = 0.40

BELTS = {                   # EA in N (Zugsteifigkeit je Trum), Ritzelradius 20 Zaehne in m; ANNAHMEN
    "GT2 6 mm Glasfaser": (20e3, 0.0064),
    "HTD 3M 15 mm Glasfaser": (60e3, 0.0095),
    "AT5 16 mm Stahlcord": (150e3, 0.0159),
}
K_WORM = 15e3               # Nm/rad Schnecke am Gelenk, nachgestellt, inkl. Lager, ANNAHME
K_CLAMP = 50e3              # Nm/rad Klemmung am Gelenk, ANNAHME
PROFILES = {                # I fuer waagerechte Biegung (m^4), Masse (kg/m); Alux-Werte aus der Projektnotiz, Rest ANNAHME
    "2040 hochkant": (1.2e-8, 0.75),
    "4040": (7.56e-8, 1.395),
    "4080 liegend": (5.88e-7, 2.342),
    "Rechteckrohr 80x40x3 liegend": (5.59e-7, 1.85),
    # gedruckt, Hohlprofil 100 x 60, Wand 4 (I = 1,63e-6 m^4), E und Dichte ANNAHME; Rippen nicht gerechnet
    "gedruckt PETG 100x60x4": (1.63e-6 * 2.0 / 70.0, 1.6),       # E 2 GPa, auf Alu-E umgerechnet
    "gedruckt PA-CF 100x60x4": (1.63e-6 * 6.0 / 70.0, 1.5),      # E 6 GPa in Druckrichtung
}
C_MESH = 14e9               # N/m^2 Zahnsteifigkeit Stahl-Stirnrad je Zahnbreite (ISO 6336, ca. 14 N/(mm um)), ANNAHME
G_ST = 80e9
GEARS = {"J1": dict(m=1.5, b=0.015), "J2": dict(m=1.0, b=0.012)}
BACKLASH = 0.10e-3          # m Flankenspiel je Eingriff am Teilkreis, Kaufzahnrad Qualitaet 8 bis 10, ANNAHME
COLS = {"4080": 1.48e-7, "8080": 1.3e-6}

def belt_drive(i_total, belt, l_last, l_first=0.06, i_first=4.0):
    """Steifigkeit am Gelenk (Nm/rad): Motor ueber zwei Riemenstufen."""
    ea, r_in = BELTS[belt]
    i2 = i_total / i_first
    k_motor = STEP_K * i_total ** 2
    k_b1 = 2 * ea / l_first * (r_in * i_first) ** 2 * i2 ** 2     # erste Stufe, auf das Gelenk umgerechnet
    k_b2 = 2 * ea / l_last * (r_in * i2) ** 2                      # letzte Stufe, grosse Scheibe am Gelenk
    return 1 / (1 / k_motor + 1 / k_b1 + 1 / k_b2)

def gear_drive(joint, i_total=30.0):
    """Steifigkeit am Gelenk (Nm/rad): Motor, Zwischenwelle d10 (20 mm), zwei Eingriffe 15/60 und 16/120."""
    g = GEARS[joint]
    i2 = 7.5
    k_motor = STEP_K * i_total ** 2
    r_out, r_mid = g["m"] * 120 / 2000.0, g["m"] * 60 / 2000.0
    k_mesh2 = C_MESH * g["b"] * r_out ** 2
    k_mesh1 = C_MESH * g["b"] * r_mid ** 2 * i2 ** 2
    k_shaft = G_ST * math.pi * 0.010 ** 4 / 32 / 0.020 * i2 ** 2
    return 1 / (1 / k_motor + 1 / k_mesh1 + 1 / k_mesh2 + 1 / k_shaft)


def backlash_mm():
    """Umkehrspiel am Kopf (mm) ohne Gegenmassnahme: letzter Eingriff dominiert."""
    j1 = BACKLASH / (GEARS["J1"]["m"] * 120 / 2000.0) * R_TYP
    j2 = BACKLASH / (GEARS["J2"]["m"] * 120 / 2000.0) * R2
    return j1 * 1000, j2 * 1000


def evaluate(s):
    I_l, m_l = PROFILES[s["glied"]]
    if s["clamp"]:
        k1 = k2 = K_CLAMP
    else:
        if s.get("gears"):
            k1, k2 = gear_drive("J1"), gear_drive("J2")
        else:
            k1 = K_WORM if s["worm"] else belt_drive(s["i"], s["belt"], 0.10)
            k2 = K_WORM if s["worm"] else belt_drive(s["i"], s["belt"], 0.30)   # J2-Motor an der Saeule: Riemen laeuft am Oberarm entlang
    c = {
        "Fuss": H_HEAD ** 2 / K_FUSS,
        "Saeule": H_COL ** 3 / (3 * E_AL * COLS[s["saeule"]]),
        "Antrieb J1": R_TYP ** 2 / k1,
        "Antrieb J2": R2 ** 2 / k2,
        "Glieder": R_TYP ** 3 / (3 * E_AL * I_l),
    }
    ctot = sum(c.values())
    m_elbow = s.get("m_elbow", 0.35 if s["worm"] else 0.0)    # Masse am Ellbogen (Motor, Getriebe)
    m_eff = 1.15 + 0.5 + m_l * 0.6 / 3 + m_elbow * (0.3 / R_TYP) ** 2
    f = math.sqrt(1 / (ctot * m_eff)) / 2 / math.pi
    w = 2 * math.pi * f
    zeta = s["zeta"]
    t_plain = math.log(50) / (zeta * w)
    t_shaped = 1 / (2 * f) + math.log(0.075 / 0.02) / (zeta * w)   # ZV-Shaper: Rest ca. 7,5 % bei 10 % Frequenzfehler
    return c, ctot, f, t_plain, t_shaped

BASE = dict(glied="4040", i=20, belt="GT2 6 mm Glasfaser", worm=False, saeule="4080", clamp=False, zeta=0.03)
STAGES = [
    ("S1 Bruecke, Glieder 4040, J1/J2 1:20, GT2 6 mm", {}),
    ("S2 + Uebersetzung 1:30", dict(i=30)),
    ("S3 + Riemen AT5 16 mm Stahlcord", dict(i=30, belt="AT5 16 mm Stahlcord")),
    ("S4 + Glied Rechteckrohr, Saeule 8080", dict(i=30, belt="AT5 16 mm Stahlcord", glied="Rechteckrohr 80x40x3 liegend", saeule="8080")),
    ("S5 + aktive Daempfung (Regelung ueber Abtriebsgeber)", dict(i=30, belt="AT5 16 mm Stahlcord", glied="Rechteckrohr 80x40x3 liegend", saeule="8080", zeta=0.08)),
    ("S6 + Klemmung J1/J2 bei der Aufnahme", dict(i=30, belt="AT5 16 mm Stahlcord", glied="Rechteckrohr 80x40x3 liegend", saeule="8080", zeta=0.08, clamp=True)),
    ("Alt. zu S3: Schnecke an J1/J2, J2-Motor am Ellbogen", dict(i=30, worm=True, glied="Rechteckrohr 80x40x3 liegend", saeule="8080")),
    ("Nur Riemen-Vergleich: S2 mit HTD 3M 15 mm", dict(i=30, belt="HTD 3M 15 mm Glasfaser")),
    # Zahnrad-Variante (arm_sensor_zahnrad.py): Kaufzahnraeder 1:30, J2-Getriebe am Ellbogen, gedruckte Glieder
    ("G1 Zahnrad 1:30, Glieder PETG, Stahlrad J2 (1,5 kg Ellbogen)", dict(gears=True, glied="gedruckt PETG 100x60x4", saeule="8080", m_elbow=1.5)),
    ("G2 wie G1, Glieder PA-CF", dict(gears=True, glied="gedruckt PA-CF 100x60x4", saeule="8080", m_elbow=1.5)),
    ("G3 wie G2, leichtes J2-Rad (0,8 kg Ellbogen)", dict(gears=True, glied="gedruckt PA-CF 100x60x4", saeule="8080", m_elbow=0.8)),
    ("G4 wie G3 + Klemmung J1/J2 bei der Aufnahme", dict(gears=True, glied="gedruckt PA-CF 100x60x4", saeule="8080", m_elbow=0.8, clamp=True)),
]

PARTS = ("Fuss", "Saeule", "Antrieb J1", "Antrieb J2", "Glieder")
rows = []
print("%-52s | %s | %7s %5s %7s %7s" % ("Stufe", " ".join("%10s" % p for p in PARTS), "um/N", "Hz", "t ohne", "t IS"))
for name, ch in STAGES:
    s = dict(BASE); s.update(ch)
    c, ctot, f, t0, t1 = evaluate(s)
    rows.append([name] + ["%.1f" % (c[p] * 1e6) for p in PARTS] + ["%.1f" % (ctot * 1e6), "%.0f" % f, "%.2f" % t0, "%.2f" % t1])
    print("%-52s | %s | %7.1f %5.0f %7.2f %7.2f" % (name, " ".join("%10.1f" % (c[p] * 1e6) for p in PARTS), ctot * 1e6, f, t0, t1))
print("um/N: Nachgiebigkeit am Kopf. t ohne: Beruhigung auf 2 %, t IS: mit Input Shaping (ZV).")
print("Zahnrad-Getriebe am Gelenk: J1 %.1f kNm/rad, J2 %.1f kNm/rad (Motor allein 1:30: %.1f)"
      % (gear_drive("J1") / 1e3, gear_drive("J2") / 1e3, STEP_K * 900 / 1e3))
b1, b2 = backlash_mm()
print("Umkehrspiel am Kopf ohne Gegenmassnahme (%.2f mm Flankenspiel je Eingriff): J1 %.2f mm, J2 %.2f mm"
      % (BACKLASH * 1000, b1, b2))
print("Riemen allein am Gelenk, 1:20 GT2: J1 %.0f Nm/rad, J2 %.0f Nm/rad (Motor allein %.0f)"
      % (belt_drive(20, "GT2 6 mm Glasfaser", 0.10), belt_drive(20, "GT2 6 mm Glasfaser", 0.30), STEP_K * 400))

here = os.path.dirname(os.path.abspath(__file__))
out = os.path.normpath(os.path.join(here, "..", "..", "docs", "analysis", "arm_sensor_vergleich.csv"))
os.makedirs(os.path.dirname(out), exist_ok=True)
with open(out, "w", encoding="utf-8") as fh:
    fh.write("Stufe;" + ";".join(PARTS) + ";gesamt_um_N;f_Hz;t_ohne_s;t_IS_s\n")
    for r in rows:
        fh.write(";".join(r) + "\n")
print("Tabelle: %s" % out)
