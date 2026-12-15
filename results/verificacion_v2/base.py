"""Verificacion v2, escrita desde cero (no importa src/). Panel mensual desde data/raw."""
import itertools

import numpy as np
import pandas as pd

RAW = "data/raw/"
METRO = {"08001", "08758", "08433", "08296", "08573"}
ABURRA = {"05001", "05088", "05360", "05266", "05631", "05380", "05129", "05308", "05212", "05079"}
MESES = [str(p) for p in pd.period_range("2015-01", "2026-10", freq="M")]
IX = {m: i for i, m in enumerate(MESES)}


def unidad(c):
    return "BAQ" if c in METRO else ("ABURRA" if c in ABURRA else c)


def tabla(nombre):
    d = pd.read_csv(RAW + nombre + ".csv", dtype=str, keep_default_na=False)
    d["n"] = d.cantidad.astype(int)
    d["mes"] = d.fecha_hecho.str[:7]
    d["u"] = d.cod_muni.map(unidad)
    t = d[d.mes.isin(MESES)].groupby(["mes", "u"]).n.sum().unstack(fill_value=0).reindex(MESES, fill_value=0)
    nombres = d.drop_duplicates("cod_muni").set_index("cod_muni").municipio.to_dict()
    nombres.update(BAQ="BARRANQUILLA AM", ABURRA="VALLE DE ABURRA")
    deptos = d.drop_duplicates("cod_muni").set_index("cod_muni").departamento.to_dict()
    return t, nombres, deptos, d


TRAT = {"76109", "27001", "BAQ", "ABURRA"}


def donantes(t, umbral=5.0, a="2020-01", b="2025-12", excl=()):
    base = t.iloc[IX[a]:IX[b] + 1].mean()
    return [c for c in t.columns if c not in TRAT and not c.startswith("08") and base[c] >= umbral and c not in excl]


def rango(m0, k):
    """k meses consecutivos desde el indice m0 (k puede ser negativo: k meses antes)."""
    return np.arange(m0, m0 + k) if k > 0 else np.arange(m0 + k, m0)


def lror(X, cols, j, don_idx, win, pre, eps=0.5):
    """log razon de razones con +0.5 en cada suma (como en el analisis v2)."""
    o = [c for c in don_idx if c != j]
    uw = (X[win, j].sum() + eps) / len(win)
    up = (X[pre, j].sum() + eps) / len(pre)
    ow = (X[np.ix_(win, o)].sum() + eps) / len(win)
    op = (X[np.ix_(pre, o)].sum() + eps) / len(pre)
    return np.log(uw / up) - np.log(ow / op)


def exacta(b, T, ix, w=None):
    """Distribucion exacta de aleatorizacion: todas las asignaciones ordenadas de ciudades distintas sin reemplazo.
    b: estimaciones tratadas (k); T: matriz (n_donantes x k) de placebos; ix: indice de ciudad tratada por episodio."""
    k = len(b)
    w = np.ones(k) / k if w is None else np.asarray(w) / np.sum(w)
    nu = max(ix) + 1
    n = T.shape[0]
    est = b @ w
    sims = []
    for perm in itertools.permutations(range(n), nu):
        sims.append(sum(T[perm[ix[i]], i] * w[i] for i in range(k)))
    s = np.array(sims)
    return est, s, (s <= est).mean(), (np.abs(s) >= abs(est)).mean(), (s >= est).mean()


def pct(x):
    return 100 * (np.exp(x) - 1)
