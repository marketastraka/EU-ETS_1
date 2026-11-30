# -*- coding: utf-8 -*-
"""Žebříček zařízení v EU, která trvale ukončila provoz (poslední rok s emisemi > 0 je 2013–2023, pak žádné emise).
Řazeno podle emisí v posledním roce provozu. Spuštění: python ets_top20_ukoncene.py xlsx vystup [kody_vyrazit]
Vyřazuje se: státy mimo EU (GB, XI, NO, IS, LI), zařízení později 'Excluded', a (označeno) podezření na přečíslování."""
import sys, re, numpy as np, pandas as pd
from difflib import SequenceMatcher
import ets_staty_rozklad as m
EU = "AT BE BG CY CZ DE DK EE ES FI FR GR HR HU IE IT LT LU LV MT NL PL PT RO SE SI SK".split()
vyrad = [int(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 and sys.argv[3] else []
df, _, _ = m.nacti_vse(sys.argv[1]); out = m.Path(sys.argv[2])
sl = m.nacti_sloucovani()
kand = pd.read_csv(out / "ets_kandidati_slouceni.csv")
podezr = set(zip(kand.stat, kand.zdroj_id))
def stem(n):
    """název bez koncového čísla/označení bloku: 'Dow Benelux B.V. BKG 10' -> 'dow benelux b.v.'"""
    n = re.sub(r"[^\w. ]+", " ", str(n).lower()).strip()
    return re.sub(r"[\s]*(bkg|block|blok|unit|smr|line|ct|kotel)?[\s]*\d+[a-z]?\s*$", "", n).strip()

# číselník činností EUTL (list "activity codes") v češtině; staré kódy 1–9 odpovídají novým 20+
AKTIVITA = {1: "Spalování paliv (kotle, turbíny > 20 MW)", 2: "Rafinace minerálních olejů", 3: "Výroba koksu", 4: "Pražení a spékání rudy",
            5: "Výroba surového železa a oceli", 6: "Výroba cementového slínku nebo vápna", 7: "Výroba skla", 8: "Výroba keramiky pálením",
            9: "Výroba buničiny, papíru a lepenky", 20: "Spalování paliv (kotle, turbíny > 20 MW)", 21: "Rafinace minerálních olejů", 22: "Výroba koksu",
            23: "Pražení a spékání kovových rud", 24: "Výroba surového železa a oceli", 25: "Výroba a zpracování železných kovů",
            26: "Výroba primárního hliníku", 27: "Výroba sekundárního hliníku", 28: "Výroba a zpracování neželezných kovů", 29: "Výroba cementového slínku",
            30: "Výroba vápna, kalcinace dolomitu/magnezitu", 31: "Výroba skla", 32: "Výroba keramiky", 33: "Výroba minerální vlny",
            34: "Výroba sádry a sádrokartonu", 35: "Výroba buničiny", 36: "Výroba papíru a lepenky", 37: "Výroba sazí", 38: "Výroba kyseliny dusičné",
            39: "Výroba kyseliny adipové", 40: "Výroba glyoxalu a kyseliny glyoxylové", 41: "Výroba amoniaku", 42: "Výroba základních (objemových) chemikálií",
            43: "Výroba vodíku a syntézního plynu", 44: "Výroba sody a hydrogenuhličitanu sodného", 45: "Zachytávání skleníkových plynů (CCS)",
            46: "Doprava skleníkových plynů (CCS)", 47: "Ukládání skleníkových plynů (CCS)", 99: "Jiná činnost zařazená dobrovolně (opt-in, čl. 24)"}

rows = []
for kod in EU:
    years = list(range(2013, 2026))
    cz, E, A, X = m.priprav_stat(df, kod, years, sl)
    E0 = E.fillna(0)
    STEM = {j: stem(cz.loc[j, 'INSTALLATION_NAME']) for j in cz.index}
    BYSTEM = {}
    for j, v in STEM.items():
        BYSTEM.setdefault(v, []).append(j)
    for i in E0.index[(E0 > 0).any(axis=1)]:
        pos = [y for y in years if E0.loc[i, y] > 0]
        last = pos[-1]
        if last > 2023:
            continue
        if X.loc[i, [y for y in years if y > last]].any():
            continue                                  # později mimo rozsah ETS
        code = cz.loc[i, "MAIN_ACTIVITY_TYPE_CODE"]
        if code in vyrad:
            continue
        # kontrola pokračování areálu: sourozenci se stejným základem názvu, nebo velmi podobný název s emisemi po zavření
        st = STEM[i]
        sibs = [j for j in BYSTEM[st] if j != i] if len(st) >= 6 else []
        after = E0[[y for y in years if y > last]].sum(axis=1) > 0
        cand = [j for j in after.index[after] if j != i and j not in sibs and STEM[j][:3] == st[:3]]
        sim = {j: SequenceMatcher(None, st, STEM[j]).ratio() for j in cand}
        weak = [j for j in cand if sim[j] >= 0.8]
        simil = [j for j in weak if sim[j] >= 0.9
                 and E0.loc[j, [y for y in (last + 1, last + 2) if y <= 2025]].sum() >= 0.3 * E0.loc[i, last]]
        grp = [i] + sibs
        y1 = last + 1
        pokr = bool(sibs) and E0.loc[sibs, y1].sum() >= 0.5 * E0.loc[grp, last].sum() if y1 <= 2025 else False
        pokr = pokr or bool(simil)
        rows.append(dict(stat=kod, id=i, zarizeni=cz.loc[i, "INSTALLATION_NAME"], drzitel=cz.loc[i, "IDENTIFIER_IN_REG"],
                         sektor=m.SEKTOR.get(code, "?"), kod_cinnosti=code, cinnost=AKTIVITA.get(code, "?"), posledni_rok_provozu=last,
                         emise_v_poslednim_roce_t=E0.loc[i, last], emise_max_t=E0.loc[i].max(),
                         ucet_uzavren=cz.loc[i, "ACCOUNT_CLOSURE"], podezreni_prečíslování=((kod, i) in podezr) or pokr,
                         duvod="areál pokračuje pod jiným ID/názvem" if pokr else ("v seznamu kandidátů na sloučení" if (kod, i) in podezr else ""),
                         poznamka=("podobně pojmenované zařízení emituje i po zavření: " + "; ".join(str(cz.loc[j, "INSTALLATION_NAME"]) for j in weak[:2])) if weak and not pokr else ""))
R = pd.DataFrame(rows)
R.loc[R.drzitel.astype(str).str.lower().eq("operator account"), "drzitel"] = ""
ok = R[~R["podezreni_prečíslování"]].sort_values("emise_v_poslednim_roce_t", ascending=False)
top = ok.head(20).reset_index(drop=True); top.index += 1
vyrazeno = R[R["podezreni_prečíslování"]].sort_values("emise_v_poslednim_roce_t", ascending=False)
vyrazeno = vyrazeno[vyrazeno.emise_v_poslednim_roce_t >= top.emise_v_poslednim_roce_t.min()]
pd.set_option("display.width", 250, "display.max_colwidth", 48)
print(len(R), "ukončených zařízení v EU celkem")
print(top[["stat", "zarizeni", "sektor", "posledni_rok_provozu", "emise_v_poslednim_roce_t", "ucet_uzavren"]].to_string())
print("\nVyřazeno jako podezření na přečíslování (nad hranicí top 20):"); print(vyrazeno[["stat", "zarizeni", "posledni_rok_provozu", "emise_v_poslednim_roce_t"]].to_string(index=False))
suf = "bez_spalovani" if vyrad else "vse"
top.to_csv(out / f"ets_top20_ukoncena_zarizeni_EU_{suf}.csv", index_label="poradi", encoding="utf-8-sig")
R.sort_values("emise_v_poslednim_roce_t", ascending=False).to_csv(out / f"ets_ukoncena_zarizeni_EU_vsechna_{suf}.csv", index=False, encoding="utf-8-sig")
