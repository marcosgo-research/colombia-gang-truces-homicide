"""(2b) Treguas firmadas en respuesta a la violencia: placebos con inicios en cualquier mes, en ciudades de comparacion
con una trayectoria previa parecida. Tambien: nulo con todas las fechas (no solo las tres fechas reales)."""
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "results/verificacion_v2")
from base import IX, MESES, donantes, pct, tabla

h, nom, _, _ = tabla("homicidio")
cols = list(h.columns)
X = h.to_numpy(float)
DON = donantes(h)
di = [cols.index(c) for c in DON]
POOL = X[:, di].sum(1)
cs = np.vstack([np.zeros(X.shape[1]), np.cumsum(X, 0)])
cp = np.concatenate([[0], np.cumsum(POOL)])
E = 0.5


def s(c, a, b):  # suma meses [a, b)
    return (cs[b, c] - cs[a, c]) if c is not None else None


def feats(c, m, in_pool):
    """y: log RoR 5m vs 24m previos; f6: ultimos 6 vs 18 anteriores; pk: max bloque de 6 en el previo vs media previa."""
    u = lambda a, b: cs[b, c] - cs[a, c]
    p = lambda a, b: (cp[b] - cp[a]) - (u(a, b) if in_pool else 0)
    r = lambda a, b: np.log((u(a, b) + E) / (p(a, b) + E))
    y = r(m, m + 5) - r(m - 24, m)
    f6 = r(m - 6, m) - r(m - 24, m - 6)
    blocks = [r(m - 24 + 6 * k, m - 18 + 6 * k) for k in range(4)]
    pk = max(blocks) - r(m - 24, m)
    size = u(m - 24, m) / 24
    return y, f6, pk, size


rows = []
for c in di:
    for m in range(IX["2017-01"], IX["2026-04"] + 1):
        rows.append((cols[c], MESES[m], *feats(c, m, True)))
D = pd.DataFrame(rows, columns=["u", "mes", "y", "f6", "pk", "size"])
TR = [("76109", "2022-10"), ("27001", "2023-01"), ("BAQ", "2025-09")]
tr = pd.DataFrame([(u, m, *feats(cols.index(u), IX[m], False)) for u, m in TR], columns=D.columns)
print(tr.round(3).to_string())
b = tr.y.to_numpy()
est = b.mean()
print("estimacion conjunta", round(pct(est), 1))

rng = np.random.default_rng(1)
res = []


def nulo(nombre, sets, n=200000):
    draws = np.column_stack([rng.choice(sv, n) for sv in sets]).mean(1)
    r = dict(nulo=nombre, tamanos=[len(x) for x in sets], media_nulo=round(pct(draws.mean()), 1),
             p_baja=round((draws <= est).mean(), 4), p_2c=round((np.abs(draws - 0) >= abs(est)).mean(), 4),
             p_baja_centrado=None)
    res.append(r)
    print(r)


def estrato(u):
    sz = tr.loc[tr.u == u, "size"].iloc[0]
    return D[(D["size"] >= sz / 2) & (D["size"] <= sz * 2)] if u != "BAQ" else D[D["size"] >= 13]


# 1) todas las fechas, ciudades de tamano parecido
nulo("todas las fechas 2017-2026, tamano parecido", [estrato(u).y.to_numpy() for u, _ in TR])
# 2) condicionado a trayectoria previa parecida (f6 y pk dentro de +-0.15) y tamano
sets = []
for _, t in tr.iterrows():
    S = estrato(t.u)
    S = S[(abs(S.f6 - t.f6) <= 0.15) & (abs(S.pk - t.pk) <= 0.15)]
    print(t.u, "vecinos", len(S), "de", S.u.nunique(), "ciudades; media y", round(pct(S.y.mean()), 1), "mediana", round(pct(S.y.median()), 1))
    sets.append(S.y.to_numpy())
nulo("trayectoria previa parecida (f6, pk +-0.15) y tamano", sets)
# 3) regresion: y ~ f6 + pk por estrato de tamano, efecto ajustado = y_tratado - prediccion
adj = []
for _, t in tr.iterrows():
    S = estrato(t.u)
    A = np.column_stack([np.ones(len(S)), S.f6, S.pk])
    co = np.linalg.lstsq(A, S.y.to_numpy(), rcond=None)[0]
    pred = co @ [1, t.f6, t.pk]
    adj.append(t.y - pred)
    print(t.u, "coef (const, f6, pk)", co.round(3), "prediccion", round(pct(pred), 1), "efecto ajustado", round(pct(t.y - pred), 1))
print("efecto conjunto ajustado por trayectoria", round(pct(np.mean(adj)), 1))
# 4) inicios tras un pico: el peor caso, placebos solo de meses cuyo pk esta en el cuartil superior
sets = [estrato(u).query("pk >= pk.quantile(0.75)").y.to_numpy() for u, _ in TR]
nulo("solo inicios tras un pico (pk en el cuartil superior)", sets)
pd.DataFrame(res).to_csv("results/verificacion_v2/r03_inicio_endogeno.csv", index=False)
