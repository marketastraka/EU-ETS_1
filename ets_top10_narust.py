# -*- coding: utf-8 -*-
"""Areály/zařízení v EU s největším nárůstem emisí 2013 -> 2024 (rok 2025 je předběžný, uvádí se zvlášť).
Zařízení se stejným základem názvu ve stejném státě (např. 'ArcelorMittal Gent 1/2' a 'ArcelorMittal Gent') se sčítají do areálu,
aby přečíslování nevypadalo jako nárůst. Spuštění: python ets_top10_narust.py xlsx vystup [kody_vyrazit]
(proměnná ETS_VYRADIT_ID="BG:95" vyřadí konkrétní zařízení)"""
import sys, re
import numpy as np, pandas as pd
from ets_spolecne import stem, AKTIVITA, EU
sys.argv = [sys.argv[0], sys.argv[1]] + sys.argv[2:]
import ets_staty_rozklad as m
vyrad = [int(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 and sys.argv[3] else []
df, _, _ = m.nacti_vse(sys.argv[1]); out = m.Path(sys.argv[2])
kand = pd.read_csv(out / "ets_kandidati_slouceni.csv") if (out / "ets_kandidati_slouceni.csv").exists() else pd.DataFrame(columns=["stat", "cil_id"])
cil = set(zip(kand.stat, kand.cil_id))
Y0, Y1, Y2 = 2013, 2024, 2025
STOP = set("power plant station kraftwerk elektrownia elektrociepłownia zakład zaklad produkcyjny instalacja instalacje installation unit block blok energie energia "
           "company group production site factory usine centrale central termoeléctrica teplárna elektrárna elektráreň nederland benelux holland europe "
           "international limited ltd gmbh s.a. s.r.o. b.v. n.v. spółka akcyjna ead jsc sa srl spa".split())
def tokeny(name):
    return {t for t in re.sub(r"[^\w ]+", " ", str(name).lower()).split() if len(t) >= 5 and t not in STOP and not t.isdigit()}
def sdilene(t1, t2):
    return any(a[:5] == b[:5] for a in t1 for b in t2)
rows = []
for kod in EU:
    d = df[df.REGISTRY_CODE == kod].copy().set_index("INSTALLATION_IDENTIFIER", drop=False)
    E = pd.DataFrame({y: pd.to_numeric(d[f"VERIFIED_EMISSIONS_{y}"], errors="coerce") for y in (Y0, Y1, Y2)})
    Emax = pd.DataFrame({y: pd.to_numeric(d[f"VERIFIED_EMISSIONS_{y}"], errors="coerce") for y in range(2013, 2026)}).max(axis=1)
    Eall = pd.DataFrame({y: pd.to_numeric(d[f"VERIFIED_EMISSIONS_{y}"], errors="coerce") for y in range(2013, 2026)}).fillna(0)
    last_pos = Eall.apply(lambda r: max([y for y in Eall.columns if r[y] > 0] or [0]), axis=1)
    zav = last_pos[(last_pos >= 2013) & (last_pos <= 2023) & (Eall.max(axis=1) > 0)]       # trvale ukončená zařízení (všechny kódy činnosti)
    d["stem"] = d["INSTALLATION_NAME"].map(stem)
    d["grp"] = np.where(d["stem"].str.len() >= 6, d["stem"], d["INSTALLATION_IDENTIFIER"].astype(str))
    for g, idx in d.groupby("grp").groups.items():
        e = E.loc[idx].fillna(0).sum()
        top = E.loc[idx, Y1].fillna(0).idxmax()
        main = Emax.loc[idx].fillna(0).idxmax()          # činnost areálu = činnost jeho největšího zařízení (jednotky různých kódů se tak nerozdělí)
        if d.loc[main, "MAIN_ACTIVITY_TYPE_CODE"] in vyrad:
            continue
        tk = set().union(*[tokeny(d.loc[i, "INSTALLATION_NAME"]) for i in idx])
        rel = [(i, int(zav[i])) for i in zav.index if i not in idx and sdilene(tk, tokeny(d.loc[i, "INSTALLATION_NAME"]))]
        rel_t = sum(Eall.loc[i, y] for i, y in rel)
        rows.append(dict(stat=kod, areal=d.loc[top, "INSTALLATION_NAME"], n_zarizeni=len(idx), id_hlavni=top,
                         kod_cinnosti=d.loc[main, "MAIN_ACTIVITY_TYPE_CODE"], cinnost=AKTIVITA.get(d.loc[main, "MAIN_ACTIVITY_TYPE_CODE"], "?"),
                         mozne_prečíslování=any((kod, i) in cil for i in idx),
                         souvisejici_zavrena_t=rel_t, souvisejici_zavrena=" | ".join(f"{d.loc[i, 'INSTALLATION_NAME']} (do {y})" for i, y in rel[:3]),
                         emise_2013_t=e[Y0], emise_2024_t=e[Y1], emise_2025_t=e[Y2], narust_2013_2024_t=e[Y1] - e[Y0],
                         narust_pct=100 * (e[Y1] - e[Y0]) / e[Y0] if e[Y0] > 0 else np.nan,
                         vznikl_po_2013=bool(e[Y0] == 0), nazvy=" | ".join(d.loc[idx, "INSTALLATION_NAME"].astype(str).head(4))))
R = pd.DataFrame(rows)
R["narust_po_odecteni_zavrenych_t"] = R["narust_2013_2024_t"] - R["souvisejici_zavrena_t"]
POZN = {("PL", "Zakład Produkcyjny w Płocku"): "emise skočily v roce 2022 z 2,56 na 7,55 Mt, ve stejné době končí další zařízení v Płocku (Olefiny II, CCGT Płock, asfalty) – pravděpodobně sloučení zařízení, skutečný nárůst bude menší",
        ("BG", "Solvay Sodi JSCo"): "emise skočily v roce 2019 z 0,5 na 1,7 Mt, o rok dříve končí Deven AD (1,3–1,5 Mt, spalování) – pravděpodobně přesun emisí z elektrárny do závodu"}
R["poznamka"] = [POZN.get((r.stat, r.areal), "vznikl po 2013 (změna rozsahu nebo nová kapacita?)" if r.vznikl_po_2013 else "") for r in R.itertuples()]
R = R.sort_values("narust_po_odecteni_zavrenych_t", ascending=False)
pd.set_option("display.width", 250, "display.max_colwidth", 45)
print(R.head(25)[["stat", "areal", "n_zarizeni", "cinnost", "emise_2013_t", "emise_2024_t", "emise_2025_t", "narust_2013_2024_t", "souvisejici_zavrena_t", "narust_po_odecteni_zavrenych_t", "poznamka"]].round(0).to_string())
suf = "bez_spalovani" if vyrad else "vse"
R.head(10).reset_index(drop=True).set_axis(range(1, 11)).rename_axis("poradi").to_csv(out / f"ets_top10_narust_emisi_EU_{suf}.csv", encoding="utf-8-sig")
R.to_csv(out / f"ets_narust_emisi_EU_vsechny_areaaly_{suf}.csv", index=False, encoding="utf-8-sig")
