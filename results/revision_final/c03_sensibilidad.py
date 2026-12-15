"""Sensibilidades no informadas en el articulo. Reutiliza c01_cifras (codigo propio, no src/)."""
import contextlib, io, itertools, sys
import numpy as np
sys.path.insert(0, "results/revision_final")
with contextlib.redirect_stdout(io.StringIO()):
    from c01_cifras import *
w = lambda u, a, b, c, d: (u, (P(a), P(b)), (P(c), P(d)))
Q0, A0 = ep([BASE[1]])[0], ep([BASE[2]])[0]
# Vigencia de Buenaventura segun fecha de ruptura alternativa
for fin in ("2022-12", "2023-01", "2023-02", "2023-03", "2023-04"):
    ex(h, [w("76109", "2022-10", fin, "2020-10", "2022-09"), w("27001", "2023-01", "2024-08", "2021-01", "2022-12"), A0], f"vigor, Bna hasta {fin}")
# agregado: suma de observados / suma de esperados, con aleatorizacion exacta (pesos fijos = esperados reales)
E3 = ep(BASE)
esp = np.array([h.loc[x[1][0]:x[1][1], x[0]].sum() / np.exp(lr(h, *x)) for x in E3])
W = esp / esp.sum()
b = np.array([lr(h, *x) for x in E3]); T = np.array([[lr(h, c, *x[1:]) for x in E3] for c in DON])
PE = np.array(list(itertools.permutations(range(len(DON)), 3)))
for nom, f in [("log ponderado", lambda M: M @ W), ("cociente de totales", lambda M: np.log(np.exp(M) @ W))]:
    e0 = f(b); s = f(np.column_stack([T[PE[:, j], j] for j in range(3)])); pc = lambda v: 100 * (np.exp(v) - 1)
    print(f"{nom}: {pc(e0):.1f} IC90 [{pc(e0-np.quantile(s,.95)):.1f},{pc(e0-np.quantile(s,.05)):.1f}] p1={(1+(s<=e0).sum())/(len(s)+1):.4f} p2={(1+(abs(s)>=abs(e0)).sum())/(len(s)+1):.4f}")
print("pesos", W.round(3))
# 2023 en Barranquilla: la ventana posterior empieza cuando el cese ya habia terminado
print("BAQ 2023-07..2024-05", {str(k): int(v) for k, v in h.BAQ["2023-07":"2024-05"].items()})
ex(h, [w("BAQ", "2023-08", "2023-08", "2021-08", "2023-07")], "BAQ solo agosto 2023")
ex(h, [w("BAQ", "2023-12", "2024-01", "2021-12", "2023-11")], "BAQ dic23-ene24 (vigencia)")
ex(h, ep(BASE[:2]), "Bna+Quibdo")
# renovada Quibdo: solo meses en vigor (ene-mar 2025)
ex(h, [w("27001", "2025-01", "2025-03", "2023-01", "2024-12")], "Quibdo renov 3m en vigor")
# archivo jul-2025 vs hoy en todo 2022-2024 nacional
import pandas as pd
o = pd.read_csv("data/raw/homicidio_2025-07-22.csv", dtype=str); o["c"] = o.CANTIDAD.astype(int)
o["m"] = pd.to_datetime(o["FECHA HECHO"], format="%d/%m/%Y").dt.to_period("M")
a, bb = o.groupby("m").c.sum()["2003-01":"2024-12"], H.groupby("m").c.sum()["2003-01":"2024-12"]
print("dif nacional 2003-2024 (meses distintos):", int((a != bb).sum()), "| 2025:", (100 * (H.groupby("m").c.sum()["2025-01":"2025-06"] / o.groupby("m").c.sum()["2025-01":"2025-06"] - 1)).round(2).to_dict())
s = T[PE[:, 0], 0] * W[0] + T[PE[:, 1], 1] * W[1] + T[PE[:, 2], 2] * W[2]
print("p exacto del log ponderado:", (1 + (s <= b @ W).sum()) / (len(s) + 1))
