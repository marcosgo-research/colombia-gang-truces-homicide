"""Auditoria estadistica: tendencias previas, regresion a la media, placebos temporales, potencia, multiplicidad."""
import sys
sys.path.insert(0, "results/verificacion")
import numpy as np
import pandas as pd
from scipy import stats
from comun import *

sys.stdout.reconfigure(encoding="utf-8")
pd.set_option("display.width", 250)

H, E = leer("homicidio"), leer("extorsion")
h, e = tabla(H), tabla(E)
dh, de = top_donantes(h), top_donantes(e)
nom = H.drop_duplicates("cod_muni").set_index("cod_muni").municipio.to_dict()
pre = sl(*PRE["largo"])
x = np.arange(len(MESES))


def tend_ls(t, dons, win, pre=pre):
    y = t.BAQ.to_numpy(float)
    pool = t[dons].sum(1).to_numpy(float)
    lr = np.log(y / pool)
    b, a = np.polyfit(x[pre], lr[pre], 1)
    # Poisson-consistent: scale so that predicted pre total equals observed pre total
    pred = pool * np.exp(a + b * x)
    pred *= y[pre].sum() / pred[pre].sum()
    se = np.sqrt(np.sum((lr[pre] - (a + b * x[pre])) ** 2) / (len(pre) - 2) / np.sum((x[pre] - x[pre].mean()) ** 2))
    return 100 * (y[win].sum() / pred[win].sum() - 1), 100 * (np.exp(12 * b) - 1), 100 * 12 * se


print("=== 1. Tendencia previa (log BAQ/pool lineal en 2022-01..2025-08)")
for nm, t, dons in [("homicidio", h, dh), ("extorsion", e, de)]:
    for vk in ["anuncio", "despues"]:
        c, sl_, se = tend_ls(t, dons, sl(*VENT[vk]))
        print(f"  {nm} {vk}: cambio con tendencia extrapolada {c:+.1f}%  (pendiente relativa {sl_:+.1f}%/anio, ee ~{se:.1f} pp)")
# anual BAQ y pool
for nm, t, dons in [("homicidio", h, dh), ("extorsion", e, de)]:
    a = pd.DataFrame({"BAQ": t.BAQ, "pool": t[dons].sum(1)})
    a["y"] = a.index.str[:4]
    g = a.loc["2018-01":"2025-08"].groupby("y").mean()
    g["ratio_x1000"] = (1000 * g.BAQ / g.pool).round(1)
    print(nm, "medias mensuales por anio (2025 = ene-ago):\n", g.round(1).to_string())

print("=== 2. Sensibilidad al previo (regresion a la media)")
for nm, t, dons in [("homicidio", h, dh), ("extorsion", e, de)]:
    for pk, (a, b) in {"2022-01..2025-08 (plan)": PRE["largo"], "2024-09..2025-08 (corto)": PRE["corto"],
                       "2025-01..2025-08": ("2025-01", "2025-08"), "2023-01..2025-08": ("2023-01", "2025-08"),
                       "2022-01..2024-07 (sin pico)": ("2022-01", "2024-07"), "2018-01..2025-08": ("2018-01", "2025-08")}.items():
        r = [100 * np.expm1(rr(t, "BAQ", dons, sl(a, b), sl(*VENT[vk]))) for vk in ["anuncio", "despues"]]
        print(f"  {nm} previo {pk}: tregua {r[0]:+.1f}%  despues {r[1]:+.1f}%")
# comparacion con el pais sin Atlantico
nat = h[[c for c in h.columns if c != "BAQ" and c[:2] != "08"]].sum(1)
hn = pd.DataFrame({"BAQ": h.BAQ, "NAT": nat})
for vk in ["anuncio", "despues"]:
    print(f"  comparacion = pais sin Atlantico, {vk}: {100*np.expm1(rr(hn, 'BAQ', ['NAT'], pre, sl(*VENT[vk]))):+.1f}%")

print("=== 3. Placebos temporales: dependencia, centrado, hueco")
for nm, t, dons in [("homicidio", h, dh), ("extorsion", e, de)]:
    for vk in ["anuncio", "despues"]:
        win = sl(*VENT[vk])
        est = rr(t, "BAQ", dons, pre, win)
        ps = placebos_tiempo(t, "BAQ", dons, len(pre), len(win))
        ac1 = np.corrcoef(ps[:-1], ps[1:])[0, 1]
        neff = len(ps) * (1 - ac1) / (1 + ac1)
        nonov = placebos_tiempo(t, "BAQ", dons, len(pre), len(win), paso=len(win))
        pv_no = p_vals(est, nonov)
        cen = ps - ps.mean()
        pv_c = p_vals(est - ps.mean(), cen)
        line = (f"  {nm} {vk}: n={len(ps)} media placebos {100*np.expm1(ps.mean()):+.1f}% sd {ps.std():.3f} pos {np.mean(ps>0):.2f} "
                f"AC1 {ac1:.2f} n_ef~{neff:.0f} | no solapados n={len(nonov)} p_baja {pv_no['p_baja']:.3f} p_alta {pv_no['p_alta']:.3f} p2c {pv_no['p_2c']:.3f} "
                f"| centrados p_baja {pv_c['p_baja']:.3f} p_alta {pv_c['p_alta']:.3f} p2c {pv_c['p_2c']:.3f}")
        if vk == "despues":
            g = placebos_tiempo(t, "BAQ", dons, len(pre), len(win), gap=5)
            pg = p_vals(est, g)
            line += f" | con hueco 5m n={len(g)} p_alta {pg['p_alta']:.3f} p2c {pg['p_2c']:.3f} max {100*np.expm1(g.max()):+.1f}%"
        print(line)

print("=== 4. Placebos espaciales: tamano de los donantes y ruido")
win = sl(*VENT["anuncio"])
sp = pd.Series({nom[d]: rr(h, d, dh, pre, win) for d in dh})
size = pd.Series({nom[d]: h[d].to_numpy()[pre].mean() for d in dh})
df = pd.DataFrame({"rr_tregua_%": (100 * np.expm1(sp)).round(1), "hom_mes_previo": size.round(1)}).sort_values("rr_tregua_%")
print(df.to_string())
print("  corr(|placebo|, 1/sqrt(tamano)) = %.2f" % np.corrcoef(np.abs(sp), 1 / np.sqrt(size))[0, 1])
winA = sl(*VENT["despues"])
spA = pd.Series({nom[d]: rr(h, d, dh, pre, winA) for d in dh}).sort_values()
print("  despues: placebos con |.| >= BAQ (0.553):", {k: round(100 * np.expm1(v), 1) for k, v in spA.items() if abs(v) >= 0.553})
for k in [15, 20, 25, 30, 35, 40, 50]:
    dk = top_donantes(h, k)
    for vk in ["anuncio", "despues"]:
        w_ = sl(*VENT[vk])
        est = rr(h, "BAQ", dk, pre, w_)
        pv = p_vals(est, [rr(h, d, dk, pre, w_) for d in dk])
        print(f"  k={k} {vk}: {100*np.expm1(est):+.1f}% p_baja {pv['p_baja']:.3f} p_alta {pv['p_alta']:.3f} p2c {pv['p_2c']:.3f}")
# placebos espaciales solo con donantes grandes (>= 20 homicidios/mes en el previo)
big = [d for d in dh if h[d].to_numpy()[pre].mean() >= 20]
for vk in ["anuncio", "despues"]:
    w_ = sl(*VENT[vk])
    est = rr(h, "BAQ", dh, pre, w_)
    pv = p_vals(est, [rr(h, d, dh, pre, w_) for d in big])
    print(f"  placebos solo donantes >=20/mes (n={len(big)}) {vk}: p_baja {pv['p_baja']:.3f} p_alta {pv['p_alta']:.3f} p2c {pv['p_2c']:.3f}")

print("=== 5. Potencia / efecto minimo detectable (ventana tregua sep25-ene26, previo largo)")
for nm, t, dons in [("homicidio", h, dh), ("extorsion", e, de)]:
    win = sl(*VENT["anuncio"])
    est = rr(t, "BAQ", dons, pre, win)
    sp = np.sort([rr(t, d, dons, pre, win) for d in dons])
    tp = np.sort(placebos_tiempo(t, "BAQ", dons, len(pre), len(win)))
    # una cola (baja): p=(1+k)/(n+1)<=0.10
    ks = int(np.floor(0.10 * (len(sp) + 1) - 1)); kt = int(np.floor(0.10 * (len(tp) + 1) - 1))
    cs, ct = sp[ks], tp[kt]  # est <= c  -> passes (k placebos strictly below... approx)
    # exact: need #(pl <= est) <= ks  -> est < sp[ks]
    c1 = min(cs, ct)
    # dos colas
    sa, ta = np.sort(np.abs(sp))[::-1], np.sort(np.abs(tp))[::-1]
    c2 = -max(sa[ks], ta[kt])
    obs_w = t.BAQ.to_numpy()[win].sum(); obs_p = t.BAQ.to_numpy()[pre].sum()
    sd_pois = np.sqrt(1 / obs_w + 1 / obs_p)
    sd_emp = tp.std(ddof=1)
    print(f"  {nm}: est {100*np.expm1(est):+.1f}% | umbral 1 cola espacial {100*np.expm1(cs):+.1f}% temporal {100*np.expm1(ct):+.1f}% -> ambos {100*np.expm1(c1):+.1f}%"
          f" | umbral 2 colas ambos {100*np.expm1(c2):+.1f}% | sd Poisson {sd_pois:.3f} sd placebos temporales {sd_emp:.3f}")
    for lab, sd in [("Poisson", sd_pois), ("empirica", sd_emp)]:
        for c, cl in [(c1, "1 cola"), (c2, "2 colas")]:
            mde50 = 100 * np.expm1(c)
            mde80 = 100 * np.expm1(c - 0.8416 * sd)
            print(f"     MDE ({cl}, ruido {lab}): 50% potencia {mde50:+.1f}%, 80% potencia {mde80:+.1f}%")

print("=== 6. Sicariato corregido por la recodificacion de 2026 (GAO)")
S = H[H._modalidad_presunta == "SICARIATO"]
hs = tabla(S)
for vk in ["anuncio", "despues"]:
    w_ = sl(*VENT[vk])
    a = rr(hs, "BAQ", dh, pre, w_)
    # BAQ sicariato vs donantes total homicidios (inmune a la recodificacion en donantes)
    mix = h[dh].copy(); mix["BAQ"] = hs["BAQ"]
    b = rr(mix, "BAQ", dh, pre, w_)
    print(f"  sicariato {vk}: vs sicariato donantes {100*np.expm1(a):+.1f}% | vs homicidio total donantes {100*np.expm1(b):+.1f}%")

print("=== 7. Resto del Atlantico antes de la tregua")
resto = H[(H.cod_depto == "08") & (H.unidad != "BAQ")]
r = resto.groupby("mes").n.sum().reindex(MESES, fill_value=0)
ry = pd.DataFrame({"resto": r, "pool": h[dh].sum(1)}); ry["y"] = ry.index.str[:4]
print("  resto Atlantico por anio, ene-ago:", ry[ry.index.str[5:7] <= "08"].loc["2018-01":].groupby("y").resto.sum().to_dict())
print("  resto Atlantico por anio, completo:", ry.loc["2018-01":].groupby("y").resto.sum().to_dict())
print("  mensual 2025-01..2026-10:", r.loc["2025-01":].to_dict())
for a, b, c, d in [("2024-01", "2024-08", "2025-01", "2025-08"), ("2022-01", "2024-08", "2024-09", "2025-08"), ("2022-01", "2023-12", "2025-01", "2025-08")]:
    n0, n1 = r.loc[a:b].sum(), r.loc[c:d].sum()
    m0, m1 = len(r.loc[a:b]), len(r.loc[c:d])
    # condicional binomial (Poisson rate comparison)
    res = stats.binomtest(int(n1), int(n0 + n1), m1 / (m0 + m1), alternative="greater")
    print(f"  {a}..{b}: {n0} en {m0}m ({n0/m0:.2f}/m) vs {c}..{d}: {n1} en {m1}m ({n1/m1:.2f}/m): razon {n1/m1/(n0/m0):.2f}, p una cola {res.pvalue:.4f}")
# tendencia relativa al pool en el previo
lr = np.log((r + 0.5) / h[dh].sum(1))
bb, aa = np.polyfit(x[pre], lr.to_numpy()[pre], 1)
print(f"  tendencia log(resto/pool) 2022-01..2025-08: {100*np.expm1(12*bb):+.1f}%/anio")
# Poisson GLM via statsmodels-free IRLS: resto ~ exp(a + b*t) * pool
yv = r.to_numpy(float)[pre]; off = np.log(h[dh].sum(1).to_numpy(float)[pre]); X = np.c_[np.ones(len(pre)), (x[pre] - x[pre].mean()) / 12]
beta = np.zeros(2)
for _ in range(50):
    mu = np.exp(X @ beta + off); W = mu; z_ = X @ beta + (yv - mu) / mu
    beta = np.linalg.solve(X.T @ (W[:, None] * X), X.T @ (W * z_))
cov = np.linalg.inv(X.T @ (mu[:, None] * X)); phi = np.sum((yv - mu) ** 2 / mu) / (len(yv) - 2)
print(f"  Poisson tendencia relativa resto: {100*np.expm1(beta[1]):+.1f}%/anio, z={beta[1]/np.sqrt(cov[1,1]*phi):.2f} (cuasi-Poisson, phi={phi:.2f})")
yv = h.BAQ.to_numpy(float)[pre]; beta = np.zeros(2)
for _ in range(50):
    mu = np.exp(X @ beta + off); z_ = X @ beta + (yv - mu) / mu
    beta = np.linalg.solve(X.T @ (mu[:, None] * X), X.T @ (mu * z_))
cov = np.linalg.inv(X.T @ (mu[:, None] * X)); phi = np.sum((yv - mu) ** 2 / mu) / (len(yv) - 2)
print(f"  Poisson tendencia relativa BAQ homicidio: {100*np.expm1(beta[1]):+.1f}%/anio, z={beta[1]/np.sqrt(cov[1,1]*phi):.2f} (cuasi-Poisson, phi={phi:.2f})")

print("=== 8. SC: residuos del ajuste previo por semestre")
_, w, r0, r1, syn = sc(h, "BAQ", dh, pre, sl(*VENT["anuncio"]), True)
Yb = h.BAQ.to_numpy(float) / h.BAQ.to_numpy(float)[pre].mean()
res = pd.Series(Yb - syn, index=MESES).loc["2022-01":"2025-08"]
print(res.groupby(res.index.str[:4] + np.where(res.index.str[5:7] <= "06", "a", "b")).mean().round(3).to_dict())

print("=== 9. Multiplicidad")
P = pd.read_csv("results/estimaciones.csv")
pc = [c for c in P.columns if c.startswith("p_")]
v = P[pc].to_numpy().ravel()
print(f"  p-valores en estimaciones.csv: {v.size}; <=0.10: {(v <= 0.10).sum()}")
