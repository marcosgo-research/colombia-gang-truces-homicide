"""Funciones propias de la verificacion (escritas desde cero; no importa src/)."""
import numpy as np
import pandas as pd
from scipy.optimize import nnls

RAW = "data/raw/"
METRO = ["08001", "08758", "08433", "08296", "08573"]
M0, M1 = "2015-01", "2026-10"
MESES = [str(p) for p in pd.period_range(M0, M1, freq="M")]
IDX = {m: i for i, m in enumerate(MESES)}
VENT = {"anuncio": ("2025-09", "2026-01"), "firma": ("2025-10", "2026-01"),
        "despues": ("2026-02", "2026-08"), "sepoct26": ("2026-09", "2026-10")}
PRE = {"largo": ("2022-01", "2025-08"), "corto": ("2024-09", "2025-08")}
PAZ = {"05001", "05088", "05360", "05266", "05631", "05380", "05129", "05308", "05212", "05079", "76109", "27001"}


def sl(a, b):
    return np.arange(IDX[a], IDX[b] + 1)


def leer(nombre):
    d = pd.read_csv(RAW + nombre + ".csv", dtype=str, keep_default_na=False)
    d["n"] = d["cantidad"].astype(int)
    d["mes"] = d["fecha_hecho"].str[:7]
    d["unidad"] = np.where(d["cod_muni"].isin(METRO), "BAQ", d["cod_muni"])
    return d


def tabla(d):
    t = d[d.mes.isin(MESES)].groupby(["mes", "unidad"])["n"].sum().unstack(fill_value=0)
    return t.reindex(MESES, fill_value=0)


def top_donantes(t, k=30, excluir=()):
    s = t.iloc[sl(*PRE["largo"])].sum()
    s = s[[c for c in s.index if c != "BAQ" and c[:2] != "08" and c not in excluir]]
    return list(s.sort_values(ascending=False, kind="mergesort").index[:k])


def rr(t, u, dons, pre, win):
    """log de la razon de razones: (u_win/u_pre)/(pool_win/pool_pre), medias mensuales."""
    otros = [c for c in dons if c != u]
    X = t.to_numpy(dtype=float)
    cu = t.columns.get_loc(u)
    co = [t.columns.get_loc(c) for c in otros]
    a = X[win, cu].mean() / X[pre, cu].mean()
    b = X[np.ix_(win, co)].sum(1).mean() / X[np.ix_(pre, co)].sum(1).mean()
    return np.log(a) - np.log(b)


def sc(t, u, dons, pre, win, devolver_ajuste=False):
    otros = [c for c in dons if c != u]
    Y = t[[u] + otros].to_numpy(dtype=float)
    Y = Y / Y[pre].mean(0)
    S = pd.DataFrame(Y[pre]).rolling(3, center=True, min_periods=1).mean().to_numpy()
    A = np.vstack([S[:, 1:], 1000.0 * np.ones(len(otros))])
    w, _ = nnls(A, np.append(S[:, 0], 1000.0))
    w = w / w.sum()
    synth = Y[:, 1:] @ w
    est = np.log(Y[win, 0].mean() / synth[win].mean())
    if devolver_ajuste:
        rmspe_pre = np.sqrt(np.mean((Y[pre, 0] - synth[pre]) ** 2))
        rmspe_win = np.sqrt(np.mean((Y[win, 0] - synth[win]) ** 2))
        return est, dict(zip(otros, w)), rmspe_pre, rmspe_win, synth
    return est


def p_vals(est, pl):
    pl = np.asarray(pl)
    n = len(pl)
    return dict(p_baja=(1 + (pl <= est).sum()) / (n + 1), p_alta=(1 + (pl >= est).sum()) / (n + 1),
                p_2c=(1 + (np.abs(pl) >= abs(est)).sum()) / (n + 1), n=n)


def placebos_tiempo(t, u, dons, K, L, ultimo="2025-08", paso=1, gap=0):
    """Ventanas de largo L que terminan <= ultimo; previo de K meses que termina gap meses antes."""
    out = []
    for i in range(K + gap, len(MESES) - L + 1, paso):
        if i + L - 1 > IDX[ultimo]:
            break
        out.append(rr(t, u, dons, np.arange(i - gap - K, i - gap), np.arange(i, i + L)))
    return np.array(out)
