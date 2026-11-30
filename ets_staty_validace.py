# -*- coding: utf-8 -*-
"""Validace výstupů ets_staty_rozklad.py: (1) reprodukce ČR, (2) součty po státech vs. soubor, (3) namátková kontrola zařízení."""
import sys, numpy as np, pandas as pd
import ets_staty_rozklad as m
xlsx = sys.argv[1]; out = m.Path(sys.argv[2])
df, filtr, raw = m.nacti_vse(xlsx)
sl = m.nacti_sloucovani()
# 1) reprodukce ČR (X=0, bez ručních výjimek, sloučení Ledvic) vs. ets_cz_citlivost.csv
R = m.analyzuj_stat(df, "CZ", 2025, sl, near_zero=0.0)
c = R["agg"][m.CATS].sum() / 1e6
rep = pd.DataFrame({"ukazatel": ["pokles_celkem_Mt", "zavrena_Mt", "nova_Mt", "pokracujici_Mt", "mimo_rozsah_Mt"],
                    "novy_skript": [-c.sum(), c["zavrena"], c["nova"], c["pokracujici"], c["mimo_rozsah"]],
                    "ets_cz_citlivost.csv": [27.68, -2.45, 0.09, -25.32, -0.00]}).round(2)
rep["shoda"] = (rep.novy_skript - rep["ets_cz_citlivost.csv"]).abs() <= 0.011
print(rep.to_string(index=False)); assert rep.shoda.all()
rep.to_csv(out / "ets_validace_reprodukce_cz.csv", index=False, encoding="utf-8-sig")
# 2) součty
v = pd.read_csv(out / "ets_validace_soucty.csv")
print("max rozdíl součtů emisí po státech vs. soubor [t]:", v.max_abs_rozdil_t.max())
assert v.max_abs_rozdil_t.max() < 1e-3
tot_raw = sum(pd.to_numeric(df[f"VERIFIED_EMISSIONS_{y}"], errors="coerce").fillna(0).sum() for y in [2013, 2025])
S = pd.read_csv(out / "ets_souhrn_staty.csv")
print("počet zařízení: soubor (stacionární)", len(df), "| součet po státech", int(S.n_zarizeni.sum()), "| po sloučení", int(v.n_zarizeni_po_slouceni.sum()))
assert len(df) == v.n_zarizeni_soubor.sum() + 0 and S.n_zarizeni.sum() == v.n_zarizeni_po_slouceni.sum()
print("rozdíl = sloučená zařízení:", len(df) - int(S.n_zarizeni.sum()))
# nic nezmizelo kvůli filtru: vyřazené řádky nemají stacionární kód činnosti a jsou letecké/námořní
acc = raw.ACCOUNT_TYPE.astype(str).str.upper()
vyr = raw[~raw.index.isin(df.index)]
print("vyřazené řádky podle typu účtu a kódu:", vyr.groupby([vyr.ACCOUNT_TYPE, vyr.MAIN_ACTIVITY_TYPE_CODE]).size().to_dict())
assert vyr.MAIN_ACTIVITY_TYPE_CODE.isin([10, 50, 60]).all() or not acc[vyr.index].str.startswith("OPERATOR").any()
# 3) namátková kontrola 5 zařízení: nezávisle z původního řádku najdu první rok E==0 po E>0
rows = []
for kod, name_part in [("CZ", "TAMEH"), ("DE", "Kraftwerk Wilhelmshaven"), ("NL", "Maasvlakte Powerplant 3"), ("PL", None), ("BE", None)]:
    d = raw[(raw.REGISTRY_CODE == kod) & raw.ACCOUNT_TYPE.str.startswith("OPERATOR")]
    if name_part:
        d = d[d.INSTALLATION_NAME.astype(str).str.contains(name_part, case=False)]
    else:
        top = pd.read_csv(out / kod / f"ets_{kod.lower()}_top10_zavrena.csv").iloc[1]
        d = d[d.INSTALLATION_NAME == top["název"]]
    r = d.iloc[0]
    e = {y: pd.to_numeric(r[f"VERIFIED_EMISSIONS_{y}"], errors="coerce") for y in range(2013, 2026)}
    ys = [y for y in range(2013, 2025) if e[y] > 0 and not (e[y + 1] > 0)]
    kl = pd.read_csv(out / kod / f"ets_{kod.lower()}_zarizeni_klasifikace.csv").set_index("INSTALLATION_IDENTIFIER").loc[r.INSTALLATION_IDENTIFIER]
    rok_skript = [y for y in range(2014, 2026) if kl[str(y)] == "zavrena"]
    rows.append(dict(stat=kod, id=r.INSTALLATION_IDENTIFIER, nazev=r.INSTALLATION_NAME, E_posledni_kladny=ys[-1] if ys else None,
                     E_v_tom_roce_t=e[ys[-1]] if ys else None, rok_zavreni_rucne=(ys[-1] + 1) if ys else None, rok_zavreni_skript=rok_skript))
sp = pd.DataFrame(rows); print(sp.to_string(index=False))
sp.to_csv(out / "ets_validace_namatkove.csv", index=False, encoding="utf-8-sig")
print("VALIDACE OK")
