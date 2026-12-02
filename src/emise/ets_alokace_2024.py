# -*- coding: utf-8 -*-
"""Bezplatné povolenky a platby vs příjmy po státech, rok 2024; seskupení do areálů s kódem činnosti.
Použití: python ets_alokace_2024.py [xlsx] [eex_revenue_csv] [vystup]
Stacionární zařízení (bez 10/50/60); free = ALLOCATION + ALLOCATION_RESERVE + ALLOCATION_TRANSITIONAL.
Areál = zařízení se stejným základem názvu (stem) ve stejném státě; kód činnosti areálu = kód jeho největšího zařízení (max emise 2013-2025)."""
import os, sys, numpy as np, pandas as pd
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from ets_spolecne import stem, AKTIVITA, EU
Y = int(os.environ.get('ETS_ROK', 2024))   # rok analýzy (výchozí 2024)
XLSX = sys.argv[1] if len(sys.argv) > 1 else "data/raw/verified_emissions_2025_en.xlsx"
EEX = sys.argv[2] if len(sys.argv) > 2 else "aukce/eu_ets_auctions_wide_revenue_eur.csv"
OUT = Path(sys.argv[3] if len(sys.argv) > 3 else ("outputs/alokace_2024" if Y == 2024 else f"outputs/alokace_{Y}")); OUT.mkdir(parents=True, exist_ok=True)
num = lambda s: pd.to_numeric(s, errors="coerce").fillna(0.0)
d = pd.read_excel(XLSX, sheet_name="data", header=2)
d = d[d.ACCOUNT_TYPE.astype(str).str.startswith("OPERATOR") & ~d.MAIN_ACTIVITY_TYPE_CODE.isin([10, 50, 60]) & d.REGISTRY_CODE.isin(EU)].copy()
d["ver"] = num(d[f"VERIFIED_EMISSIONS_{Y}"]); d["free"] = sum(num(d[f"{p}_{Y}"]) for p in ["ALLOCATION", "ALLOCATION_RESERVE", "ALLOCATION_TRANSITIONAL"])
d["free_bez_trans"] = d["free"] - num(d[f"ALLOCATION_TRANSITIONAL_{Y}"])
d["emax"] = pd.concat([num(d[f"VERIFIED_EMISSIONS_{y}"]) for y in range(2013, 2026)], axis=1).max(axis=1)
d["kod"] = d.MAIN_ACTIVITY_TYPE_CODE.astype(int)
# ---- areály
d["nazev"] = d.IDENTIFIER_IN_REG.astype(str)
bad = d.nazev.str.contains("Operator Account", case=False, na=False) | d.nazev.isin(["nan", ""])
d["stem"] = d.nazev.map(stem)
d["grp"] = np.where((d.stem.str.len() >= 6) & ~bad, d.REGISTRY_CODE + "|" + d.stem, d.REGISTRY_CODE + "|id" + d.INSTALLATION_IDENTIFIER.astype(str))
main = d.loc[d.groupby("grp").emax.idxmax()].set_index("grp")
ar = d.groupby("grp").agg(stat=("REGISTRY_CODE", "first"), zarizeni=("INSTALLATION_IDENTIFIER", "count"), ver=("ver", "sum"), free=("free", "sum"),
                         free_bez_trans=("free_bez_trans", "sum"), kody=("kod", lambda s: ",".join(str(x) for x in sorted(set(s)))))
ar["nazev_arealu"] = main.nazev; ar["kod_arealu"] = main.kod; ar["cinnost"] = ar.kod_arealu.map(AKTIVITA)
ar["podil_free_pct"] = np.where(ar.ver > 0, ar.free / ar.ver * 100, np.nan)
ar = ar.sort_values(["stat", "ver"], ascending=[True, False]); ar.round(3).to_csv(OUT / f"arealy_{Y}.csv", encoding="utf-8-sig")
# ---- skupiny činností
def skup(k):
    if k in (1, 20): return "Spalování paliv (energetika, teplo)"
    if k in (2, 21): return "Rafinérie"
    if k in (3, 22): return "Koksovny"
    if k in (4, 5, 23, 24, 25): return "Ocel a železné kovy"
    if k in (26, 27, 28): return "Hliník a neželezné kovy"
    if k in (6, 29, 30): return "Cement a vápno"
    if k in (7, 31): return "Sklo"
    if k in (8, 32, 33, 34): return "Keramika, minerální vlna, sádra"
    if k in (9, 35, 36): return "Papír a buničina"
    if 37 <= k <= 44: return "Chemie"
    return "Ostatní (CCS, opt-in)"
ar["skupina"] = ar.kod_arealu.map(skup)
ar.to_csv(OUT / f"arealy_{Y}.csv", encoding="utf-8-sig")
# ---- podíly po státech
st = d.groupby("REGISTRY_CODE").agg(ver=("ver", "sum"), free=("free", "sum"), free_bez_trans=("free_bez_trans", "sum"))
st["podil_free_pct"] = st.free / st.ver * 100; st["podil_bez_trans_pct"] = st.free_bez_trans / st.ver * 100
eu = st[["ver", "free", "free_bez_trans"]].sum(); eu_pct = eu.free / eu.ver * 100; eu_simple = st.podil_free_pct.mean()
st = st.sort_values("podil_free_pct", ascending=False); st.round(3).to_csv(OUT / f"podil_free_staty_{Y}.csv", encoding="utf-8-sig")
print("EU vážený %.2f | prostý průměr států %.2f | bez transitional %.2f" % (eu_pct, eu_simple, eu.free_bez_trans / eu.ver * 100)); print(st.round(1).to_string())
# ---- podle skupin činností: CZ, DE, FR, EU (areály)
rows = []
for k, g in ar.groupby("skupina"):
    r = {"skupina": k}
    for s in ["CZ", "DE", "FR"]:
        x = g[g.stat == s]; r[f"{s}_ver_Mt"] = x.ver.sum() / 1e6; r[f"{s}_free_Mt"] = x.free.sum() / 1e6
    r["EU_ver_Mt"] = g.ver.sum() / 1e6; r["EU_free_Mt"] = g.free.sum() / 1e6; rows.append(r)
sk = pd.DataFrame(rows)
for s in ["CZ", "DE", "FR", "EU"]: sk[f"{s}_podil_pct"] = sk[f"{s}_free_Mt"] / sk[f"{s}_ver_Mt"] * 100
sk["CZ_podil_na_emisich_pct"] = sk.CZ_ver_Mt / sk.CZ_ver_Mt.sum() * 100; sk["EU_podil_na_emisich_pct"] = sk.EU_ver_Mt / sk.EU_ver_Mt.sum() * 100
# rozklad rozdílu CZ vs EU: struktura (jiné zastoupení odvětví) x míra (jiný podíl free v odvětví)
sk["struktura_pp"] = (sk.CZ_podil_na_emisich_pct - sk.EU_podil_na_emisich_pct) / 100 * (sk.EU_podil_pct - eu_pct)   # vycentrováno na průměr EU (součet vah = 0)
sk["mira_pp"] = sk.CZ_podil_na_emisich_pct / 100 * (sk.CZ_podil_pct - sk.EU_podil_pct)
sk = sk.sort_values("CZ_ver_Mt", ascending=False); sk.round(3).to_csv(OUT / f"skupiny_cinnosti_{Y}.csv", encoding="utf-8-sig", index=False)
print(sk.round(1).to_string(index=False)); print("CZ-EU rozdíl: struktura %.2f pp, míra %.2f pp" % (sk.struktura_pp.sum(), sk.mira_pp.sum()))
# ---- platby vs příjmy 2024, všechny státy
r = pd.read_csv(EEX, encoding="utf-8-sig"); r = r[r.year == Y]
eua = r[r.certificate == "EUA"]; price = (eua.auction_price_eur * eua.auction_volume_tco2).sum() / eua.auction_volume_tco2.sum()
MF = {"BG":(14344600,9427107,0),"CZ":(38293205,24241131,129279193),"EE":(6828423,4040189,0),"EL":(0,19431383,0),"HR":(7712679,4424968,5146608),"LV":(3537025,1923899,0),
      "LT":(6312607,3655409,7486240),"HU":(17488622,11158616,4000000),"PL":(106626556,65797356,0),"PT":(0,16545534,0),"RO":(29426080,18661823,143617972),
      "SK":(15056917,9234717,30138100),"SI":(0,3847799,0)}
w = {k: v[0] + (v[1] if Y >= 2024 else 0) + v[2] for k, v in MF.items()}; mf_tot = r.revenue_eur_MF.sum() / 1e6
iso = lambda k: "EL" if k == "GR" else k
net = pd.DataFrame({"ver_Mt": st.ver / 1e6, "free_Mt": st.free / 1e6}); net["deficit_Mt"] = net.ver_Mt - net.free_Mt
net["cena_EUR"] = price; net["doplatek_mil"] = net.deficit_Mt * price
net["narodni_aukce_mil"] = [r[f"revenue_eur_{iso(k)}"].sum() / 1e6 for k in net.index]
net["mf_narok_mil"] = [mf_tot * w.get(iso(k), 0) / sum(w.values()) for k in net.index]
net["dostala_mil"] = net.narodni_aukce_mil + net.mf_narok_mil; net["saldo_mil"] = net.dostala_mil - net.doplatek_mil
net["saldo_bez_mf_mil"] = net.narodni_aukce_mil - net.doplatek_mil
net = net.sort_values("saldo_mil"); net.round(2).to_csv(OUT / f"platby_vs_prijmy_staty_{Y}.csv", encoding="utf-8-sig")
print("cena 2024 %.2f; MF celkem %.1f mil" % (price, mf_tot)); print(net.round(1).to_string()); print("součet salda:", round(net.saldo_mil.sum(), 1))
