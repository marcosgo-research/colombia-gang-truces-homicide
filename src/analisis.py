"""Efecto de la tregua: razon de razones, control sintetico y placebos. Ver docs/plan_investigacion.md"""
import json
import sys

import numpy as np
import pandas as pd
from scipy.optimize import nnls

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
METRO = {"08001", "08758", "08433", "08296", "08573"}
# Municipios con procesos de paz urbana propios: valle de Aburra, Buenaventura, Quibdo
PAZ = {"05001", "05088", "05360", "05266", "05631", "05380", "05129", "05308", "05212", "05079", "76109", "27001"}
R = "data/raw/"
MESES = pd.period_range("2015-01", "2026-10", freq="M")
VENTANAS = {
    "anuncio sep25-ene26": ("2025-09", "2026-01"),
    "firma oct25-ene26": ("2025-10", "2026-01"),
    "despues feb-ago26": ("2026-02", "2026-08"),
    "despues sep-oct26": ("2026-09", "2026-10"),
}
PREVIOS = {"largo": ("2022-01", "2025-08"), "corto": ("2024-09", "2025-08")}


def rng(a, b):
    return pd.period_range(a, b, freq="M")


def load(n):
    d = pd.read_csv(R + n + ".csv", dtype=str)
    d["cantidad"] = d.cantidad.astype(int)
    d["dia"] = pd.to_datetime(d.fecha_hecho.str[:10])
    d["m"] = d.dia.dt.to_period("M")
    d["u"] = d.cod_muni.where(~d.cod_muni.isin(METRO), "BAQ")
    return d


def panel(d):
    return d.pivot_table(index="m", columns="u", values="cantidad", aggfunc="sum").reindex(MESES).fillna(0)


def donantes(p, excl=(), n=30):
    s = p.loc[rng(*PREVIOS["largo"])].sum()
    s = s[[c for c in s.index if c != "BAQ" and not c.startswith("08") and c not in excl]]
    return list(s.sort_values(ascending=False).index[:n])


def ror(p, u, don, pre, win):
    """Log razon de razones: Poisson con efectos fijos de ciudad y periodo (2x2)."""
    o = [d for d in don if d != u]

    def media(cols, ms):
        return p.loc[ms, cols].to_numpy().sum() / len(ms) + 1e-9

    return np.log(media([u], win) / media([u], pre)) - np.log(media(o, win) / media(o, pre))


def synth(p, u, don, pre, win):
    """Control sintetico sobre series indexadas a su media previa; pesos >= 0 que suman 1."""
    o = [d for d in don if d != u]
    q = p[[u] + o] / p.loc[pre, [u] + o].mean()
    s = q.loc[pre].rolling(3, center=True, min_periods=1).mean()
    A = np.vstack([s[o].to_numpy(), 1e3 * np.ones(len(o))])
    w, _ = nnls(A, np.append(s[u].to_numpy(), 1e3))
    w /= w.sum()
    return np.log((q.loc[win, u].mean() + 1e-9) / (q.loc[win, o] @ w).mean()), dict(zip(o, w))


def pval(est, pl):
    pl = np.asarray(pl)
    return round((1 + (pl <= est).sum()) / (1 + len(pl)), 3), round((1 + (abs(pl) >= abs(est)).sum()) / (1 + len(pl)), 3)


filas = []


def estimar(resultado, spec, p, don, prek="largo"):
    pre = rng(*PREVIOS[prek])
    for wn, ab in VENTANAS.items():
        win = rng(*ab)
        L, K = len(win), len(pre)
        est = ror(p, "BAQ", don, pre, win)
        esp = pval(est, [ror(p, d, don, pre, win) for d in don])
        ps = []
        for i in range(K, len(MESES) - L + 1):
            w = MESES[i : i + L]
            if w[-1] > pd.Period("2025-08", "M"):
                break
            ps.append(ror(p, "BAQ", don, MESES[i - K : i], w))
        tie = pval(est, ps)
        sc, pesos = synth(p, "BAQ", don, pre, win)
        psc = pval(sc, [synth(p, d, don, pre, win)[0] for d in don])
        obs = int(p.loc[win, "BAQ"].sum())
        filas.append(
            dict(resultado=resultado, spec=spec, previo=prek, ventana=wn, obs=obs, esperado=round(obs / np.exp(est), 1),
                 cambio=round(100 * (np.exp(est) - 1), 1), p_esp_baja=esp[0], p_esp_2c=esp[1], p_tie_baja=tie[0],
                 p_tie_2c=tie[1], n_tie=len(ps), cambio_sc=round(100 * (np.exp(sc) - 1), 1), p_sc_baja=psc[0], p_sc_2c=psc[1])
        )
    return pesos


H, E = load("homicidio"), load("extorsion")
nombres = H.drop_duplicates("cod_muni").set_index("cod_muni").municipio.to_dict() | {"BAQ": "AREA METROPOLITANA BQ"}
h, e = panel(H), panel(E)
don, de = donantes(h), donantes(e)
pesos = estimar("homicidio", "principal", h, don)
estimar("homicidio", "previo corto", h, don, "corto")
estimar("homicidio", "sin paz urbana", h, donantes(h, PAZ))
S = H["_modalidad_presunta"] == "SICARIATO"
estimar("sicariato", "principal", panel(H[S]), don)
estimar("no sicariato", "principal", panel(H[~S]), don)
estimar("extorsion", "principal", e, de)
estimar("extorsion", "previo corto", e, de, "corto")
resto = H[(H.cod_depto.str.zfill(2) == "08") & (H.u != "BAQ")].assign(u="BAQ")
estimar("homicidio resto Atlantico", "desplazamiento", h.drop(columns="BAQ").join(panel(resto)["BAQ"]), don)

T = pd.DataFrame(filas)
T.to_csv("results/estimaciones.csv", index=False)
print(T.to_string())
print("donantes", [nombres[d] for d in don])
print("pesos SC", {nombres[k]: round(v, 2) for k, v in pesos.items() if v > 0.02})
h[["BAQ"] + don].rename(columns=nombres).to_csv("data/processed/homicidio_mensual.csv")
e[["BAQ"] + de].rename(columns=nombres).to_csv("data/processed/extorsion_mensual.csv")

b = H[H.u == "BAQ"].groupby("dia").cantidad.sum().reindex(pd.date_range("2022-01-01", "2026-10-31")).fillna(0)
for n, a, c in [("12m previos", "2024-08-29", "2025-08-28"), ("anuncio a firma", "2025-08-29", "2025-10-01"),
                ("tregua firmada", "2025-10-02", "2026-01-20"), ("21ene-31ago26", "2026-01-21", "2026-08-31"),
                ("sep-oct26", "2026-09-01", "2026-10-31")]:
    print(n, int(b[a:c].sum()), "en", len(b[a:c]), "dias;", round(b[a:c].mean(), 2), "por dia")

# Revisiones: copia archivada de julio de 2025 frente a hoy
o = pd.read_csv(R + "homicidio_2025-07-22.csv", dtype=str)
o["CANTIDAD"] = o.CANTIDAD.astype(int)
o["m"] = pd.to_datetime(o["FECHA HECHO"], format="%d/%m/%Y").dt.to_period("M")
ms = pd.period_range(o.m.max() - 11, o.m.max(), freq="M")
rv = pd.DataFrame({"pais_jul25": o.groupby("m").CANTIDAD.sum(), "pais_hoy": H.groupby("m").cantidad.sum(),
                   "bq_jul25": o[o.COD_MUNI.isin(METRO)].groupby("m").CANTIDAD.sum(), "bq_hoy": h.BAQ}).loc[ms]
rv["rev_pais_pct"] = (100 * (rv.pais_hoy / rv.pais_jul25 - 1)).round(1)
rv.to_csv("results/revisiones_homicidio.csv")
print(rv)
j = json.load(open(R + "homicidio_2026-11-29.json", encoding="utf-8"))
cols = [c["fieldName"] for c in j["meta"]["view"]["columns"]]
n = pd.DataFrame(j["data"], columns=cols)
print("copia nov-2026:", n.cantidad.astype(int).sum(), "| descarga actual:", H.cantidad.sum())
