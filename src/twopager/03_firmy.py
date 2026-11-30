# -*- coding: utf-8 -*-
"""Firmy: LMDI dekompozice pro firmy s aspoň 5 lety tržeb (bez vyřazených). Vstupy: list Dekompozice a Vzorek (repo, jen čtení).
Spuštění: python3 -I 03_firmy.py <složka repa EU_ETS1> <výstupní složka data/> <xlsx EUTL>"""
import sys, numpy as np, pandas as pd
REPO, OUT, XLSX = sys.argv[1], sys.argv[2], sys.argv[3]
f = f"{REPO}/outputs/firmy_trzby_co2/ets_cz_rozklad_aktivita_vs_intenzita_v2.xlsx"
dk = pd.read_excel(f, sheet_name="Dekompozice", header=5, dtype={"IČO": str})
vz = pd.read_excel(f, sheet_name="Vzorek", header=13, dtype={"IČO": str})
a = dk[dk.Skupina.isin(["Vzorek", "K rozhodnutí (informativně)"]) & dk.Okno.astype(str).str.startswith("A")].merge(vz[["IČO", "Let s tržbami", "Status"]], on="IČO", how="left")
a = a[a["Let s tržbami"] >= 5].copy()                       # kritérium: aspoň 5 let tržeb v Sheetu
def lmdi(E0, E1, R0, R1):
    L = (E1 - E0) / (np.log(E1) - np.log(E0)); return L * np.log(R1 / R0), L * np.log((E1 / R1) / (E0 / R0))
def trida(E0, E1, R0, R1, prah=2/3, mn=0.02):
    dE, dR = np.log(E1 / E0), np.log(R1 / R0)
    if dE > -mn: return "emise nepoklesly"
    if dR > 0: return "decoupling (emise ↓, tržby ↑)"
    s = dR / dE
    return "převážně aktivita" if s >= prah else ("převážně intenzita" if s <= 1/3 else "smíšené")
rows = []
for r in a.itertuples(index=False):
    d = r._asdict() if hasattr(r, "_asdict") else None
for _, r in a.iterrows():
    E0, E1 = float(r["E0 (t CO2)"]), float(r["E1 (t CO2)"]); o = {"firma": r["Držitel"], "ico": r["IČO"], "skupina": "vzorek" if r["Skupina"] == "Vzorek" else "k_rozhodnuti", "let_trzby": int(r["Let s tržbami"]), "rok0": int(r["rok 0"]), "rok1": int(r["rok 1"]), "E0": E0, "E1": E1, "dE": E1 - E0}
    for v, (c0, c1) in {"N": ("R0 nominál (mil. Kč)", "R1 nominál"), "R": ("R0 reál (ceny 2015)", "R1 reál")}.items():
        R0, R1 = float(r[c0]), float(r[c1]); ac, it = lmdi(E0, E1, R0, R1)
        o.update({f"act{v}": ac, f"int{v}": it, f"cls{v}": trida(E0, E1, R0, R1)})
    o["note"] = r["Poznámky (kvalita tržeb, rizika)"]; rows.append(o)
out = pd.DataFrame(rows); out.to_csv(f"{OUT}/g4_firmy_dekompozice_5let.csv", index=False, encoding="utf-8-sig")
print(len(out), out.skupina.value_counts().to_dict())
for v in "NR": print(v, out[f"cls{v}"].value_counts().to_dict(), "akt %.2f int %.2f dE %.2f Mt" % (out[f"act{v}"].sum()/1e6, out[f"int{v}"].sum()/1e6, out.dE.sum()/1e6))
# citlivost: bez firem s nevyřešenými otázkami (data / ruční přeřazení): Sokolovská uhelná, LASSELSBERGER, LB Cemix, RHI Magnesita
vyl = out[~out.firma.str.contains("Sokolovská|LASSELSBERGER|LB Cemix|RHI Magnesita")]
print("bez 4 sporných:", len(vyl))
for v in "NR": print(v, vyl[f"cls{v}"].value_counts().to_dict(), "akt %.2f int %.2f" % (vyl[f"act{v}"].sum()/1e6, vyl[f"int{v}"].sum()/1e6))

# ---- podíl firem na poklesu emisí 2015 → 2024 (ověřené emise zařízení firem; klíč = IČO → installation_ids z firmy_master.csv)
fm = pd.read_csv(f"{REPO}/trzby_firem/firmy_master.csv", dtype={"ico": str})
raw = pd.read_excel(XLSX, sheet_name="data", header=2)
acc = raw["ACCOUNT_TYPE"].astype(str).str.upper(); kod = raw["MAIN_ACTIVITY_TYPE_CODE"]
cz = raw[acc.str.startswith("OPERATOR") & ~kod.isin([10, 50, 60]) & (raw["REGISTRY_CODE"] == "CZ")].set_index("INSTALLATION_IDENTIFIER", drop=False)
E = cz[["VERIFIED_EMISSIONS_2015", "VERIFIED_EMISSIONS_2024"]].apply(pd.to_numeric, errors="coerce").fillna(0); E.columns = [2015, 2024]
spal = cz.MAIN_ACTIVITY_TYPE_CODE.isin([1, 20])                         # spalování paliv (energetika a teplo)
d_all = (E[2024].sum() - E[2015].sum()) / 1e6; d_prum = (E[~spal][2024].sum() - E[~spal][2015].sum()) / 1e6
ids = lambda x: [int(i) for i in str(x).split(";") if i.strip()]
mm = out.merge(fm[["ico", "installation_ids"]], on="ico", how="left")
rows = []
for nazev, sel in [("29 firem (aspoň 5 let tržeb)", mm.index == mm.index), ("25 firem (bez 4 sporných)", ~mm.firma.str.contains("Sokolovská|LASSELSBERGER|LB Cemix|RHI Magnesita"))]:
    ii = sorted({i for x in mm[sel].installation_ids for i in ids(x) if i in E.index})
    dd = lambda idx: (E.loc[idx, 2024].sum() - E.loc[idx, 2015].sum()) / 1e6
    ip = [i for i in ii if not spal[i]]
    rows.append({"vyber": nazev, "firem": int(sel.sum()), "zarizeni": len(ii), "pokles_firmy_vse_Mt": dd(ii), "pokles_ETS1_celkem_Mt": d_all, "podil_na_ETS1_pct": 100 * dd(ii) / d_all,
                 "pokles_firmy_prumysl_Mt": dd(ip), "pokles_prumysl_celkem_Mt": d_prum, "podil_na_prumyslu_pct": 100 * dd(ip) / d_prum})
pd.DataFrame(rows).to_csv(f"{OUT}/g4b_podil_firem_na_poklesu_2015_2024.csv", index=False, encoding="utf-8-sig")
print(pd.DataFrame(rows).round(2).to_string())
