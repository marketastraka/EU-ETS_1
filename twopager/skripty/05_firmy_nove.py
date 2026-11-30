# -*- coding: utf-8 -*-
"""Firmy: LMDI dekompozice (aktivita × intenzita) přímo ze zdrojového Google Sheetu ets_cz_trzby_vs_co2_pilot50 (stav 26. 11. 2026).
Vzorek = firmy s aspoň 5 lety tržeb, bez 5 vyřazených (aktivní insolvence nebo významné uzavření zařízení); Sokolovská uhelná je
vyloučena (rozhodnutí autorky); Lasselsberger, LB Cemix a RHI Magnesita jsou započteny. Okno = první → poslední rok, kdy existují emise i tržby.
Spuštění: python3 -I 05_firmy_nove.py <repo EU_ETS1> <data/> <pilot50.xlsx> <verified_emissions.xlsx> <ets_cz_rozklad_..._v2.xlsx (jen list Vzorek: vyřazené firmy)>"""
import sys, numpy as np, pandas as pd
REPO, OUT, SHEET, XLSX, V2 = sys.argv[1:6]
PPI = {2015: 100.0, 2016: 96.8850698174007, 2017: 97.7443609022557, 2018: 98.8184747583244, 2019: 100.537056928034, 2020: 101.181525241676,
       2021: 107.411385606874, 2022: 127.067669172932, 2023: 132.65306122449, 2024: 133.727175080559}      # Eurostat sts_inpp_a, CZ, B–E36 (2015 = 100)
YEARS = list(range(2015, 2025))
t = pd.read_excel(SHEET, sheet_name="trzby_mil_CZK", dtype={"IČO": str}).dropna(subset=["IČO"])
t["k"] = t["IČO"].astype(int)
fm = pd.read_csv(f"{REPO}/trzby_firem/firmy_master.csv", dtype={"ico": str}).dropna(subset=["ico"]); fm["k"] = fm["ico"].astype(int)
vz = pd.read_excel(V2, sheet_name="Vzorek", header=13, dtype={"IČO": str}); vz["k"] = vz["IČO"].astype(int)
vyrazene = set(vz[vz["Status"] == "vyřazena"].k)
SPORNE = set()           # žádné sporné firmy; Sokolovská uhelná je vyloučena z celého vzorku (viz níže)
def lmdi(E0, E1, R0, R1):
    L = (E1 - E0) / (np.log(E1) - np.log(E0)); return L * np.log(R1 / R0), L * np.log((E1 / R1) / (E0 / R0))
def trida(E0, E1, R0, R1, prah=2/3, mn=0.02):
    dE, dR = np.log(E1 / E0), np.log(R1 / R0)
    if dE > -mn: return "emise nepoklesly"
    if dR > 0: return "decoupling (emise ↓, tržby ↑)"
    s = dR / dE
    return "převážně aktivita" if s >= prah else ("převážně intenzita" if s <= 1/3 else "smíšené")
rows, log = [], []
for r in t.itertuples(index=False):
    k = r.k; rev = {y: getattr(r, f"_{i + 2}") for i, y in enumerate(YEARS)}
    rev = {y: float(v) for y, v in rev.items() if pd.notna(v)}
    if k == 14864576: rev.pop(2016, None)               # AGC Flat Glass 2016: řád 10× mimo řadu (jednotka), z výpočtu vyloučeno
    m = fm[fm.k == k]
    if m.empty: log.append((r.Držitel, "není ve firmy_master")); continue
    m = m.iloc[0]; E = {y: float(m[f"emise_{y}_tCO2"]) for y in YEARS}
    if len(rev) < 5: log.append((r.Držitel, f"jen {len(rev)} let tržeb")); continue
    if k == 26348349: log.append((r.Držitel, "Sokolovská uhelná: mimo vzorek (rozhodnutí autorky)")); continue
    if k in vyrazene: log.append((r.Držitel, "vyřazena (insolvence / významné uzavření)")); continue
    ys = [y for y in YEARS if y in rev and E[y] > 0]
    if len(ys) < 2 or E[ys[-1]] <= 0: log.append((r.Držitel, "bez dvou let s emisemi i tržbami")); continue
    y0, y1 = ys[0], ys[-1]; E0, E1, R0, R1 = E[y0], E[y1], rev[y0], rev[y1]
    if E1 < 0.01 * E0: log.append((r.Držitel, f"emise v {y1} jen {E1:.0f} t (<1 % výchozích): fakticky zavřená")); continue
    o = {"firma": r.Držitel, "ico": k, "sporna": k in SPORNE, "let_trzby": len(rev), "rok0": y0, "rok1": y1, "E0": E0, "E1": E1, "dE": E1 - E0}
    for v, (a, b) in {"N": (R0, R1), "R": (R0 / (PPI[y0] / 100), R1 / (PPI[y1] / 100))}.items():
        ac, it = lmdi(E0, E1, a, b); o.update({f"act{v}": ac, f"int{v}": it, f"cls{v}": trida(E0, E1, a, b)})
    rows.append(o)
out = pd.DataFrame(rows); out.to_csv(f"{OUT}/g4_firmy_dekompozice_5let.csv", index=False, encoding="utf-8-sig")
pd.DataFrame(log, columns=["firma", "důvod vyřazení z grafu"]).to_csv(f"{OUT}/g4_firmy_nezahrnute.csv", index=False, encoding="utf-8-sig")
print(len(out), "firem; sporných:", int(out.sporna.sum()))
for v in "NR":
    print(v, out[f"cls{v}"].value_counts().to_dict(), "akt %.2f int %.2f dE %.2f Mt" % (out[f"act{v}"].sum() / 1e6, out[f"int{v}"].sum() / 1e6, out.dE.sum() / 1e6))
print("nezahrnuto:", *log, sep="\n  ")
# ---- podíl firem na poklesu 2015 → 2024 (zařízení firem z firmy_master; „průmysl“ = kódy činnosti jiné než 1 a 20)
raw = pd.read_excel(XLSX, sheet_name="data", header=2)
acc = raw["ACCOUNT_TYPE"].astype(str).str.upper(); kod = raw["MAIN_ACTIVITY_TYPE_CODE"]
cz = raw[acc.str.startswith("OPERATOR") & ~kod.isin([10, 50, 60]) & (raw["REGISTRY_CODE"] == "CZ")].set_index("INSTALLATION_IDENTIFIER", drop=False)
Ez = cz[["VERIFIED_EMISSIONS_2015", "VERIFIED_EMISSIONS_2024"]].apply(pd.to_numeric, errors="coerce").fillna(0); Ez.columns = [2015, 2024]
spal = cz.MAIN_ACTIVITY_TYPE_CODE.isin([1, 20])
d_all = (Ez[2024].sum() - Ez[2015].sum()) / 1e6; d_prum = (Ez[~spal][2024].sum() - Ez[~spal][2015].sum()) / 1e6
ids = lambda x: [int(i) for i in str(x).split(";") if i.strip()]
ii = sorted({i for k in out.ico for i in ids(fm[fm.k == k].installation_ids.iloc[0]) if i in Ez.index})
dd = lambda idx: (Ez.loc[idx, 2024].sum() - Ez.loc[idx, 2015].sum()) / 1e6
ip = [i for i in ii if not spal[i]]
pd.DataFrame([{"vyber": f"{len(out)} firem", "firem": len(out), "zarizeni": len(ii), "pokles_firmy_vse_Mt": dd(ii), "pokles_ETS1_celkem_Mt": d_all, "podil_na_ETS1_pct": 100 * dd(ii) / d_all,
               "pokles_firmy_prumysl_Mt": dd(ip), "pokles_prumysl_celkem_Mt": d_prum, "podil_na_prumyslu_pct": 100 * dd(ip) / d_prum}]).to_csv(f"{OUT}/g4b_podil_firem_na_poklesu_2015_2024.csv", index=False, encoding="utf-8-sig")
print(f"podíl na poklesu průmyslu: {100 * dd(ip) / d_prum:.1f} % ({dd(ip):.2f} z {d_prum:.2f} Mt); na celém ETS1: {100 * dd(ii) / d_all:.1f} % ({dd(ii):.2f} z {d_all:.2f} Mt)")
