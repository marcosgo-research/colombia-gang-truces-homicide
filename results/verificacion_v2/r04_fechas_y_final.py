"""(3) Consecuencias de las fechas verificadas en la web: ventanas mientras la tregua seguia, final omitido de Buenaventura
(ruptura abril 2023), donantes del cese al fuego nacional (ACSN, AGC), y sensibilidad a quitar un donante."""
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "results/verificacion_v2")
from base import IX, donantes, exacta, lror, pct, rango, tabla

h, nom, _, _ = tabla("homicidio")
cols = list(h.columns)
X = h.to_numpy(float)
C = cols.index
DON = donantes(h)
out = []


def ep(u, w0, w1, p0, p1):
    return (u, np.arange(IX[w0], IX[w1] + 1), np.arange(IX[p0], IX[p1] + 1))


def test(et, eps, don=DON, quiet=False):
    di = [C(c) for c in don]
    b = np.array([lror(X, cols, C(u), di, win, pre) for u, win, pre in eps])
    T = np.array([[lror(X, cols, j, di, win, pre) for _, win, pre in eps] for j in di])
    us = list(dict.fromkeys(x[0] for x in eps))
    ix = [us.index(x[0]) for x in eps]
    est, s, pb, p2, pa = exacta(b, T, ix)
    r = dict(analisis=et, n_don=len(don), cambio=round(pct(est), 1), p_baja=round(pb, 4), p_2c=round(p2, 4), p_alta=round(pa, 4),
             ciudades="; ".join(f"{u} {pct(v):+.0f}%" for (u, _, _), v in zip(eps, b)))
    if not quiet:
        out.append(r)
        print(r)
    return r


INI = [ep("76109", "2022-10", "2023-02", "2020-10", "2022-09"), ep("27001", "2023-01", "2023-05", "2021-01", "2022-12"),
       ep("BAQ", "2025-09", "2026-01", "2023-09", "2025-08")]
test("principal", INI)
# ventanas solo mientras la tregua seguia en vigor (fechas verificadas)
VIG = [ep("76109", "2022-10", "2023-03", "2020-10", "2022-09"), ep("27001", "2023-01", "2024-08", "2021-01", "2022-12"),
       ep("BAQ", "2025-09", "2026-01", "2023-09", "2025-08")]
test("toda la vigencia (BUN oct22-mar23, QUI ene23-ago24, BAQ sep25-ene26)", VIG)
# final: principal y anadiendo la ruptura de la 1.a tregua de Buenaventura (abril 2023; 2.a tregua 4 ago 2023)
FIN = [ep("76109", "2025-02", "2025-06", "2024-09", "2025-01"), ep("27001", "2024-09", "2024-11", "2024-04", "2024-08"),
       ep("BAQ", "2026-02", "2026-06", "2025-09", "2026-01")]
test("FINAL principal", FIN)
B1 = ep("76109", "2023-04", "2023-07", "2022-11", "2023-03")
test("FINAL + ruptura Buenaventura abr-2023 (4m)", FIN + [B1])
test("solo ruptura Buenaventura abr-2023", [B1])
# donantes expuestos al cese al fuego nacional de 2023: ACSN (Santa Marta, Cienaga, Zona Bananera), AGC, EMC, ELN
EXP = {"47001", "47189", "47980", "05154", "23001", "70001", "19698", "52835", "54810", "76364", "68081", "19001"}
print("excluidos:", [nom[c] for c in EXP if c in DON])
test("sin donantes expuestos a ceses nacionales 2023", INI, don=[c for c in DON if c not in EXP])
# quitar un donante cada vez
rs = []
for c in DON:
    r = test("", INI, don=[d for d in DON if d != c], quiet=True)
    rs.append((nom[c], r["cambio"], r["p_baja"]))
rs = pd.DataFrame(rs, columns=["sin", "cambio", "p_baja"])
print("quitar un donante: cambio", rs.cambio.min(), "a", rs.cambio.max(), "; p_baja", rs.p_baja.min(), "a", rs.p_baja.max())
print(rs.sort_values("p_baja").tail(3).to_string())
pd.DataFrame(out).to_csv("results/verificacion_v2/r04_fechas_y_final.csv", index=False)
