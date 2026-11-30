# EU ETS1 – interpretace datasetu EEX a výpočet výnosu připadajícího státům

Vstup: `eu_ets_auctions_wide_revenue_eur.csv` (2 841 aukcí 2012–2025, sestaveno `build_wide.py` ze 14 ročních reportů EEX).
Štítky jistoty: **[D]** potvrzeno daty, **[P]** potvrzeno právem/dokumentem EU (zdroj u textu), **[O]** odvozeno / odhad, **[N]** nelze určit.
Poznámka: v zadání chyběl vzorek ("[VLOŽIT]"), proto vše vychází ze souborů ve složce (README, validace, CSV) a z vlastních výpočtů nad nimi.

## 1. Sloupce (`eu_ets_auctions_wide_revenue_eur.csv`)

| Sloupec | Význam | Jednotka | Jistota |
|---|---|---|---|
| `date` | den aukce | datum | D |
| `year` | rok z data | rok | D |
| `auction_type` | platforma/mandát prodávajícího: `EU` = společná platforma CAP (1 887 aukcí), `DE`, `PL` = vlastní platformy (celý výnos hostitelskému státu), `XI` = Severní Irsko, historicky `CZ, HU, LT, NL, XA, XF` (2012–2013) | kód | D (popis sloupce v README, rozdělení hodnot ověřeno); význam XA = nelze určit |
| `certificate` | `EUA` = general allowances, `EUAA` = aviation | kód | D: po státech sedí na tab. C Komise za 2023 (EUA↔general, EUAA↔aviation), max. odchylka 0,05 mil. EUR |
| `contract` | T2PA/T3PA (EUA), EAA2/EAA3 (EUAA) | kód | D |
| `status` | úspěšná/zrušená (zrušené 3, ve wide nejsou) | text | D |
| `auction_name_raw` | původní název aukce | text | D |
| `auction_price_eur` | clearing price aukce, bez poplatků | EUR/tCO2 | D (viz 1b) |
| `auction_volume_tco2` | celkový objem aukce | tCO2 (= počet povolenek) | D |
| `total_revenue_eur` | celkový výnos aukce | EUR | D; u 27 aukcí z 2012 doplněno cena × objem (`total_revenue_imputed`) |
| `total_revenue_imputed` | příznak doplněného výnosu | bool | D |
| `revenue_eur_<ISO>` (AT…SK, NO, IS, LI, XI, XA, XF) | výnos z povolenek prodaných na účet daného státu, **jedna aukce × jeden stát** | EUR (nominální, bez DPH/poplatků) | D |
| `revenue_eur_IF` | Inovační fond (od 2020-07) | EUR | D (součet 2024 = 2 290,7 mil., tab. 8 SWD Komise) |
| `revenue_eur_MF` | Modernizační fond (od 2021-02), **agregát všech příjemců** | EUR | D |
| `revenue_eur_IX`, `revenue_eur_MX` | RRF/REPowerEU (IX = část z Inovačního fondu, MX = státy; názvy dle `Caption` EEX) | EUR | D součet IX+MX 2024 = 5 606,5 mil. = tab. 8; význam IX vs MX z názvu = O |
| `revenue_eur_SF` | Sociální klimatický fond (od 2025) | EUR | D (hodnota), O (význam) |

Granularita: 1 řádek = 1 aukce (klíč date × auction_type × certificate × contract); denní soubor je agregace. Hodnoty po státech **nejsou tCO2, ale EUR** (součet po sloupcích = `total_revenue_eur` s odchylkou 0; ověřeno znovu, max. rozdíl 0,000 EUR u všech 2 841 řádků).

### revenue_eur_CZ
a) **Je to výnos z povolenek prodaných na účet ČR** (její aukční podíl na společné platformě), nikoli výnos „po rozdělení na fondy“. Fondy (IF, MF, IX, MX, SF) mají vlastní sloupce a jsou s CZ **disjunktní** [D]; objem pro fondy je tedy oddělen už před aukcí. Hodnota se číselně shoduje s tím, co Komise uvádí jako výnos „přímo členským státům“ (viz bod 5) [D].
b) Ano. `price × volume = total_revenue` na všech 2 814 neimputovaných aukcích (max. odchylka 3·10⁻⁸ EUR); u CZ např. 2024-01-15: 63,50 EUR × 70 000 t = 4 445 000 EUR = `revenue_eur_CZ` (CZ = 2,26 % výnosu aukce 196,8 mil. EUR). Protože identita platí na cent, výnos **neobsahuje poplatky** (cena je clearing price) [D]. (U 27 aukcí z 2012 je výnos dopočten, tam test nic neříká.)
c) V řádcích jsou **general (EUA) i aviation (EUAA)** – rozlišuje je `certificate` [D]. Mandáty: společná platforma `EU`, vlastní platformy `DE`, `PL`, Severní Irsko `XI`; fondy MF/IF/RRF/SF **nejsou samostatné řádky, ale samostatné sloupce** v řádcích `EU` (v DE/PL aukcích jsou nulové) [D]. Německo a Polsko: celý výnos jde hostiteli [D]. **Od 2025 neexistují řádky EUAA** – letecké povolenky se prodávají v EUA aukcích [P: EEX, Komise], takže od 2025 nelze z dat oddělit general × aviation [N].

## 2. Konečnost přerozdělení – Dataset OBSAHUJE…

**OBSAHUJE** výnos z aukcí rozdělený mezi příjemce prodaného objemu (stát / fond) – tedy po rozdělení objemu mezi státy, MF, IF, RRF a SF, ale **PŘED jakýmkoli národním či fondovým užitím**. **NEOBSAHUJE** žádné pozdější toky: výplaty z MF přes EIB, granty IF, čerpání RRF, účelové vázání (čl. 10(3)), kompenzace nepřímých nákladů (čl. 10a(6)), vlastní zdroje EU.

Řetězec: celková kvóta → odečet bezplatné alokace a MSR (do aukce nejdou, čl. 10(1) [P]) → rozdělení aukčního objemu (90 % podle emisí 2005 / 10 % solidarita, Příloha IIa; 2 % + 2,5 % MF, Příloha IIb; převody dle 10d(4)) → **aukce (zde jsou data)** → stát / fond → národní užití. MSR a bezplatná alokace v datech nejsou vůbec, jejich vliv je jen v nižším objemu [O].

## 3. Modernizační fond – Dataset OBSAHUJE…

* **OBSAHUJE** MF jako **samostatný souhrnný sloupec** `revenue_eur_MF` (jen v aukcích `EU`; 2021–2025 celkem 390,0 mil. povolenek, shoda s validací) [D].
* **NEOBSAHUJE** rozpad MF na (i) 2 % (Příloha IIb část A), (ii) 2,5 % (část B, 2024–2030), (iii) převody států dle 10d(4); **NEOBSAHUJE** rozpad MF po státech [D/N]. Skokový nárůst objemu MF z 67,1 Mt (2023) na 97,0 Mt (2024) je v souladu se startem části B v 2024 [O].
* Výnos MF **není v řádcích států ani odečítán** – sloupce jsou disjunktní, takže `revenue_eur_CZ` je výnos mimo MF [D]. Zda je sloupec státu čistý i vůči převodům dle 10d(4): směrnice říká, že převedené povolenky se dražily pro MF (EIB zajišťuje aukce, čl. 10d(3)) [P], tedy ano; z dat samotných to prokázat nelze [O]. Orientační indicie: aukční objem ČR klesl z 29,6 Mt (2020) na 11,6 Mt (2021), tedy s nástupem MF; není to důkaz.
* Pozor na zadání: **2,5 %** (část B) v zadání chybí; Příloha IIa je solidární přerozdělení (zvýšení podílu dražby dle čl. 10(2)), Příloha IIb rozdělení MF – nejde o „solidární navýšení MF“. Znění: 10d(4) umožňuje státu použít bezplatnou alokaci dle 10c(4) a solidární povolenky dle 10(2)(b) pro MF (oznámeno do 30. 9. 2019) [P]. V konsolidovaném textu, který jsem četla, vychází 2 % a 2,5 % v čl. 10 a odkazy Přílohy IIb mluví o čl. 10(1) 3. a 4. pododstavci – přesné odstavce v EUR-Lexu si ověřte.
* ČR: Komise uvádí převody 33 332 220 (z 10(2)(b)) + 95 946 974 (z 10c) = 129 279 193 povolenek, celkem MF 191 813 529 povolenek 2021–2030 (Annex IIb část A 15,59 %, část B 12,6 %) [P].

## 4. Postup výpočtu

1. Načíst `eu_ets_auctions_wide_revenue_eur.csv`, ověřit `sum(revenue_eur_*) == total_revenue_eur`.
2. Filtrovat aukce `status == successful` (už ve wide). EUA = general, EUAA = aviation; podle potřeby sčítat nebo oddělit (v 2025 jen EUA).
3. **Národní výnos státu** = součet sloupce `revenue_eur_<ISO>` přes všechny aukce roku (EU, DE, PL, XI). Je to už čisté od MF/IF/RRF/SF; žádné další odečítání se nedělá (bylo by to dvojí započtení).
4. Vyloučit z „států“: IF, MF, IX, MX, SF; NO, IS, LI, XI vykazovat zvlášť (nejsou členské státy EU); XA/XF jsou historické.
5. MF přiřadit příjemcům jen jako **odhad**: pro rok Y rozpočítat `revenue_eur_MF` poměrem povolenek (A + T do 2023; A + B + T od 2024) z tabulky Komise. Přesné roční částky po státech v datech ani v tabulce Komise nejsou.
6. RRF (MX) a SF přiřadit státům až z externího klíče (viz níže).

Kód: `vynosy_statu.py` (ve složce; výstupy `vynosy_statu_po_letech.csv`, `vynosy_statu_kontrola_2024.csv`). Jádro:

```python
r = pd.read_csv("eu_ets_auctions_wide_revenue_eur.csv", encoding="utf-8-sig")
rev = [c for c in r.columns if c.startswith("revenue_eur_")]
assert (r[rev].sum(axis=1) - r.total_revenue_eur).abs().max() < 1e-3
cz = r.groupby(["year", "certificate"]).revenue_eur_CZ.sum().unstack(fill_value=0)   # EUA=general, EUAA=aviation
cz["narodni_vynos"] = cz.sum(axis=1)
```

Výsledek ČR (mil. EUR; MF = odhad pro rata): 2021 604,0 (MF≈1 112) · 2022 673,6 (≈1 615) · 2023 776,1 (≈1 663) · 2024 662,6 (≈1 587) · 2025 558,7 (≈1 640).

Chybějící vstupy: (a) MF po státech a letech – výplaty EIB / rozhodnutí Komise o výplatách ([N] z dat; viz stránka MF), (b) klíč RRF/REPowerEU po státech (MX) – nařízení o REPowerEU kapitolách / rozhodnutí Komise, (c) klíč Sociálního klimatického fondu po státech, (d) 2025 rozdělení general × aviation, (e) hlášení států o užití výnosů (EEA), pro užití, ne pro výši výnosu.

## 5. Ověření (rok 2024)

| Položka | Data | Komise/EEA | Odchylka |
|---|---|---|---|
| Celkem | 38 811,46 mil. | 38,8 mld. | +0,03 % (zaokrouhlení) |
| EU-27 státy | 24 388,997 mil. | 24,4 mld. | −0,05 % |
| Fondy IF / MF / RRF | 2 290,7 / 6 270,5 / 5 606,5 | tab. 8: 2 290,7 / 6 270,5 / 5 606,5 | 0,0 |
| NO+IS+LI+XI | 254,7 | EEA ≈ 0,25 mld. | shoda |
| **ČR** | **662,586 mil.** (EUA 658,188 + EUAA 4,398) | **662,6 mil.** (tab. 6 SWD 2025) | **−0,0135 mil. = −13,5 tis. EUR (−0,002 %)** |

Vysvětlení: tab. 6 je nadepsána „general allowances“, ale číselně odpovídá **EUA + EUAA** všech 27 států (max. odchylka 0,046 mil.), zatímco jen EUA se liší až o 68 mil. (ČR o 4,41 mil. = 0,67 %, to je aviation). Tab. C za 2023, kde je general × aviation rozděleno zvlášť, sedí na EUA a EUAA zvlášť. Závěr: štítek „general“ v tab. 6 za 2024 je volný a 662,6 mil. zahrnuje i letectví [O – odvozeno z číselné shody]. Upozornění: čísla Komise pravděpodobně pocházejí ze stejných reportů EEX, shoda tedy potvrzuje přepis a úplnost, ne nezávisle čisté příjmy států. (EEA v textu uvádí IF 2,4 mld.; tab. 8 Komise i data 2,29 mld.)

Rok 2025: celkem 43,23 mld. (Komise „přes 43 mld.“), státy EU-27 23,86 mld. (Komise „asi 24 mld.“). Anomálie k ověření: Lucembursko má v datech poslední nenulový objem 2024-11-13, přestože letecký podíl dostávalo každý rok.

## 6. Co z dat určit nelze
* Rozpad MF (2 % / 2,5 % / převody) a MF po státech a letech.
* General × aviation od 2025.
* Zda sloupec státu je prokazatelně čistý vůči převodům 10d(4) (strukturálně ano, z dat nedokazatelné).
* Klíč států pro MX (RRF) a SF; význam XA.
* Skutečné národní užití výnosů (kompenzace nepřímých nákladů, účelovost), vlastní zdroje EU.

## 7. Zdroje
* Směrnice 2003/87/ES, konsolidace: https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:02003L0087-20240301 (čl. 10, 10c, 10d, 3d, Přílohy IIa, IIb)
* MF, tabulka povolenek a převodů ČR: https://climate.ec.europa.eu/areas-action/eu-funding-climate-action/modernisation-fund_en
* Převody 10c: https://climate.ec.europa.eu/areas-action/carbon-markets/eu-emissions-trading-system-eu-ets/free-allocation/allocation-modernise-energy-sector_en
* Tab. 6–8 za 2024 (SWD(2025) 388): https://data.consilium.europa.eu/doc/document/ST-16428-2025-ADD-1/en/pdf
* Tab. C–E za 2023 (SWD 2024): https://eu.dk/samling/20241/kommissionsforslag/KOM(2024)0538/forslag/2090019/2939410.pdf
* 38,8 / 24,4 mld.: https://climate.ec.europa.eu/areas-action/carbon-markets/eu-emissions-trading-system-eu-ets/what-are-ets-revenues-used_en ; https://www.eea.europa.eu/en/analysis/indicators/use-of-auctioning-revenues-generated
* Konec EUAA aukcí v 2025: https://climate.ec.europa.eu/news-other-reads/news/revised-2024-and-2025-eu-ets-auction-calendars-published-2024-07-31_en ; https://www.eex.com/fileadmin/Global/News/EEX/EEX_Customer_Information/2025/20250428_EEX_CI_EU_ETS2_Futures_final.pdf
* Provádění MF (EIB, 2023/2606): https://eur-lex.europa.eu/eli/reg_impl/2023/2606
