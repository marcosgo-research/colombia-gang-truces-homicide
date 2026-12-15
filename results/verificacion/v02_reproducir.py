"""Reproduce desde cero: series mensuales, razon de razones, placebos, control sintetico y z exploratorio."""
import sys
sys.path.insert(0, "results/verificacion")
import numpy as np
import pandas as pd
from comun import *

sys.stdout.reconfigure(encoding="utf-8")
pd.set_option("display.width", 250)

H, E = leer("homicidio"), leer("extorsion")
h, e = tabla(H), tabla(E)
nom = H.drop_duplicates("cod_muni").set_index("cod_muni").municipio.to_dict()
nom.update(E.drop_duplicates("cod_muni").set_index("cod_muni").municipio.to_dict())
dh, de = top_donantes(h), top_donantes(e)
print("donantes hom:", [nom[c] for c in dh])
print("donantes ext (por extorsion):", [nom.get(c, c) for c in de])
print("overlap ext donors vs hom donors:", len(set(de) & set(dh)))

ser = pd.DataFrame({"hom_BAQ": h.BAQ, "hom_don30": h[dh].sum(1), "ext_BAQ": e.BAQ, "ext_don30": e[de].sum(1)})
ser.to_csv("results/verificacion/series_mensuales.csv")
print(ser.loc["2022-01":].to_string())


def fila(nombre, t, dons, prek, vk):
    pre, win = sl(*PRE[prek]), sl(*VENT[vk])
    est = rr(t, "BAQ", dons, pre, win)
    esp = p_vals(est, [rr(t, d, dons, pre, win) for d in dons])
    tie = p_vals(est, placebos_tiempo(t, "BAQ", dons, len(pre), len(win)))
    s, w, r0, r1, _ = sc(t, "BAQ", dons, pre, win, True)
    psc = p_vals(s, [sc(t, d, dons, pre, win) for d in dons])
    obs = t.BAQ.to_numpy()[win].sum()
    return dict(res=nombre, pre=prek, ventana=vk, obs=int(obs), esperado=round(obs / np.exp(est), 1),
                cambio=round(100 * np.expm1(est), 1), pe_baja=round(esp["p_baja"], 3), pe_alta=round(esp["p_alta"], 3),
                pe_2c=round(esp["p_2c"], 3), pt_baja=round(tie["p_baja"], 3), pt_alta=round(tie["p_alta"], 3),
                pt_2c=round(tie["p_2c"], 3), n_t=tie["n"], sc=round(100 * np.expm1(s), 1),
                psc_baja=round(psc["p_baja"], 3), psc_alta=round(psc["p_alta"], 3), psc_2c=round(psc["p_2c"], 3))


filas = []
for vk in VENT:
    filas.append(fila("homicidio", h, dh, "largo", vk))
for vk in VENT:
    filas.append(fila("homicidio", h, dh, "corto", vk))
for vk in VENT:
    filas.append(fila("hom sin paz", h, top_donantes(h, excluir=PAZ), "largo", vk))
for vk in VENT:
    filas.append(fila("extorsion", e, de, "largo", vk))
for vk in VENT:
    filas.append(fila("extorsion (donantes hom)", e, dh, "largo", vk))
resto = H[(H.cod_depto == "08") & (H.unidad != "BAQ")]
hr = h.drop(columns="BAQ").copy()
hr["BAQ"] = tabla(resto.assign(unidad="BAQ"))["BAQ"]
for vk in VENT:
    filas.append(fila("resto Atlantico", hr, dh, "largo", vk))
T = pd.DataFrame(filas)
T.to_csv("results/verificacion/reproduccion.csv", index=False)
print(T.to_string())

P = pd.read_csv("results/estimaciones.csv")
print(P[(P.spec.isin(["principal", "previo corto", "sin paz urbana", "desplazamiento"])) & (P.resultado.isin(["homicidio", "extorsion", "homicidio resto Atlantico"]))][
    ["resultado", "spec", "ventana", "obs", "esperado", "cambio", "p_esp_baja", "p_esp_2c", "p_tie_baja", "p_tie_2c", "cambio_sc", "p_sc_baja", "p_sc_2c"]].to_string())

# SC: pesos, ajuste previo y ratio RMSPE post/pre (Abadie)
pre = sl(*PRE["largo"])
win = sl(*VENT["anuncio"])
s, w, r0, r1, syn = sc(h, "BAQ", dh, pre, win, True)
print("SC pesos >0.02:", {nom[k]: round(v, 3) for k, v in w.items() if v > 0.02})
rmv = np.array([sc(h, d, dh, pre, win, True)[2] for d in dh])
print("SC RMSPE pre BAQ %.3f; placebos mediana %.3f; BAQ rank %d of %d (1=best)" % (r0, np.median(rmv), (rmv < r0).sum() + 1, len(rmv) + 1))
Yb = h.BAQ.to_numpy(float) / h.BAQ.to_numpy(float)[pre].mean()
print("BAQ pre: corr(real, synth) = %.3f" % np.corrcoef(Yb[pre], syn[pre])[0, 1])
sm = pd.Series(Yb[pre]).rolling(3, center=True, min_periods=1).mean().to_numpy()
print("BAQ pre (smoothed target): R2 = %.3f" % (1 - np.sum((sm - pd.Series(syn[pre]).rolling(3, center=True, min_periods=1).mean().to_numpy()) ** 2) / np.sum((sm - sm.mean()) ** 2)))
for vk in ["anuncio", "despues"]:
    win = sl(*VENT[vk])
    rat = []
    for u in ["BAQ"] + dh:
        _, _, a, b, _ = sc(h, u, dh, pre, win, True)
        rat.append(b / a)
    rat = np.array(rat)
    print(vk, "post/pre RMSPE ratio BAQ %.2f, p = %.3f" % (rat[0], (1 + (rat[1:] >= rat[0]).sum()) / len(rat)))


def z(t, u, dons, win):
    pre = sl(*PRE["largo"])
    ps = placebos_tiempo(t, u, dons, len(pre), len(win))
    return rr(t, u, dons, pre, win) / np.sqrt(np.mean(ps ** 2))


out = []
for nm, t, dons in [("homicidio", h, dh), ("homicidio 12", h, dh[:12]), ("extorsion", e, de)]:
    for vk in VENT:
        win = sl(*VENT[vk])
        zb = z(t, "BAQ", dons, win)
        zd = [z(t, d, dons, win) for d in dons]
        pv = p_vals(zb, zd)
        out.append(dict(res=nm, ventana=vk, z=round(zb, 2), p_baja=round(pv["p_baja"], 3), p_alta=round(pv["p_alta"], 3), p_2c=round(pv["p_2c"], 3)))
print(pd.DataFrame(out).to_string())
pd.DataFrame(out).to_csv("results/verificacion/reproduccion_z.csv", index=False)
