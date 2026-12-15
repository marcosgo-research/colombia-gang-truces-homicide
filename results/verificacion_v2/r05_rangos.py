"""Rango de cada ciudad tratada entre los 31 placebos a su fecha (p de Fisher = rango/32), y placebos mas extremos."""
import sys

import numpy as np

sys.path.insert(0, "results/verificacion_v2")
from base import IX, donantes, lror, pct, rango, tabla

h, nom, _, _ = tabla("homicidio")
cols = list(h.columns)
X = h.to_numpy(float)
DON = donantes(h)
di = [cols.index(c) for c in DON]
for u, m in [("76109", "2022-10"), ("27001", "2023-01"), ("BAQ", "2025-09"), ("76109", "2023-09"), ("27001", "2025-01")]:
    win, pre = rango(IX[m], 5), rango(IX[m], -24)
    b = lror(X, cols, cols.index(u), di, win, pre)
    pl = sorted((lror(X, cols, j, di, win, pre), cols[j]) for j in di)
    r = 1 + sum(v <= b for v, _ in pl)
    print(nom[u], m, f"{pct(b):+.1f}%", f"rango {r}/32 -> p_baja Fisher {r/32:.3f}",
          "| 3 placebos mas bajos:", [(nom[c], round(pct(v))) for v, c in pl[:3]])
