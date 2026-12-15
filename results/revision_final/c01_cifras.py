"""Revision final: recalculo independiente (no importa src/) de cada cifra citada en paper.tex."""
import itertools
import numpy as np
import pandas as pd

METRO = {"08001", "08758", "08433", "08296", "08573"}
ABU = {"05001", "05088", "05360", "05266", "05631", "05380", "05129", "05308", "05212", "05079"}
P = lambda s: pd.Period(s, "M")


def panel(n):
    d = pd.read_csv(f"data/raw/{n}.csv", dtype=str)
    d["c"] = d.cantidad.astype(int)
    d["m"] = pd.to_datetime(d.fecha_hecho.str[:10]).dt.to_period("M")
    d["u"] = ["BAQ" if c in METRO else "ABU" if c in ABU else c for c in d.cod_muni]
    t = d.groupby(["m", "u"]).c.sum().unstack(fill_value=0)
    return d, t.reindex(pd.period_range("2015-01", "2026-10", freq="M"), fill_value=0)


H, h = panel("homicidio")
E, e = panel("extorsion")
b = h.loc["2020-01":"2025-12"].mean()
DON = [c for c in h if c not in ("BAQ", "ABU", "76109", "27001") and not c.startswith("08") and b[c] >= 5]
print("n DON", len(DON), "ternas", len(DON) * (len(DON) - 1) * (len(DON) - 2))
print("max fecha", H.m.max(), E.m.max())
baq = h.BAQ
print("BAQ mensual 2024-2026\n", baq["2024-01":"2026-10"].to_string())
print("ranking 2024", baq["2024-01":"2024-12"].sort_values(ascending=False).to_dict())
print("media 2024", baq["2024-01":"2024-12"].mean())
print("solo Barranquilla municipio oct24/oct25", [int(H[(H.cod_muni == "08001") & (H.m == P(x))].c.sum()) for x in ("2024-10", "2025-10")])
print("feb-ago 2025", baq["2025-02":"2025-08"].sum(), "feb-ago 2026", baq["2026-02":"2026-08"].sum(), "ene-ago 2025", baq["2025-01":"2025-08"].sum())
print("BAQ extorsion", e.BAQ["2024-09":"2026-10"].to_dict())
print("extorsion oct24->oct25 %", 100 * (e.BAQ[P("2025-10")] / e.BAQ[P("2024-10")] - 1))
B = h["76109"]; Q = h["27001"]
print("Buenaventura 2021-10..2025-10", {str(k): int(v) for k, v in B["2021-10":"2025-10"].items()})
print("Quibdo 2022-01..2025-10", {str(k): int(v) for k, v in Q["2022-01":"2025-10"].items()})
f2 = H.copy()
d = pd.to_datetime(f2.fecha_hecho.str[:10])
m = (f2.u == "BAQ")
for a, z in [("2024-10-02", "2024-11-01"), ("2025-10-02", "2025-11-01"), ("2024-10-01", "2024-10-31"), ("2025-10-01", "2025-10-31"), ("2024-10-02", "2024-11-02"), ("2025-10-02", "2025-11-02")]:
    print("BAQ", a, z, int(f2[m & (d >= a) & (d <= z)].c.sum()))
dep = f2.cod_muni.str.startswith("08")
for a, z in [("2024-10-01", "2024-10-31"), ("2025-10-01", "2025-10-31")]:
    print("ATL", a, z, int(f2[dep & (d >= a) & (d <= z)].c.sum()))


def lr(p, u, w, q, eps=0.5, loo=True):
    o = [c for c in DON if c != u] if loo else DON
    g = lambda c, r: (p.loc[r[0]:r[1], c].to_numpy().sum() + eps) / len(p.loc[r[0]:r[1]])
    return np.log(g([u], w) / g([u], q)) - np.log(g(o, w) / g(o, q))


BASE = [("76109", "2022-10"), ("27001", "2023-01"), ("BAQ", "2025-09")]
ep = lambda l, L=5, K=24: [(u, (P(t), P(t) + L - 1), (P(t) - K, P(t) - 1)) for u, t in l]


def ex(p, eps, nom):
    est = np.mean([lr(p, *x) for x in eps])
    T = np.array([[lr(p, c, *x[1:]) for x in eps] for c in DON])
    us = list(dict.fromkeys(x[0] for x in eps)); ix = [us.index(x[0]) for x in eps]
    PE = np.array(list(itertools.permutations(range(len(DON)), len(us))))
    s = sum(T[PE[:, ix[j]], j] for j in range(len(eps))) / len(eps)
    pc = lambda v: 100 * (np.exp(v) - 1)
    print(f"{nom}: {pc(est):.1f} IC90 [{pc(est-np.quantile(s,.95)):.1f},{pc(est-np.quantile(s,.05)):.1f}] IC95 [{pc(est-np.quantile(s,.975)):.1f},{pc(est-np.quantile(s,.025)):.1f}] p1={(1+(s<=est).sum())/(len(s)+1):.4f} p2={(1+(abs(s)>=abs(est)).sum())/(len(s)+1):.4f} 1 en {len(s)/(s<=est).sum():.0f} n={len(s)} q05,q10,q50,q95 placebo {[round(pc(np.quantile(s,x)),1) for x in (.05,.1,.5,.95)]}")
    return est, s, T


est, s, T = ex(h, ep(BASE), "principal")
for L in range(1, 13):
    ex(h, ep(BASE, L), f"ventana {L}")
ex(h, ep(BASE[1:]), "sin Bna"); ex(h, ep(BASE, 5, 6), "previo 6")
ex(h, ep([("76109", "2022-03"), ("27001", "2022-07"), ("BAQ", "2025-03")]), "falsa 6 (7 en Bna)")
ex(h, ep([("76109", "2022-04"), ("27001", "2022-07"), ("BAQ", "2025-03")]), "falsa 6 igual para todas")
# inicio de Buenaventura en septiembre de 2022 (mes del pacto)
ex(h, ep([("76109", "2022-09"), BASE[1], BASE[2]]), "Bna desde sep-2022")
ex(h, ep([("76109", "2022-09")]), "Bna sola desde sep-2022")
# Barranquilla desde la firma
ex(h, ep(BASE[:2]) + [("BAQ", (P("2025-10"), P("2026-01")), (P("2023-09"), P("2025-08")))], "BAQ firma 4 m")
ex(h, [("BAQ", (P("2025-10"), P("2026-01")), (P("2023-10"), P("2025-09")))], "BAQ sola desde firma")
ex(h, ep([BASE[2]]), "BAQ sola")
ex(h, ep([("76109", "2023-09")]), "Bna renov"); ex(h, ep([("27001", "2025-01")]), "Quibdo renov"); ex(h, ep([("ABU", "2022-09")]), "Aburra")
ex(h, ep([("76109", "2023-09"), ("27001", "2025-01")]), "renovadas sin Aburra")
ex(h, ep(BASE + [("76109", "2023-09"), ("27001", "2025-01"), ("ABU", "2022-09")]), "los seis")
ex(h, ep(BASE + [("ABU", "2022-09")]), "principal + Aburra")
ex(e, ep(BASE), "extorsion")
# agregado simple (ponderado por volumen)
obs = sum(h.loc[x[1][0]:x[1][1], x[0]].sum() for x in ep(BASE)); esp = sum(h.loc[x[1][0]:x[1][1], x[0]].sum() / np.exp(lr(h, *x)) for x in ep(BASE))
print("ponderado por homicidios esperados:", obs, round(esp, 1), round(100 * (obs / esp - 1), 1))
for x in ep(BASE): print(x[0], "obs", h.loc[x[1][0]:x[1][1], x[0]].sum(), "esp", round(h.loc[x[1][0]:x[1][1], x[0]].sum() / np.exp(lr(h, *x)), 1))
# series de previo/donantes
print("placebo tamaño previo min medio por mes", b[DON].sort_values().round(1).to_dict())
