"""Homicidios en el resto del Atlántico durante la tregua de Barranquilla (septiembre de 2025 a enero de 2026).

La prueba estaba en el plan (docs/plan_investigacion.md, sección 5, punto 5) y se hizo en el primer análisis
(results/estimaciones.csv), pero la versión 1.0 del artículo no la mencionó. Aquí se repite de dos maneras:
  A) con el estimador y los 31 municipios de comparación del artículo (src/final.py);
  B) frente a la tendencia propia de la zona. Esta parte es exploratoria: se añadió después de ver los totales.
El resto del Chocó, alrededor de Quibdó, tampoco estaba en el plan y se incluye como contraste.

Uso, desde la raíz: uv run --locked python src/resto_atlantico.py
Escribe results/resto_atlantico.csv, results/resto_atlantico_tendencia.csv y results/resto_atlantico_anual.csv
"""
import sys

import numpy as np
import pandas as pd

from final import BASE, DON, M, Q, h, lr

sys.stdout.reconfigure(encoding="utf-8")
ATL = [c for c in h if c.startswith("08")]  # sin el área metropolitana, que en el panel es la unidad BAQ
CHO = [c for c in h if c.startswith("27") and c != Q]
p = h.copy()
p["ATL_RESTO"], p["CHO_RESTO"] = h[ATL].sum(axis=1), h[CHO].sum(axis=1)
p["ATL_TODO"] = p["ATL_RESTO"] + p["BAQ"]
pc = lambda v: 100 * (np.exp(v) - 1)


def fila(nombre, u, inicio, previo):
    t = M(inicio)
    win, pre = (t, t + 4), (t - previo, t - 1)
    est = lr(p, u, win, pre)
    placebo = np.array([lr(p, d, win, pre) for d in DON])
    obs = int(p.loc[win[0]:win[1], u].sum())
    n = len(DON) + 1
    return dict(analisis=nombre, inicio=inicio, meses_previos=previo, observados=obs, esperados=round(obs / np.exp(est), 1),
                cambio_pct=round(pc(est), 1), placebos_con_aumento_igual_o_mayor=int((placebo >= est).sum()), placebos=len(DON),
                p_aumento=round((1 + (placebo >= est).sum()) / n, 4), p_2c=round((1 + (abs(placebo) >= abs(est)).sum()) / n, 4))


A = [fila(f"Resto del Atlántico, previo de {k} meses", "ATL_RESTO", BASE["BAQ"], k) for k in (24, 6, 12, 36)]
A += [fila("Área metropolitana, previo de 24 meses", "BAQ", BASE["BAQ"], 24),
      fila("Todo el Atlántico, previo de 24 meses", "ATL_TODO", BASE["BAQ"], 24),
      fila("Resto del Atlántico, fecha falsa un año antes", "ATL_RESTO", "2024-09", 24),
      fila("Resto del Chocó, previo de 24 meses", "CHO_RESTO", BASE[Q], 24)]
A = pd.DataFrame(A)
A.to_csv("results/resto_atlantico.csv", index=False)
print(len(ATL), "municipios en el resto del Atlántico;", len(CHO), "en el resto del Chocó")
print(A.to_string(index=False))


def poisson(y, X):
    """Regresión de Poisson por mínimos cuadrados iterados; devuelve coeficientes, covarianza y dispersión."""
    b = np.r_[np.log(y.mean() + 0.1), np.zeros(X.shape[1] - 1)]
    for _ in range(50):
        m = np.exp(X @ b)
        b = b + np.linalg.solve(X.T @ (X * m[:, None]), X.T @ (y - m))
    m = np.exp(X @ b)
    return b, np.linalg.inv(X.T @ (X * m[:, None])), max(1, ((y - m) ** 2 / m).sum() / (len(y) - X.shape[1]))


rng = np.random.default_rng(1)
s = p["ATL_RESTO"]
B = []
for ini in ("2020-01", "2021-01", "2022-01", "2023-01", "2024-01"):
    y = s[ini:"2025-08"].to_numpy(float)
    f = lambda i, j: np.c_[np.ones(j - i), np.arange(i, j) / 12]
    n = len(y)
    b, C, phi = poisson(y, f(0, n))
    sorteos = rng.multivariate_normal(b, C * phi, 20000)
    for periodo, i, j, d, a in (("tregua, sep. 2025 a ene. 2026", n, n + 5, "2025-09", "2026-01"),
                                ("después, feb. a ago. 2026", n + 5, n + 12, "2026-02", "2026-08")):
        media = np.exp(sorteos @ f(i, j).T).sum(axis=1)
        # binomial negativa con varianza phi veces la media; con phi = 1 equivale a Poisson
        sim = rng.negative_binomial(np.maximum(media / max(phi - 1, 1e-3), 1e-6), 1 / max(phi, 1.001))
        obs = int(s[d:a].sum())
        B.append(dict(tendencia_desde=ini, periodo=periodo, crecimiento_anual_pct=round(pc(b[1]), 1), dispersion=round(phi, 2),
                      observados=obs, esperados=round(np.exp(f(i, j) @ b).sum(), 1), ic90_inf=int(np.quantile(sim, 0.05)),
                      ic90_sup=int(np.quantile(sim, 0.95)), p_aumento=round(float((sim >= obs).mean()), 3)))
B = pd.DataFrame(B)
B.to_csv("results/resto_atlantico_tendencia.csv", index=False)
print(B.to_string(index=False))

anual = pd.DataFrame({"enero_a_agosto": {a: int(s[f"{a}-01":f"{a}-08"].sum()) for a in range(2020, 2027)},
                      "septiembre_a_enero_siguiente": {a: int(s[f"{a}-09":f"{a + 1}-01"].sum()) for a in range(2020, 2026)}})
anual.index.name = "anio"
anual = anual.astype("Int64")
anual.to_csv("results/resto_atlantico_anual.csv")
print(anual.to_string())
