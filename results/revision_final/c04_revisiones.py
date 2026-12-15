import pandas as pd
o = pd.read_csv("data/raw/homicidio_2025-07-22.csv", dtype=str); o["c"] = o.CANTIDAD.astype(int)
o["m"] = pd.to_datetime(o["FECHA HECHO"], format="%d/%m/%Y").dt.to_period("M")
d = pd.read_csv("data/raw/homicidio.csv", dtype=str); d["c"] = d.cantidad.astype(int); d["m"] = pd.to_datetime(d.fecha_hecho.str[:10]).dt.to_period("M")
t = pd.DataFrame({"jul25": o.groupby("m").c.sum(), "hoy": d.groupby("m").c.sum()}).fillna(0)
x = t["2003-01":"2025-07"]; print(x[x.jul25 != x.hoy]); print(x["2024-01":"2024-12"]); print(o.m.max(), o["FECHA HECHO"].isna().sum())
