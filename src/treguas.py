"""Plan v2: treguas urbanas agrupadas, con inferencia por aleatorizacion. Ver enmienda v2 del plan."""
import contextlib
import io

import numpy as np
import pandas as pd

with contextlib.redirect_stdout(io.StringIO()):
    from analisis import E, H, PAZ, panel

ABURRA = PAZ - {"76109", "27001"}
for d in (H, E):
    d["u"] = d.u.where(~d.u.isin(ABURRA), "ABURRA")
h, e = panel(H), panel(E)
M = lambda s: pd.Period(s, "M")
TRAT = {"76109", "27001", "BAQ", "ABURRA"}
base = h.loc["2020-01":"2025-12"].mean()
DON = [c for c in h if c not in TRAT and not c.startswith("08") and base[c] >= 5]
INI = [("76109", "2022-10"), ("27001", "2023-01"), ("BAQ", "2025-09")]
INI6 = INI + [("76109", "2023-09"), ("27001", "2025-01"), ("ABURRA", "2022-09")]
FIN = [("76109", "2025-02", 5), ("27001", "2024-09", 3), ("BAQ", "2026-02", 5)]
rs = np.random.default_rng(20261215)


def lr(p, u, win, pre):
    """log razon de razones; +0.5 evita el log de cero"""
    o = [d for d in DON if d != u]
    f = lambda c, r: (p.loc[r[0]:r[1], c].to_numpy().sum() + 0.5) / len(p.loc[r[0]:r[1]])
    return f([u], win) and np.log(f([u], win) / f([u], pre)) - np.log(f(o, win) / f(o, pre))


def inicio(t, L, K):
    return (M(t), M(t) + L - 1), (M(t) - K, M(t) - 1)


def final(t, L):
    return (M(t), M(t) + L - 1), (M(t) - 5, M(t) - 1)


def prueba(nom, p, eps, w=None, n=20000):
    """eps: lista (ciudad, ventana, previo)"""
    k = len(eps)
    w = np.ones(k) / k if w is None else np.array(w) / np.sum(w)
    b = np.array([lr(p, *x) for x in eps])
    T = np.array([[lr(p, d, x[1], x[2]) for x in eps] for d in DON])
    # una misma ciudad tratada dos veces recibe el mismo placebo
    us = list(dict.fromkeys(x[0] for x in eps))
    ix = [us.index(x[0]) for x in eps]
    s = np.array([T[rs.choice(len(DON), len(us), replace=False)[ix], range(k)] @ w for _ in range(n)])
    est = b @ w
    pb, p2 = (1 + (s <= est).sum()) / (n + 1), (1 + (abs(s) >= abs(est)).sum()) / (n + 1)
    return dict(analisis=nom, cambio=round(100 * (np.exp(est) - 1), 1), p_baja=round(pb, 3), p_2c=round(p2, 3),
                umbral_baja=round(100 * (np.exp(np.quantile(s, 0.1)) - 1), 1),
                mde80=round(100 * (np.exp(np.quantile(s, 0.1) - np.quantile(s, 0.8)) - 1), 1),
                ciudades="; ".join(f"{x[0]} {100*(np.exp(v)-1):+.0f}%" for x, v in zip(eps, b)))


def ep(l, L=5, K=24):
    return [(u, *inicio(t, L, K)) for u, t in l]


def esperado(p, eps):
    return [p.loc[w[0]:w[1], u].sum() / np.exp(lr(p, u, w, q)) for u, w, q in eps]


if __name__ == "__main__":
    fin = [(u, *final(t, L)) for u, t, L in FIN]
    R = [prueba("INICIO homicidio PRINCIPAL", h, ep(INI)), prueba("FINAL homicidio PRINCIPAL", h, fin),
         prueba("inicio + Aburra", h, ep(INI + [("ABURRA", "2022-09")])), prueba("seis inicios, previo 12m", h, ep(INI6, 5, 12)),
         prueba("inicio, ventana 12m", h, ep(INI, 12)), prueba("inicio, previo 12m", h, ep(INI, 5, 12)),
         prueba("inicio, ponderado", h, ep(INI), esperado(h, ep(INI)))]
    for i in range(3):
        R.append(prueba("inicio sin " + INI[i][0], h, ep(INI[:i] + INI[i + 1:])))
    for i in range(3):
        R.append(prueba("final sin " + FIN[i][0], h, fin[:i] + fin[i + 1:]))
    R += [prueba("inicio extorsion", e, ep(INI)), prueba("final extorsion", e, fin)]
    T = pd.DataFrame(R)
    T.to_csv("results/treguas_v2.csv", index=False)
    print("comparacion:", len(DON), "municipios")
    print(T.to_string())
