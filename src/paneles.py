"""Construye los paneles mensuales completos desde data/raw (solo hace falta si se parte de los crudos)."""
import pandas as pd

METRO = {"08001", "08758", "08433", "08296", "08573"}
ABURRA = {"05001", "05088", "05360", "05266", "05631", "05380", "05129", "05308", "05212", "05079"}
MESES = pd.period_range("2015-01", "2026-10", freq="M")

if __name__ == "__main__":
    nombres = {}
    for n in ("homicidio", "extorsion"):
        d = pd.read_csv(f"data/raw/{n}.csv", dtype=str)
        d["cantidad"] = d.cantidad.astype(int)
        d["mes"] = pd.to_datetime(d.fecha_hecho.str[:10]).dt.to_period("M")
        nombres |= d.drop_duplicates("cod_muni").set_index("cod_muni").municipio.to_dict()
        d["u"] = d.cod_muni.where(~d.cod_muni.isin(METRO), "BAQ")
        d["u"] = d.u.where(~d.u.isin(ABURRA), "ABURRA")
        p = d.pivot_table(index="mes", columns="u", values="cantidad", aggfunc="sum").reindex(MESES).fillna(0).astype(int)
        p.index.name = "mes"
        p.to_csv(f"data/processed/panel_{n}.csv")
    nombres |= {"BAQ": "AREA METROPOLITANA DE BARRANQUILLA", "ABURRA": "VALLE DE ABURRA"}
    pd.Series(nombres, name="municipio").rename_axis("codigo").sort_index().to_csv("data/processed/municipios.csv")
