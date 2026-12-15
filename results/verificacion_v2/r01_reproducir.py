"""(1) Reproduccion del resultado v2 desde los CSV crudos, con enumeracion exacta de la aleatorizacion."""
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "results/verificacion_v2")
from base import IX, MESES, donantes, exacta, lror, pct, rango, tabla

h, nom, dep, H = tabla("homicidio")
e, _, _, _ = tabla("extorsion")
DON = donantes(h)
print("donantes:", len(DON))
print("; ".join(f"{nom[c]} ({dep[c][:6]}) {h.loc['2020-01':'2025-12', c].mean():.1f}" for c in DON))
INI = [("76109", "2022-10"), ("27001", "2023-01"), ("BAQ", "2025-09")]
FIN = [("76109", "2025-02", 5), ("27001", "2024-09", 3), ("BAQ", "2026-02", 5)]


def eps_inicio(lst, L=5, K=24):
    return [(u, rango(IX[m], L), rango(IX[m], -K)) for u, m in lst]


def eps_final(lst):
    return [(u, rango(IX[m], L), rango(IX[m], -5)) for u, m, L in lst]


def correr(t, eps, don=None, w=None, etiqueta=""):
    don = DON if don is None else don
    cols = list(t.columns)
    X = t.to_numpy(float)
    di = [cols.index(c) for c in don]
    b = np.array([lror(X, cols, cols.index(u), di, win, pre) for u, win, pre in eps])
    T = np.array([[lror(X, cols, j, di, win, pre) for _, win, pre in eps] for j in di])
    us = list(dict.fromkeys(x[0] for x in eps))
    ix = [us.index(x[0]) for x in eps]
    est, s, pb, p2, pa = exacta(b, T, ix, w)
    obs = [int(t.iloc[win][u].sum()) for u, win, _ in eps]
    return dict(analisis=etiqueta, cambio=round(pct(est), 1), p_baja=round(pb, 4), p_2c=round(p2, 4), p_alta=round(pa, 4),
                n_asig=len(s), ciudades="; ".join(f"{u} {pct(v):+.1f}% (obs {o})" for (u, _, _), v, o in zip(eps, b, obs))), b, T


if __name__ == "__main__":
    R = []
    for et, t, eps in [("INICIO homicidio", h, eps_inicio(INI)), ("FINAL homicidio", h, eps_final(FIN)),
                       ("inicio sin Buenaventura", h, eps_inicio(INI[1:])), ("inicio sin Quibdo", h, eps_inicio([INI[0], INI[2]])),
                       ("inicio sin BAQ", h, eps_inicio(INI[:2])), ("inicio ventana 12m", h, eps_inicio(INI, 12)),
                       ("inicio extorsion", e, eps_inicio(INI)), ("final extorsion", e, eps_final(FIN))]:
        r, b, T = correr(t, eps, donantes(e) if t is e else None, etiqueta=et)
        R.append(r)
    D = pd.DataFrame(R)
    print(D.to_string())
    D.to_csv("results/verificacion_v2/r01_reproduccion.csv", index=False)
