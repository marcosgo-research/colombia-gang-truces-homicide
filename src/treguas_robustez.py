"""EXPLORATORIO (posterior a ver los resultados v2): intentos de tumbar el resultado de inicio, y figura."""
import contextlib
import io

with contextlib.redirect_stdout(io.StringIO()):
    from treguas import *
import treguas as t
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

R = []
for s in (5, 10):  # fechas falsas: s meses antes del inicio real, sin tocar la tregua
    R.append(prueba(f"fecha falsa {s} meses antes", h, ep([(u, str(M(m) - s)) for u, m in INI])))
R.append(prueba("previo 5m", h, ep(INI, 5, 5)))
R.append(prueba("previo 8m", h, ep(INI, 5, 8)))
R.append(prueba("previo 36m", h, ep(INI, 5, 36)))
for L in (3, 4, 6, 7, 8):
    R.append(prueba(f"ventana {L}m", h, ep(INI, L)))
R.append(prueba("Barranquilla desde la firma (4m)", h, ep(INI[:2]) + [("BAQ", (M("2025-10"), M("2026-01")), (M("2023-09"), M("2025-08")))]))
T2 = pd.DataFrame(R)
# solo ciudades de comparacion grandes
todos = t.DON[:]
t.DON[:] = [c for c in todos if base[c] >= 10]
n = len(t.DON)
T2.loc[len(T2)] = prueba(f"solo {n} ciudades con 10+ al mes", h, ep(INI))
t.DON[:] = todos
T2.to_csv("results/treguas_v2_robustez.csv", index=False)
print(T2.to_string())

fig, axs = plt.subplots(1, 3, figsize=(12, 3.9), sharey=True)
for ax, (u, m), nom in zip(axs, INI, ["Buenaventura (oct. 2022)", "Quibdó (ene. 2023)", "Barranquilla, área metr. (sep. 2025)"]):
    r = pd.period_range(M(m) - 24, min(M(m) + 11, M("2026-08")), freq="M")
    g = lambda c: h.loc[r, c].sum(axis=1) / h.loc[r[:24], c].sum(axis=1).mean() * 100
    x = range(-24, len(r) - 24)
    ax.axvspan(-0.5, 4.5, color="#cfe3f5", lw=0)
    ax.axhline(100, color="#bbbbbb", lw=0.8)
    ax.plot(x, g(t.DON), color="#8a8a8a", lw=1.5, label="Municipios de comparación")
    ax.plot(x, g([u]), color="#c0392b", lw=1.9, label="Ciudad con tregua")
    ax.set_title(nom, fontsize=11, loc="left")
    ax.set_xlabel("Meses desde el inicio de la tregua")
    ax.spines[["top", "right"]].set_visible(False)
axs[0].set_ylabel("Homicidios (100 = media previa)")
axs[0].set_ylim(0)
fig.legend(*axs[0].get_legend_handles_labels(), loc="upper center", ncol=2, frameon=False)
fig.tight_layout(rect=(0, 0, 1, 0.93))
fig.savefig("figs/treguas_tres_ciudades.png", dpi=170)
