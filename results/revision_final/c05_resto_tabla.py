"""Filas de tabla_final.csv no cubiertas por c01/c03."""
import contextlib, io, sys
sys.path.insert(0, "results/revision_final"); sys.dont_write_bytecode = True
with contextlib.redirect_stdout(io.StringIO()):
    from c01_cifras import *
f = lambda l: [(u, (P(t), P(t) + L - 1), (P(t) - 5, P(t) - 1)) for u, t, L in l]
F = [("76109", "2025-02", 5), ("27001", "2024-09", 3), ("BAQ", "2026-02", 5)]
ex(h, f(F), "final tres"); ex(h, f(F + [("76109", "2023-05", 3)]), "final + abr 2023"); ex(e, f(F), "final extorsion")
for K in (12, 36): ex(h, ep(BASE, 5, K), f"previo {K}")
ex(h, ep(BASE[:2] + [("BAQ", "2023-09")]), "BAQ ago 2023"); ex(h, ep(BASE[:2] + [("BAQ", "2024-01")]), "BAQ dic 2023")
ex(h, ep([BASE[0], BASE[2]]), "sin Quibdo"); ex(h, ep([BASE[0]]), "solo Bna"); ex(h, ep([BASE[1]]), "solo Quibdo")
ex(h, ep([("76109", "2023-09"), ("27001", "2025-01"), ("ABU", "2022-09")]), "renovadas + Aburra")
