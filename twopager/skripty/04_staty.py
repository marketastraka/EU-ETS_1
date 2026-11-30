# -*- coding: utf-8 -*-
"""Státy EU: rozklad poklesu emisí 2013 → 2024 (stacionární zařízení; vše a jen průmysl bez spalování paliv).
Využívá funkce z ets_staty_rozklad.py (stejná metodika jako u ČR; práh „téměř nula“ 5 %, bez ručních přeřazení).
Spuštění: python3 -I 04_staty.py <složka s ets_staty_rozklad.py> <výstupní složka data/> <xlsx EUTL>"""
import sys, importlib.util, numpy as np, pandas as pd
SK, OUT, XLSX = sys.argv[1], sys.argv[2], sys.argv[3]
sys.argv = [sys.argv[0], XLSX, "/tmp/ets_tmp_out"]
spec = importlib.util.spec_from_file_location("es", f"{SK}/ets_staty_rozklad.py"); es = importlib.util.module_from_spec(spec); spec.loader.exec_module(es)
LAST = 2024
df, _, _ = es.nacti_vse(XLSX)
sl = es.nacti_sloucovani()
rows = []
for var, kody in [("vse", []), ("prumysl", [1, 20])]:
    es.BEZ_ENERGETIKY = bool(kody)
    d = df[~df.MAIN_ACTIVITY_TYPE_CODE.isin(kody)].copy() if kody else df
    for kod in sorted(d.REGISTRY_CODE.unique()):
        dd = d[d.REGISTRY_CODE == kod]
        tot = pd.to_numeric(dd["VERIFIED_EMISSIONS_2013"], errors="coerce").fillna(0).sum()
        if tot <= 0: continue
        R = es.analyzuj_stat(d, kod, LAST, sl)
        c = R["agg"][es.CATS].sum(); e0 = R["agg"]["emise_celkem"].iloc[0] - R["agg"]["celkem_zmena"].iloc[0]; e1 = R["agg"]["emise_celkem"].iloc[-1]
        h = es.hruby_pokles(c)
        rows.append({"varianta": var, "stat": kod, "emise_2013_Mt": e0 / 1e6, "emise_2024_Mt": e1 / 1e6, "zmena_pct": 100 * (e1 - e0) / e0 if e0 else np.nan,
                     "pokracujici_pct": 100 * c["pokracujici"] / e0, "zavrena_pct": 100 * c["zavrena"] / e0, "nova_pct": 100 * c["nova"] / e0,
                     "mimo_rozsah_pct": 100 * (c["mimo_rozsah"] + c["nejasne"]) / e0,
                     "pokracujici_Mt": c["pokracujici"] / 1e6, "zavrena_Mt": c["zavrena"] / 1e6, "nova_Mt": c["nova"] / 1e6, "mimo_rozsah_Mt": (c["mimo_rozsah"] + c["nejasne"]) / 1e6,
                     "podil_zavrena_na_hrubem_poklesu_pct": 100 * -c["zavrena"] / h if h else np.nan})
pd.DataFrame(rows).to_csv(f"{OUT}/g5n_eu_staty_2024.csv", index=False, encoding="utf-8-sig")
print(pd.DataFrame(rows).round(1).to_string())
