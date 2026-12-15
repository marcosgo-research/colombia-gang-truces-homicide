"""Verificacion independiente: auditoria de datos crudos (no importa modulos del proyecto)."""
import sys, json
import pandas as pd, numpy as np
sys.stdout.reconfigure(encoding="utf-8")
R = "data/raw/"
H = pd.read_csv(R + "homicidio.csv", dtype=str, keep_default_na=False)
E = pd.read_csv(R + "extorsion.csv", dtype=str, keep_default_na=False)
O = pd.read_csv(R + "homicidio_2025-07-22.csv", dtype=str, keep_default_na=False)
for nm, d in [("H", H), ("E", E), ("O", O)]:
    print("=====", nm, d.shape)
    for c in d.columns:
        lens = d[c].str.len().value_counts().sort_index().to_dict()
        print(f"  {c}: nunique={d[c].nunique()} lens={dict(list(lens.items())[:8])}")
# dates
for nm, d, col in [("H", H, "fecha_hecho"), ("E", E, "fecha_hecho"), ("O", O, "FECHA HECHO")]:
    s = d[col]
    print(nm, "date formats sample", s.str.len().value_counts().to_dict(), s.min(), s.max())
    if nm != "O":
        print("  non-midnight times:", (~s.str.endswith("T00:00:00.000")).sum())
# cantidad
for nm, d, col in [("H", H, "cantidad"), ("E", E, "cantidad"), ("O", O, "CANTIDAD")]:
    v = pd.to_numeric(d[col], errors="coerce")
    print(nm, "cantidad NaN", v.isna().sum(), "value counts", v.value_counts().sort_index().to_dict())
# padding of codes
for nm, d, cm, cd in [("H", H, "cod_muni", "cod_depto"), ("E", E, "cod_muni", "cod_depto"), ("O", O, "COD_MUNI", "COD_DEPTO")]:
    print(nm, "cod_muni len", d[cm].str.len().value_counts().to_dict(), "cod_depto len", d[cd].str.len().value_counts().to_dict())
    print("  muni not starting with depto:", (d[cm].str[:2] != d[cd].str.zfill(2)).sum())
    bad = d[d[cm].str.len() != 5]
    if len(bad):
        print("  examples unpadded:", bad[[cm, cd]].drop_duplicates().head(10).values.tolist())
    # Atlantico by name
    dep = "departamento" if "departamento" in d else "DEPARTAMENTO"
    at = d[d[dep].str.upper().str.contains("ATL")]
    print("  Atlantico codes:", at[cm].value_counts().head(30).to_dict())
    mun = "municipio" if "municipio" in d else "MUNICIPIO"
    print("  muni names per code (Atl):", at.groupby(cm)[mun].unique().to_dict())
# exact duplicates
for nm, d in [("H", H), ("E", E), ("O", O)]:
    dup = d.duplicated(keep=False)
    print(nm, "exact-duplicate rows:", d.duplicated().sum(), "of", len(d))
# duplicates by year for H
H["y"] = H.fecha_hecho.str[:4]
print("H dup rows by year:", H[H.drop(columns="y").duplicated()].groupby("y").size().to_dict())
print("H rows by year:", H.groupby("y").size().to_dict())
print("H cantidad sum by year:", H.assign(c=H.cantidad.astype(int)).groupby("y").c.sum().to_dict())
E["y"] = E.fecha_hecho.str[:4]
print("E rows by year:", E.groupby("y").size().to_dict())
# categorical columns over time in H
for c in ["spoa_caracterizacion", "_modalidad_presunta", "arma_medio", "zona", "sexo"]:
    t = pd.crosstab(H[c], H.y)
    print("=== H", c, "by year (2018+)")
    print(t.loc[:, [y for y in t.columns if y >= "2018"]].to_string())
