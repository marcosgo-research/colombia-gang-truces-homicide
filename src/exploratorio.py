"""Pruebas EXPLORATORIAS (no estaban en el plan v1): placebos estandarizados por el ruido de cada ciudad,
figura principal y serie del resto del Atlantico."""
import contextlib
import io

with contextlib.redirect_stdout(io.StringIO()):
    from analisis import *  # reutiliza paneles y funciones

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

pre = rng(*PREVIOS["largo"])


def z(p, u, dn, win):
    """Estimacion dividida por la raiz del cuadrado medio de los placebos temporales de la propia ciudad."""
    L, K = len(win), len(pre)
    ps = [ror(p, u, dn, MESES[i - K : i], MESES[i : i + L]) for i in range(K, len(MESES) - L + 1)
          if MESES[i + L - 1] <= pd.Period("2025-08", "M")]
    return ror(p, u, dn, pre, win) / np.sqrt(np.mean(np.square(ps)))


out = []
for nom, p, dn in [("homicidio", h, don), ("homicidio 12 mayores", h, don[:12]), ("extorsion", e, de)]:
    for wn, ab in VENTANAS.items():
        w = rng(*ab)
        zb, zd = z(p, "BAQ", dn, w), [z(p, d, dn, w) for d in dn]
        baja, dos = pval(zb, zd)
        out.append(dict(resultado=nom, ventana=wn, z=round(zb, 2), p_baja=baja, p_2c=dos))
O = pd.DataFrame(out)
O.to_csv("results/exploratorio_z.csv", index=False)
print(O.to_string())

# La ventana de la tregua contra el mismo periodo de la pre-tregua, por cada donante sacado (leave-one-out)
w = rng(*VENTANAS["anuncio sep25-ene26"])
lo = [100 * (np.exp(ror(h, "BAQ", [x for x in don if x != d], pre, w)) - 1) for d in don]
w2 = rng(*VENTANAS["despues feb-ago26"])
lo2 = [100 * (np.exp(ror(h, "BAQ", [x for x in don if x != d], pre, w2)) - 1) for d in don]
print("sacando una ciudad: tregua %.1f a %.1f; despues %.1f a %.1f" % (min(lo), max(lo), min(lo2), max(lo2)))

r = panel(resto)["BAQ"]
tri = r["2022-01":].groupby(r["2022-01":].index.asfreq("Q")).sum()
print("resto del Atlantico por trimestre\n", tri.to_string())
print(resto[resto.m >= "2025-09"].groupby("municipio").cantidad.sum().sort_values(ascending=False).head(8))

q = h.BAQ["2022-01":]
esp = h.loc["2022-01":, don].sum(axis=1)
esp = esp / esp[pre].mean() * q[pre].mean()
fig, ax = plt.subplots(figsize=(9, 4.2))
x = q.index.to_timestamp()
ax.axvspan(pd.Timestamp("2025-08-29"), pd.Timestamp("2026-01-20"), color="#cfe3f5", lw=0)
ax.plot(x, esp, color="#8a8a8a", lw=1.6)
ax.plot(x, q, color="#c0392b", lw=2)
ax.text(pd.Timestamp("2025-11-09"), 133, "Tregua", ha="center", color="#2b6ca3")
ax.text(pd.Timestamp("2024-06-20"), 100, "Área metropolitana\nde Barranquilla", ha="right", color="#c0392b")
ax.text(pd.Timestamp("2022-02-01"), 34, "Esperado según 30 municipios", color="#666666")
ax.set_ylim(0, 142)
ax.set_ylabel("Homicidios por mes")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig("figs/homicidios_tregua.png", dpi=180)
