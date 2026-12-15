"""Auditoria de la fuente: duplicados, cambios de definicion, copia archivada, meses recientes."""
import sys, json
sys.path.insert(0, "results/verificacion")
import numpy as np
import pandas as pd
from comun import *

sys.stdout.reconfigure(encoding="utf-8")
pd.set_option("display.width", 250)
pd.set_option("display.max_columns", 40)

H, E = leer("homicidio"), leer("extorsion")
H["y"] = H.mes.str[:4]
B = H[H.unidad == "BAQ"]
# 1. duplicados exactos por mes en BAQ (sin ID de victima no prueban error)
cols = ["fecha_hecho", "cod_muni", "zona", "sexo", "arma_medio", "_modalidad_presunta", "spoa_caracterizacion", "cantidad"]
B2 = B[B.mes >= "2024-01"].copy()
B2["dup"] = B2.duplicated(cols, keep=False)
print("BAQ share of rows in exact-duplicate groups by month:\n", B2.groupby("mes").dup.mean().round(2).to_string())
Hn = H[H.mes >= "2024-01"].copy()
Hn["dup"] = Hn.duplicated(cols, keep=False)
print("Nacional share dup by half-year:", Hn.groupby(Hn.mes.str[:4] + np.where(Hn.mes.str[5:7] <= "06", "a", "b")).dup.mean().round(3).to_dict())
# same-day same-place counts distribution BAQ 2025 vs 2026 (multi-victim events)
g = B.groupby(["fecha_hecho", "cod_muni"]).n.sum()
g = g.reset_index()
g["per"] = np.where(g.fecha_hecho < "2026-02", "pre", "2026feb+")
print("BAQ victims per (day,muni):", g[g.fecha_hecho >= "2024-01"].groupby("per").n.describe().to_string())
# cantidad>1 in BAQ
print("BAQ rows with cantidad>1 by year:", B[B.n > 1].groupby("y").n.agg(["size", "sum"]).to_dict())

# 2. composicion BAQ
B3 = B[B.mes >= "2024-01"].copy()
B3["per"] = np.select([B3.mes < "2025-09", B3.mes < "2026-02", B3.mes < "2026-09"], ["a_pre(2024-01..2025-08)", "b_tregua", "c_despues"], "d_sepoct")
for c in ["cod_muni", "spoa_caracterizacion", "_modalidad_presunta", "arma_medio", "zona", "sexo"]:
    t = pd.crosstab(B3[c], B3.per, values=B3.n, aggfunc="sum", normalize="columns").round(3)
    t = t[(t.max(axis=1) > 0.01)]
    print("=== BAQ composition", c); print(t.to_string())
# day-of-month / weekday 2026
B3["dia"] = B3.fecha_hecho.str[8:10].astype(int)
print("BAQ share of victims dated day 1 of month:", B3.groupby("per").apply(lambda x: (x.n * (x.dia == 1)).sum() / x.n.sum()).round(3).to_dict())

# 3. modalidad nacional por mes: cambio de codificacion 2026
D = H[H.mes >= "2025-01"]
t = pd.crosstab(D.mes, D._modalidad_presunta, values=D.n, aggfunc="sum").fillna(0)
keep = ["SICARIATO", "ATACADOS POR GAO O GAO-R", "RIÑAS", "ENFRENTAMIENTO ENTRE CRIMEN ORGANIZADO", "ENFRENTAMIENTO ENTRE DELINCUENCIA ORGANIZADA", "POR ESTABLECER"]
print("=== Nacional modalidad por mes"); print(t[keep].astype(int).to_string())
dh = top_donantes(tabla(H))
Dd = D[D.unidad.isin(dh)]
td = pd.crosstab(Dd.mes, Dd._modalidad_presunta == "SICARIATO", values=Dd.n, aggfunc="sum").fillna(0)
td["share_sic"] = (td[True] / td.sum(1)).round(3)
tb = pd.crosstab(B[B.mes >= "2025-01"].mes, B[B.mes >= "2025-01"]._modalidad_presunta == "SICARIATO", values=B[B.mes >= "2025-01"].n, aggfunc="sum").fillna(0)
td["BAQ_share_sic"] = (tb[True] / tb.sum(1)).round(3)
print("=== donantes y BAQ: proporcion sicariato por mes"); print(td.to_string())

# 4. copia archivada (2025-07-22) frente a la actual, todos los meses
O = pd.read_csv(RAW + "homicidio_2025-07-22.csv", dtype=str, keep_default_na=False)
O["n"] = O.CANTIDAD.astype(int)
O["mes"] = pd.to_datetime(O["FECHA HECHO"], format="%d/%m/%Y").dt.strftime("%Y-%m")
print("archivo: meses", O.mes.min(), O.mes.max(), "filas ultimo mes", (O.mes == O.mes.max()).sum())
O["unidad"] = np.where(O.COD_MUNI.isin(METRO), "BAQ", O.COD_MUNI)
cmp = pd.DataFrame({"pais_arch": O.groupby("mes").n.sum(), "pais_hoy": H.groupby("mes").n.sum(),
                    "baq_arch": O[O.unidad == "BAQ"].groupby("mes").n.sum(), "baq_hoy": B.groupby("mes").n.sum(),
                    "don_arch": O[O.unidad.isin(dh)].groupby("mes").n.sum(), "don_hoy": H[H.unidad.isin(dh)].groupby("mes").n.sum()}).fillna(0)
cmp = cmp.loc[:O.mes.max()]
cmp["y"] = cmp.index.str[:4]
ann = cmp.groupby("y").sum()
ann["rev_pais_%"] = (100 * (ann.pais_hoy / ann.pais_arch - 1)).round(2)
ann["rev_baq_%"] = (100 * (ann.baq_hoy / ann.baq_arch - 1)).round(2)
ann["rev_don_%"] = (100 * (ann.don_hoy / ann.don_arch - 1)).round(2)
print("=== archivo jul-2025 vs hoy por anio"); print(ann.to_string())
m = cmp.loc["2024-01":].copy()
for k in ["pais", "baq", "don"]:
    m[f"rev_{k}_%"] = (100 * (m[f"{k}_hoy"] / m[f"{k}_arch"] - 1)).round(1)
print(m.to_string())
# revision por antiguedad del mes en el archivo (meses antes de 2025-07)
# 5. copia nov-2026 vs actual: por mes y BAQ
j = json.load(open(RAW + "homicidio_2026-11-29.json", encoding="utf-8"))
cn = [c["fieldName"] for c in j["meta"]["view"]["columns"]]
N = pd.DataFrame(j["data"], columns=cn)
N["n"] = N.cantidad.astype(int)
N["mes"] = N.fecha_hecho.str[:7]
N["unidad"] = np.where(N.cod_muni.isin(METRO), "BAQ", N.cod_muni)
dif = (N.groupby(["mes", "unidad"]).n.sum() - H.groupby(["mes", "unidad"]).n.sum()).fillna(-999)
print("nov-2026 vs hoy: celdas (mes,unidad) distintas:", int((dif != 0).sum()), "max mes", N.mes.max())
print("rowsUpdatedAt nov copy:", pd.to_datetime(j["meta"]["view"]["rowsUpdatedAt"], unit="s"))
for f in ["homicidio_meta.json", "extorsion_meta.json"]:
    mm = json.load(open(RAW + f, encoding="utf-8"))
    v = mm.get("view", mm)
    print(f, "rowsUpdatedAt", pd.to_datetime(v.get("rowsUpdatedAt", 0), unit="s"), "| desc:", str(v.get("description", ""))[:400].replace("\n", " "))

# 6. meses recientes: nacional y donantes vs mismo mes anio anterior
nat = H.groupby("mes").n.sum()
nate = E.groupby("mes").n.sum()
r = pd.DataFrame({"hom_nac": nat, "hom_nac_yoy_%": (100 * (nat / nat.shift(12) - 1)).round(1), "ext_nac": nate,
                  "ext_nac_yoy_%": (100 * (nate / nate.shift(12) - 1)).round(1)}).loc["2025-01":]
print("=== nacional por mes"); print(r.to_string())
