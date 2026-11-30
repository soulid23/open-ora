# open-ora | cad/macros/arm_sensor_zahnrad.py | v1 (2026-11-30)
# Sensorarm, Variante Zahnrad: Getriebekaesten mit gekauften Stirnraedern, Wellen und Kugellagern (1:30, zwei Stufen),
# gedruckte Glieder und Gehaeuse. Startet arm_sensor.py mit DRIVE = "zahnrad", LINKS = "druck".
# Ergebnis: cad/frame/OpenORA_Sensorarm_zahnrad_druck.FCStd, docs/images/arm_sensor_konzept_zahnrad_druck_*.png,
#           bom/arm_sensor_zahnrad_druck_bom.csv
# Start in FreeCAD: exec(open(r"C:\dev\open-ora\cad\macros\arm_sensor_zahnrad.py", encoding="utf-8").read())
import os
REPO = r"C:\dev\open-ora"
exec(open(os.path.join(REPO, "cad", "macros", "arm_sensor.py"), encoding="utf-8").read(),
     {"__name__": "arm_sensor", "DRIVE": "zahnrad", "LINKS": "druck"})
