"""
Vynos z aukci EU ETS1 pripadajici clenskym statum (z eu_ets_auctions_wide_revenue_eur.csv).

Co skript dela:
  1) rozdeli vynos podle certifikatu: EUA = general allowances, EUAA = aviation (v 2025 uz zadne EUAA radky)
  2) 'narodni' vynos statu = sloupce revenue_eur_<ISO> (sloupce jsou vuci sobe disjunktni, soucet = total_revenue_eur)
  3) fondy (IF, MF, IX+MX = RRF/REPowerEU, SF) drzi zvlast; MF rozpocita na prijemce ODHADEM (pro rata pocet povolenek
     z tabulky Komise: Annex IIb cast A/B + prevody dle cl. 10d(4)) -> je to odhad, ne data
  4) zkontroluje soucty proti tabulkam Komise (SWD 2024: tab. C/E; SWD 2025: tab. 6/8) a proti 38,8 / 24,4 mld.
Spusteni: python vynosy_statu.py [cesta_k_csv]
"""
import sys
import pandas as pd

SRC = sys.argv[1] if len(sys.argv) > 1 else "eu_ets_auctions_wide_revenue_eur.csv"
MS27 = ["AT","BE","BG","CY","CZ","DE","DK","EE","EL","ES","FI","FR","HR","HU","IE","IT","LT","LU","LV","MT","NL","PL","PT","RO","SE","SI","SK"]
EFTA_NI = ["NO","IS","LI","XI"]           # mimo EU-27 (XI = Severni Irsko)

# MF: pocty povolenek 2021-2030 (zdroj: climate.ec.europa.eu/.../modernisation-fund_en, tabulka 'allowances per beneficiary MS')
# (A = Annex IIb cast A / cl.10(1) 3. pododstavec, B = cast B / 4. pododstavec (od 2024), T = prevody dle cl. 10d(4))
MF = {  #       A           B          T
 "BG": (14_344_600,  9_427_107,         0), "CZ": (38_293_205, 24_241_131, 129_279_193),
 "EE": ( 6_828_423,  4_040_189,         0), "EL": (         0, 19_431_383,         0),
 "HR": ( 7_712_679,  4_424_968, 5_146_608), "LV": ( 3_537_025,  1_923_899,         0),
 "LT": ( 6_312_607, 3_655_409, 7_486_240), "HU": (17_488_622, 11_158_616, 4_000_000),
 "PL": (106_626_556, 65_797_356,         0), "PT": (         0, 16_545_534,         0),
 "RO": (29_426_080, 18_661_823, 143_617_972), "SK": (15_056_917, 9_234_717, 30_138_100),
 "SI": (         0,  3_847_799,         0),
}

r = pd.read_csv(SRC, encoding="utf-8-sig", parse_dates=["date"])
rev = [c for c in r.columns if c.startswith("revenue_eur_")]
assert (r[rev].sum(axis=1) - r["total_revenue_eur"]).abs().max() < 1e-3   # sloupce se nepřekryvaji

# ---- 1) narodni vynos: stat x rok x certifikat
long = (r.melt(id_vars=["year", "certificate"], value_vars=rev, var_name="col", value_name="eur")
          .assign(code=lambda d: d.col.str[-2:]))
nat = (long[long.code.isin(MS27 + EFTA_NI)]
       .pivot_table(index=["year", "code"], columns="certificate", values="eur", aggfunc="sum", fill_value=0.0)
       .rename(columns={"EUA": "general_EUA_eur", "EUAA": "aviation_EUAA_eur"}))
nat["narodni_vynos_eur"] = nat.sum(axis=1)
nat = nat.reset_index()

# ---- 2) fondy po letech
fond = r.groupby("year")[["revenue_eur_IF", "revenue_eur_MF", "revenue_eur_IX", "revenue_eur_MX", "revenue_eur_SF"]].sum()
fond["RRF_eur"] = fond.revenue_eur_IX + fond.revenue_eur_MX

# ---- 3) odhad MF na prijemce (pro rata pocet povolenek; do 2023 bez casti B)
def mf_share(year):
    w = {k: v[0] + v[2] + (v[1] if year >= 2024 else 0) for k, v in MF.items()}
    s = sum(w.values()); return {k: x / s for k, x in w.items()}
rows = []
for y, m in fond.revenue_eur_MF.items():
    if m > 0:
        for k, s in mf_share(y).items():
            rows.append((y, k, m * s))
mf_est = pd.DataFrame(rows, columns=["year", "code", "MF_odhad_pro_rata_eur"])
out = nat.merge(mf_est, on=["year", "code"], how="outer").fillna(0.0).sort_values(["year", "code"])
out.to_csv("vynosy_statu_po_letech.csv", index=False, encoding="utf-8-sig")

# ---- 4) kontroly
EC24 = {"AT":313.1,"BE":539.1,"BG":826.3,"CY":95.5,"CZ":662.6,"DE":5528.7,"DK":298.8,"EE":254.6,"EL":1092.5,"ES":2575.4,
        "FI":418.2,"FR":1533.8,"HR":118.3,"HU":581.3,"IE":138.8,"IT":2611.0,"LT":87.0,"LU":1.5,"LV":64.5,"MT":44.2,"NL":927.8,
        "PL":3843.2,"PT":535.2,"RO":635.8,"SE":236.5,"SI":133.4,"SK":291.8}      # SWD(2025)388 tab. 6 (oznacena 'general')
n24 = nat[(nat.year == 2024) & nat.code.isin(MS27)].set_index("code")
chk = pd.DataFrame({"EC_tab6_mil": pd.Series(EC24),
                    "data_EUA_mil": n24.general_EUA_eur / 1e6,
                    "data_EUA+EUAA_mil": n24.narodni_vynos_eur / 1e6})
chk["odchylka_EUA_mil"] = chk["data_EUA_mil"] - chk.EC_tab6_mil
chk["odchylka_EUA+EUAA_mil"] = chk["data_EUA+EUAA_mil"] - chk.EC_tab6_mil
chk["odchylka_EUA+EUAA_%"] = 100 * chk["odchylka_EUA+EUAA_mil"] / chk.EC_tab6_mil
chk.round(3).to_csv("vynosy_statu_kontrola_2024.csv", encoding="utf-8-sig")
t = r[r.year == 2024]
print("2024 celkem mld:", round(t.total_revenue_eur.sum() / 1e9, 3), "(EK 38,8)")
print("2024 EU-27 staty mld:", round(n24.narodni_vynos_eur.sum() / 1e9, 3), "(EK 24,4)")
print("2024 EFTA+XI mld:", round(nat[(nat.year == 2024) & nat.code.isin(EFTA_NI)].narodni_vynos_eur.sum() / 1e9, 3))
print("2024 fondy mil:", fond.loc[2024, ["revenue_eur_IF", "revenue_eur_MF", "RRF_eur", "revenue_eur_SF"]].div(1e6).round(1).to_dict())
print(chk.loc[["CZ"]].T)
print("max |odchylka EUA+EUAA| mil:", chk["odchylka_EUA+EUAA_mil"].abs().max().round(3),
      "| max |odchylka jen EUA| mil:", chk["odchylka_EUA_mil"].abs().max().round(1))
print(out[out.code == "CZ"].assign(**{c: lambda d, c=c: (d[c] / 1e6).round(1) for c in ["general_EUA_eur","aviation_EUAA_eur","narodni_vynos_eur","MF_odhad_pro_rata_eur"]}).to_string(index=False))
