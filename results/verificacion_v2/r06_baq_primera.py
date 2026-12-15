"""Regla del plan 'primera tregua de cada ciudad' aplicada a Barranquilla: cese de los jefes de ambas bandas del 4 ago 2023
(primer mes completo sep-2023) y cese de Los Costenos del 13 dic 2023 (primer mes ene-2024)."""
import sys

import numpy as np

sys.path.insert(0, "results/verificacion_v2")
from base import IX, donantes, exacta, lror, pct, rango, tabla

h, nom, _, _ = tabla("homicidio")
cols = list(h.columns)
X = h.to_numpy(float)
DON = donantes(h)
di = [cols.index(c) for c in DON]


def run(et, lst):
    eps = [(u, rango(IX[m], 5), rango(IX[m], -24)) for u, m in lst]
    b = np.array([lror(X, cols, cols.index(u), di, w, p) for u, w, p in eps])
    T = np.array([[lror(X, cols, j, di, w, p) for _, w, p in eps] for j in di])
    us = list(dict.fromkeys(x[0] for x in eps))
    est, s, pb, p2, _ = exacta(b, T, [us.index(x[0]) for x in eps])
    print(et, f"{pct(est):+.1f}%", "p_baja", round(pb, 4), "p_2c", round(p2, 4), [f"{u} {m} {pct(v):+.0f}%" for (u, m), v in zip(lst, b)])


run("BAQ primera tregua ago-2023", [("76109", "2022-10"), ("27001", "2023-01"), ("BAQ", "2023-09")])
run("BAQ cese dic-2023", [("76109", "2022-10"), ("27001", "2023-01"), ("BAQ", "2024-01")])
