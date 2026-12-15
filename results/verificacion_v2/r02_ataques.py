"""(2) Ataques al resultado de inicio. Todo con enumeracion exacta salvo donde se dice."""
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "results/verificacion_v2")
from base import IX, MESES, donantes, exacta, lror, pct, rango, tabla

h, nom, dep, _ = tabla("homicidio")
cols = list(h.columns)
X = h.to_numpy(float)
C = lambda u: cols.index(u)
DON = donantes(h)
INI = [("76109", "2022-10"), ("27001", "2023-01"), ("BAQ", "2025-09")]
out = []


def eps_ini(lst, L=5, K=24):
    return [(u, rango(IX[m], L), rango(IX[m], -K)) for u, m in lst]


def test(et, eps, don=DON, est_fn=lror, w=None):
    di = [C(c) for c in don]
    b = np.array([est_fn(X, cols, C(u), di, win, pre) for u, win, pre in eps])
    T = np.array([[est_fn(X, cols, j, di, win, pre) for _, win, pre in eps] for j in di])
    us = list(dict.fromkeys(x[0] for x in eps))
    ix = [us.index(x[0]) for x in eps]
    est, s, pb, p2, pa = exacta(b, T, ix, w)
    r = dict(analisis=et, n_don=len(don), cambio=round(pct(est), 1), p_baja=round(pb, 4), p_2c=round(p2, 4),
             ciudades="; ".join(f"{u} {pct(v):+.0f}%" for (u, _, _), v in zip(eps, b)))
    out.append(r)
    print(r)
    return b, T


# --- A. Pre-tendencia y regresion a la media ---
def lror_trend(X, cols, j, don_idx, win, pre, eps=0.5):
    """log-cociente ciudad/pool con tendencia lineal ajustada en el previo (MCO ponderado por precision),
    extrapolada a la ventana."""
    o = [c for c in don_idx if c != j]
    u = X[:, j]
    p = X[:, o].sum(1)
    t = np.arange(len(u))
    yp = np.log((u[pre] + eps) / (p[pre] + eps))
    wt = 1 / (1 / (u[pre] + eps) + 1 / (p[pre] + eps))
    A = np.vstack([np.ones(len(pre)), t[pre]]).T
    coef = np.linalg.lstsq(A * np.sqrt(wt)[:, None], yp * np.sqrt(wt), rcond=None)[0]
    pred = coef[0] + coef[1] * t[win]
    obs = np.log((u[win].sum() + eps) / (p[win].sum() + eps))
    return obs - np.log(np.exp(pred).mean())


print("\n== A. pre-tendencia / RTM ==")
test("principal (reproduccion)", eps_ini(INI))
test("tendencia lineal 24m extrapolada", eps_ini(INI), est_fn=lror_trend)
for K in (6, 12, 36):
    test(f"previo {K}m", eps_ini(INI, K=K))
eps_gap = [(u, rango(IX[m], 5), rango(IX[m] - 6, -18)) for u, m in INI]
test("previo 18m que termina 6m antes (hueco)", eps_gap)
test("Buenaventura desde sep-2022", eps_ini([("76109", "2022-09")] + INI[1:]))
for s in (6, 8, 12, 18, 24):
    test(f"fecha falsa {s} meses antes", eps_ini([(u, str(pd.Period(m, 'M') - s)) for u, m in INI]))
print("\ncociente ciudad/pool x1000 por bloques de 6 meses (-24..-19, ..., -6..-1) y ventana (0..4)")
pool = X[:, [C(c) for c in DON]].sum(1)
for u, m in INI:
    i = IX[m]
    bl = [(i - 6 * k, i - 6 * (k - 1)) for k in range(4, 0, -1)] + [(i, i + 5)]
    print(nom[u], [round(1000 * X[a:b, C(u)].sum() / pool[a:b].sum(), 1) for a, b in bl])

print("\n== B. por ciudad (31 donantes, misma fecha) ==")
for x in INI:
    test("solo " + x[0], eps_ini([x]))

print("\n== C. umbral de donantes ==")
for u in (3, 4, 7, 10, 15):
    test(f"umbral {u}/mes", eps_ini(INI), don=donantes(h, u))
base = h.loc["2015-01":"2025-08"].sum()
top = [c for c in base.sort_values(ascending=False).index if c not in {"76109", "27001", "BAQ", "ABURRA"} and not c.startswith("08")]
test("30 con mas homicidios 2015-2025", eps_ini(INI), don=top[:30])
test("50 con mas homicidios 2015-2025", eps_ini(INI), don=top[:50])

print("\n== D. contaminacion de donantes ==")
CF = {"05154", "19698", "52835", "54810", "76364", "47980", "68081"}
print("excluidos:", [nom.get(c) for c in CF])
test("sin donantes con GAO en cese al fuego 2023", eps_ini(INI), don=[c for c in DON if c not in CF])
VC = [c for c in DON if c[:2] in ("76", "19", "52")]
test("sin Valle, Cauca y Narino", eps_ini(INI), don=[c for c in DON if c not in VC])
for c in ("11001", "76001"):
    test(f"sin {nom[c]}", eps_ini(INI), don=[d for d in DON if d != c])
i = IX["2023-01"]
print("pool donantes ene-may 2023 vs 24m previos:", round(pct(np.log(pool[i:i + 5].mean() / pool[i - 24:i].mean())), 1), "%")
pg = X[:, [C(c) for c in CF]].sum(1)
print("donantes con GAO ene-may 2023 vs 24m previos:", round(pct(np.log(pg[i:i + 5].mean() / pg[i - 24:i].mean())), 1), "%")

print("\n== E. heterogeneidad de ruido ==")


def zstat(X, cols, j, don_idx, win, pre, eps=0.5):
    o = [c for c in don_idx if c != j]
    uw, up = X[win, j].sum() + eps, X[pre, j].sum() + eps
    ow, op = X[np.ix_(win, o)].sum() + eps, X[np.ix_(pre, o)].sum() + eps
    return lror(X, cols, j, don_idx, win, pre) / np.sqrt(1 / uw + 1 / up + 1 / ow + 1 / op)


test("z de Poisson (log RoR / EE), media", eps_ini(INI), est_fn=zstat)
eps = eps_ini(INI)
for u, win, pre in eps:
    print(nom[u], "obs ventana", int(X[win, C(u)].sum()), "media previa/mes", round(X[pre, C(u)].mean(), 1))
bm = h.loc["2020-01":"2025-12"].mean()
di = [C(c) for c in DON]
b = np.array([lror(X, cols, C(u), di, win, pre) for u, win, pre in eps])
grupos = {"76109": [c for c in DON if 7 <= bm[c] <= 25], "27001": [c for c in DON if 7 <= bm[c] <= 25],
          "BAQ": [c for c in DON if bm[c] >= 13]}
print({k: [nom[c] for c in v] for k, v in grupos.items()})
P = [np.array([lror(X, cols, C(c), di, win, pre) for c in grupos[u]]) for u, win, pre in eps]
S = np.array(np.meshgrid(*P, indexing="ij")).reshape(3, -1).mean(0)
est = b.mean()
r = dict(analisis="estratificada por tamano", n_don=None, cambio=round(pct(est), 1),
         p_baja=round((S <= est).mean(), 4), p_2c=round((np.abs(S) >= abs(est)).mean(), 4), ciudades=f"{len(S)} asignaciones")
out.append(r)
print(r)
for (u, _, _), v, pl in zip(eps, b, P):
    print(nom[u], f"{pct(v):+.1f}%", "rango", int((pl <= v).sum()) + 1, "de", len(pl) + 1,
          "placebos min/max", round(pct(pl.min())), round(pct(pl.max())))

print("\n== F. inicios posteriores ==")
LAT = [("76109", "2023-09"), ("27001", "2025-01"), ("ABURRA", "2022-09")]
test("tres inicios posteriores/otros (previo 24m)", eps_ini(LAT))
test("seis inicios (previo 24m)", eps_ini(INI + LAT))
test("cinco inicios con disputa (previo 24m)", eps_ini(INI + LAT[:2]))

print("\n== G. ventanas ==")
for L in (1, 2, 3, 5, 9, 12):
    test(f"ventana {L}m", eps_ini(INI, L=L))
test("12m dentro de tregua (BAQ 5m)", eps_ini(INI[:2], L=12) + eps_ini(INI[2:], L=5))

pd.DataFrame(out).to_csv("results/verificacion_v2/r02_ataques.csv", index=False)
