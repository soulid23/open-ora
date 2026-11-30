# open-ora | cad/analysis/sensor_bogen.py | v1 (2026-11-30, Entwurf ADR 0013)
# "Sensorbogen": Kugelkoordinaten-Roboter mit festem Zielpunkt (Remote Center of Motion) auf der Tischplatte.
#   A  Azimut: Wagen auf einem C-Ring (270 Grad, Radius 400) um den Zielpunkt, Stahlcord-Riemen als Omega-Antrieb
#   E  Elevation: Wagen auf einem Viertelbogen (Radius 420, Kastenprofil), Stahlcord-Riemen als Omega-Antrieb
#   R  Abstand: Linearachse zum Zielpunkt hin (Hub 100 mm, Trapezspindel, selbsthemmend), zugleich Fokus
# Die Kamera zeigt durch die Geometrie immer auf den Zielpunkt. Messung der Position direkt am Ring und am Bogen
# (Magnetband, grosser Radius). Vergleich mit dem SCARA aus arm_sensor_vergleich.py.
# ALLE Steifigkeiten sind ANNAHMEN fuer die Groessenordnung; am Prototyp messen.

import math

E_AL = 70e9
EA_STAHLCORD = 150e3        # N, AT5 16 mm Stahlcord je Trum (wie arm_sensor_vergleich.py), ANNAHME
K_VROLLE = 2e7              # N/m je Stahl-V-Rolle auf Alu-Kante, ANNAHME
R_RING = 0.40               # m, Laufbahn Azimut
R_BOGEN = 0.42              # m, Bogenmitte
RING_SPAN = 270.0           # Grad Laenge des C-Rings (vorn 90 Grad offen)
M_HEAD = 0.5                # kg Kopf mit Reserve
M_ECAR = 0.6                # kg Elevationswagen + Linearachse
M_ARC = 1.6                 # kg Bogen + Azimutwagen + Motoren


def pose(e_deg, wd):
    """Kopfmitte: Abstand zur Azimutachse und Hoehe ueber dem Zielpunkt."""
    rh = (wd + 60) / 1000.0
    e = math.radians(e_deg)
    return rh * math.sin(e), rh * math.cos(e)


def compliance(e_deg=45.0, wd=200.0):
    r_h, h_h = pose(e_deg, wd)
    s_mid = math.radians(RING_SPAN / 2) * R_RING          # Wagen in der Mitte: beide Trume gleich lang (ungunstig)
    k_az_belt = 2 * EA_STAHLCORD / s_mid
    c = {}
    c["Azimut-Riemen"] = (r_h / R_RING) ** 2 / k_az_belt
    k_tilt = 4 * K_VROLLE * 0.075 ** 2                     # 4 Rollen, Rollenabstand 150 mm
    c["Azimutwagen (Rollen)"] = (h_h + 0.10) ** 2 / k_tilt
    I_arc = 2 * (0.040 * 0.008 ** 3 / 12 + 0.040 * 0.008 * 0.020 ** 2)   # zwei Bleche 8 x 40, Abstand 40
    L_arc = R_BOGEN * math.radians(90 - e_deg) + 0.07      # Bogenlaenge vom Fuss bis zum Wagen + Bein
    c["Bogen (quer)"] = L_arc ** 3 / (3 * E_AL * I_arc)
    s_e = R_BOGEN * math.radians(90) / 2
    c["Elevations-Riemen"] = 1 / (2 * EA_STAHLCORD / s_e) * 0.5  # Kraft nur teilweise in Bogenrichtung
    c["Elevationswagen + Linearachse"] = 0.5e-6
    c["Ring auf der Platte"] = 0.3e-6
    return c


if __name__ == "__main__":
    print("Sensorbogen: Nachgiebigkeit am Kopf fuer eine waagerechte Kraft (um/N)")
    for e in (0.0, 45.0, 75.0):
        c = compliance(e)
        tot = sum(c.values())
        f_head = math.sqrt(1 / (tot * (M_HEAD + M_ECAR))) / 2 / math.pi
        print("  Elevation %2.0f Grad: %s | gesamt %.1f um/N | Eigenfrequenz Kopf ca. %.0f Hz"
              % (e, ", ".join("%s %.2f" % (k, v * 1e6) for k, v in c.items()), tot * 1e6, f_head))
    c = compliance(45.0)
    tot = sum(c.values())
    m_all = M_HEAD + M_ECAR + M_ARC
    f_low = math.sqrt(1 / (tot * m_all)) / 2 / math.pi
    zeta = 0.03
    print("  untere Grenze (ganze bewegte Masse %.1f kg): ca. %.0f Hz, Beruhigung 2 %% ohne/mit Input Shaping %.2f / %.2f s"
          % (m_all, f_low, math.log(50) / (zeta * 2 * math.pi * f_low),
             1 / (2 * f_low) + math.log(0.075 / 0.02) / (zeta * 2 * math.pi * f_low)))
    print("Vergleich SCARA (arm_sensor_vergleich.py): Riemen S4 31 um/N / 20 Hz, Zahnrad G2 19 um/N / 21 Hz")
    res = 1e-6 / R_RING
    print("Messung am Ring: 1 um Magnetband-Aufloesung bei r = %.0f mm = %.1f urad; am Kopf (r 0,2 m) %.2f um"
          % (R_RING * 1000, res * 1e6, res * 0.2 * 1e6))
