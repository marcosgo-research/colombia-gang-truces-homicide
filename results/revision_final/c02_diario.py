"""Homicidios por dia alrededor de las fechas de inicio y final."""
import pandas as pd
d = pd.read_csv("data/raw/homicidio.csv", dtype=str)
d["c"] = d.cantidad.astype(int); d["f"] = pd.to_datetime(d.fecha_hecho.str[:10])
M = {"08001", "08758", "08433", "08296", "08573"}
s = lambda cod: d[d.cod_muni.isin(cod)].groupby("f").c.sum().reindex(pd.date_range("2015-01-01", "2026-10-31"), fill_value=0)
B, Q, A = s({"76109"}), s({"27001"}), s(M)
print("Buenaventura jul-oct 2022:", {str(k.date()): int(v) for k, v in B["2022-08-01":"2022-10-31"].items() if v})
print("Buenaventura dic22-may23:", {str(k.date()): int(v) for k, v in B["2022-12-01":"2023-05-10"].items() if v})
for a, z in [("2022-08-28", "2022-09-20"), ("2022-09-01", "2022-09-30"), ("2023-01-04", "2023-04-08"), ("2023-04-09", "2023-04-30")]:
    print("Bna", a, z, int(B[a:z].sum()))
for a, z in [("2026-01-01", "2026-01-20"), ("2026-01-21", "2026-01-31"), ("2025-10-02", "2026-01-20"), ("2025-08-27", "2025-10-01"), ("2025-08-01", "2025-08-22"), ("2025-08-23", "2025-08-31")]:
    n = A[a:z]; print("BAQ", a, z, int(n.sum()), len(n), round(n.mean(), 2))
for a, z in [("2022-12-01", "2022-12-15"), ("2022-12-16", "2022-12-31")]:
    print("Qbd", a, z, int(Q[a:z].sum()))
m = s({"76109"}).resample("MS").sum()
print("Bna abr-ago 2022 vs 18 meses previos (oct2020-mar2022):", m["2022-04":"2022-08"].mean(), m["2020-10":"2022-03"].mean(), m["2020-10":"2022-09"].mean())
print(m["2020-10":"2022-09"].astype(int).to_list())
