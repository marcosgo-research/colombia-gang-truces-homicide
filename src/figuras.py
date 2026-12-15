"""Figuras del articulo, desde los paneles y results/tabla_final.csv."""
import pandas as pd
from final import A, B, BASE, DON, Q, M, h
import orx_figstyle as S

S.use_style()
fig, axs = S.figure_grid(1, 3, width=6.75, ratio=0.37, sharey=True)
for ax, u, nom in zip(axs, (B, Q, A), ("Buenaventura", "Quibdó", "Barranquilla (área metr.)")):
    m = M(BASE[u])
    r = pd.period_range(m - 24, m + 11, freq="M")
    g = lambda c: h.loc[r, c].sum(axis=1) / h.loc[r[:24], c].sum(axis=1).mean() * 100
    x = list(range(-24, 12))
    ax.axvspan(-0.5, 4.5, color="#dce9f5", lw=0)
    ax.axhline(100, color="#cccccc", lw=0.6)
    ax.plot(x, g(DON), color="#8a8a8a", lw=1, ls="--", label="31 municipios de comparación")
    ax.plot(x, g([u]), color=S.PALETTE["red"], lw=1.3, label="Ciudad con tregua")
    ax.set_xlabel("Meses desde el inicio")
    ax.set_xticks([-24, -12, 0, 11])
    ax.set_ylim(0, 215)
axs[0].set_ylabel("Homicidios (100 = media previa)")
S.panel_labels(axs, ["(a) Buenaventura", "(b) Quibdó", "(c) Barranquilla (área metr.)"], weight="normal")
fig.legend(*axs[0].get_legend_handles_labels(), loc="outside upper center", ncol=2, frameon=False)
S.save(fig, "paper/figs/tres_ciudades")

T = pd.read_csv("results/tabla_final.csv").set_index("analisis")
K = ["Principal: 5 meses, previo 24", "Ponderado por homicidios esperados", "Solo Buenaventura", "Solo Quibdó", "Solo Barranquilla", "Sin Buenaventura", "Ventana de 3 meses",
     "Ventana de 9 meses", "Ventana de 12 meses", "Previo de 6 meses", "Previo de 12 meses", "Previo de 36 meses", "Barranquilla desde la firma", "Barranquilla desde ago. 2023",
     "Barranquilla desde dic. 2023", "Fecha falsa, 6 meses antes", "Treguas renovadas y Aburrá"]
t = T.loc[K]
fig, ax = S.figure(width=5.5, ratio=0.66)
y = list(range(len(t)))[::-1]
c = [S.PALETTE["red"] if i == 0 else "#444444" for i in range(len(t))]
ax.axvline(0, color="#999999", lw=0.8)
ax.hlines(y, t.ic90_inf, t.ic90_sup, color=c, lw=1.3)
ax.scatter(t.cambio, y, color=c, s=16, zorder=3)
ax.set_yticks(y, K)
ax.set_xlabel("Cambio en homicidios frente a las ciudades de comparación (%)")
S.save(fig, "paper/figs/especificaciones")
