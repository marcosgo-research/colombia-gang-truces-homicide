"""Tabla final del articulo: inferencia exacta sobre todas las asignaciones placebo.
Lee los paneles versionados en data/processed (ver src/paneles.py)."""
import itertools
import sys

import numpy as np
import pandas as pd


def leer(n):
    p = pd.read_csv(f"data/processed/panel_{n}.csv", index_col=0)
    p.index = pd.PeriodIndex(p.index, freq="M")
    return p


h, e = leer("homicidio"), leer("extorsion")
M = lambda s: pd.Period(s, "M")
base = h.loc["2020-01":"2025-12"].mean()
DON = [c for c in h if c not in {"76109", "27001", "BAQ", "ABURRA"} and not c.startswith("08") and base[c] >= 5]


def lr(p, u, win, pre):
    """log razon de razones; +0,5 a cada total evita el log de cero"""
    o = [d for d in DON if d != u]
    f = lambda c, r: (p.loc[r[0]:r[1], c].to_numpy().sum() + 0.5) / len(p.loc[r[0]:r[1]])
    return np.log(f([u], win) / f([u], pre)) - np.log(f(o, win) / f(o, pre))


B, Q, A = "76109", "27001", "BAQ"
BASE = {B: "2022-10", Q: "2023-01", A: "2025-09"}


def ep(d, L=5, K=24):
    return [(u, (M(t), M(t) + L - 1), (M(t) - K, M(t) - 1)) for u, t in (d.items() if isinstance(d, dict) else d)]


def exacta(nom, p, eps, w=None):
    k, us = len(eps), list(dict.fromkeys(x[0] for x in eps))
    ix = [us.index(x[0]) for x in eps]
    b = np.array([lr(p, *x) for x in eps])
    w = np.ones(k) / k if w is None else np.array(w) / np.sum(w)
    T = np.array([[lr(p, d, *x[1:]) for x in eps] for d in DON])
    P = np.array(list(itertools.permutations(range(len(DON)), len(us))))
    s = sum(w[j] * T[P[:, ix[j]], j] for j in range(k))
    est, n = b @ w, len(s)
    pc = lambda v: round(100 * (np.exp(v) - 1), 1)
    return dict(analisis=nom, cambio=pc(est), ic90_inf=pc(est - np.quantile(s, 0.95)), ic90_sup=pc(est - np.quantile(s, 0.05)),
                p_baja=round((1 + (s <= est).sum()) / (n + 1), 4), p_2c=round((1 + (abs(s) >= abs(est)).sum()) / (n + 1), 4),
                n_placebos=n, obs="/".join(str(int(p.loc[x[1][0]:x[1][1], x[0]].sum())) for x in eps),
                por_ciudad="; ".join(f"{x[0]} {pc(v):+.1f}" for x, v in zip(eps, b)))


def fin(l):
    return [(u, (M(t), M(t) + L - 1), (M(t) - 5, M(t) - 1)) for u, t, L in l]


F = [(B, "2025-02", 5), (Q, "2024-09", 3), (A, "2026-02", 5)]
vig = [(B, (M("2022-10"), M("2023-03")), (M("2020-10"), M("2022-09"))), (Q, (M("2023-01"), M("2024-08")), (M("2021-01"), M("2022-12"))),
       (A, (M("2025-09"), M("2026-01")), (M("2023-09"), M("2025-08")))]
if __name__ == "__main__":
    esp = [h.loc[w[0]:w[1], u].sum() / np.exp(lr(h, u, w, q)) for u, w, q in ep(BASE)]
    print("esperados", np.round(esp, 1), "suma", round(sum(esp), 1), "proporcion", np.round(np.array(esp) / sum(esp), 2))
    R = [exacta("Principal: 5 meses, previo 24", h, ep(BASE)), exacta("Ponderado por homicidios esperados", h, ep(BASE), esp)]
    R += [exacta("Barranquilla desde la firma", h, ep({B: BASE[B], Q: BASE[Q]}) + [(A, (M("2025-10"), M("2026-01")), (M("2023-09"), M("2025-08")))])]
    R += [exacta(f"Solo {n}", h, ep({u: BASE[u]})) for u, n in [(B, "Buenaventura"), (Q, "Quibdó"), (A, "Barranquilla")]]
    R += [exacta(f"Sin {n}", h, ep({k: v for k, v in BASE.items() if k != u})) for u, n in [(B, "Buenaventura"), (Q, "Quibdó"), (A, "Barranquilla")]]
    R += [exacta(f"Ventana de {L} meses", h, ep(BASE, L)) for L in (2, 3, 7, 9, 12)]
    R += [exacta(f"Previo de {K} meses", h, ep(BASE, 5, K)) for K in (6, 12, 36)]
    R += [exacta("Todo el tiempo en vigor", h, vig), exacta("Barranquilla desde ago. 2023", h, ep(BASE | {A: "2023-09"})),
          exacta("Barranquilla desde dic. 2023", h, ep(BASE | {A: "2024-01"})),
          exacta("Fecha falsa, 6 meses antes", h, ep({u: str(M(t) - 6) for u, t in BASE.items()})),
          exacta("Treguas renovadas y Aburrá", h, ep([(B, "2023-09"), (Q, "2025-01"), ("ABURRA", "2022-09")])),
          exacta("Final, tres casos", h, fin(F)), exacta("Final, con abril 2023", h, fin(F + [(B, "2023-05", 3)])),
          exacta("Extorsión: 5 meses", e, ep(BASE)), exacta("Extorsión: final", e, fin(F))]
    T = pd.DataFrame(R)
    sys.stdout.reconfigure(encoding="utf-8")
    T.to_csv("results/tabla_final.csv", index=False)
    print(T.to_string())
    nom = pd.read_csv("data/processed/municipios.csv", index_col=0).municipio
    print(len(DON), "comparacion:", ", ".join(nom[d].title() for d in DON))
