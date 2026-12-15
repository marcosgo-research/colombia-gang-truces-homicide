"""Extorsion con los donantes de homicidio (como src/treguas.py) y series mensuales de las tres ciudades."""
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "results/verificacion_v2")
from r01_reproducir import DON, FIN, INI, correr, e, eps_final, eps_inicio, h

for et, eps in [("inicio extorsion (don. homicidio)", eps_inicio(INI)), ("final extorsion (don. homicidio)", eps_final(FIN))]:
    print(correr(e, eps, etiqueta=et)[0])
S = h[["76109", "27001", "BAQ", "ABURRA"]].copy()
S["DON"] = h[DON].sum(1)
S = S.loc["2020-01":"2026-10"]
S.to_csv("results/verificacion_v2/series_homicidio.csv")
pd.set_option("display.max_rows", 200)
print(S.to_string())
