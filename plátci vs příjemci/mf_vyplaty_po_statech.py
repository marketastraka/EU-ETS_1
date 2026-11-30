"""Schvalene vyplaty z Modernizacniho fondu (mil. EUR) po statech a letech: rozhodnuti Komise o vyplatach / tiskove zpravy EK+EIB / zpravy Investicniho vyboru.
Hodnoty jsou 'castky podle rozhodnuti o vyplatach' (zaokrouhleno dle zdroje), NE nutne skutecne platby EIB."""
import pandas as pd
S = {  # rok: ({stat: mil EUR}, oznamene_celkem, zdroj)
 2021: ({"CZ":320,"EE":24.59,"HR":2.15,"HU":34.28,"LT":28,"PL":346.40,"RO":22.99,"SK":120}, 898.43,
        "https://climate.ec.europa.eu/news-other-reads/news/modernisation-fund-invests-nearly-eu900-million-during-first-year-operation-2021-12-16_en"),
 2022: ({"HR":119.8,"CZ":1340,"EE":62.4,"HU":74.3,"LT":85,"PL":643.2,"RO":1390,"SK":399.5}, 4110,
        "https://en.portnews.ru/news/340565 (preklad tiskove zpravy EK z 22. 12. 2022; cervnove kolo: https://cyprus.representation.ec.europa.eu/news/modernisation-fund-invests-eu24-billion-accelerate-green-transition-7-beneficiary-countries-2022-06-08_en)"),
 2023: ({"BG":197,"HR":88,"CZ":1848,"EE":66,"LV":5,"LT":11,"PL":221,"RO":2169,"SK":60}, 4660,
        "https://www.eureporter.co/politics/european-commission/2023/12/22/eu-invests-an-additional-e2-billion-in-clean-energy-infrastructure-projects-in-member-states-via-the-modernization-fund/"),
 2024: ({"BG":65.2,"HR":52,"CZ":1283.0,"EE":84.0,"HU":201.8,"LV":26.8,"LT":185,"PL":1733.0,"RO":1956,"SI":29.5,"SK":153.2}, 5770,
        "https://www.modernisationfund.eu/wp-content/uploads/2025/11/modernisation-fund-investment-committee-annual-report-2024-1.pdf (rozhodnuti C(2024) 4190 a C(2024) 8977)"),
 2025: ({"BG":50,"CZ":1788,"EE":111.3,"EL":162.6,"HR":223.6,"HU":278.6,"LT":42,"LV":40,"PL":1440.4,"PT":15,"RO":1237.1,"SI":47.4,"SK":25.5}, 5460,
        "https://www.modernisationfund.eu/wp-content/uploads/2026/11/modernisation-fund-investment-committee-annual-report-2025.pdf (rozhodnuti C(2025) 3936 a C(2025) 8841)"),
 2026: ({"CZ":516.8,"EE":44.8,"EL":233.9,"HR":109,"LV":40,"LT":169,"HU":552.3,"PL":180,"PT":81.4,"RO":636.9,"SI":20.2}, 2500,
        "https://www.modernisationfund.eu/joint-press-release-e2-5-billion-of-eu-ets-revenues-invested-in-cleaner-energy-systems-in-11-eu-countries/ (jen 1. kolo 2026, prirazeni k rozhodnuti C(2026) 4325 z 16. 6. 2026 je odvozene)"),
}
df = pd.DataFrame({y: pd.Series(v[0]) for y, v in S.items()}).fillna(0.0)
df.index.name = "stat"; df["2021-2025"] = df[[2021,2022,2023,2024,2025]].sum(axis=1)
df.loc["CELKEM"] = df.sum()
chk = pd.DataFrame({"soucet_statu": df.loc["CELKEM", list(S)], "oznamene_celkem": {y: v[1] for y, v in S.items()}})
chk["rozdil"] = chk.soucet_statu - chk.oznamene_celkem
df.round(1).to_csv("mf_vyplaty_po_statech.csv", encoding="utf-8-sig")
pd.Series({y: v[2] for y, v in S.items()}, name="zdroj").to_csv("mf_vyplaty_zdroje.csv", encoding="utf-8-sig")
print(df.round(1).to_string()); print(chk.round(1))
# kontrola proti Bankwatch (kumulativ 2021-2024, EUR)
bw = {"BG":261.814,"CZ":4790.998,"EE":237.541,"HR":261.959,"HU":310.414,"LT":309.0,"LV":31.8,"PL":2943.116,"RO":5539.149,"SI":29.523,"SK":732.67}
c4 = df[[2021,2022,2023,2024]].sum(axis=1)
print(pd.DataFrame({"moje_2021-24":c4.reindex(bw).round(1),"bankwatch":pd.Series(bw)}).assign(rozdil=lambda d:(d.iloc[:,0]-d.bankwatch).round(1)))
# porovnani s vynosem MF z aukci (dataset)
r = pd.read_csv("eu_ets_auctions_wide_revenue_eur.csv", encoding="utf-8-sig")
mf = r.groupby("year").revenue_eur_MF.sum()/1e6
print("MF vynos z aukci (mil.) 2021-25:", mf.loc[2021:2025].round(0).to_dict(), "soucet", round(mf.loc[2021:2025].sum()))
