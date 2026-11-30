# Podklady k twopageru „Je pokles emisí v ČR způsobený přesunem výroby do zahraničí?“

Všechny cesty jsou relativní k `twopager/`. Grafy se generují skriptem `../src/twopager/02_grafy.py`, data skriptem `../src/twopager/01_data.py` (původní složky repa se nemění).

## Grafy a zdrojová data
| Graf | Soubor | Zdrojové CSV |
|---|---|---|
| G1 Složky poklesu (vodopád) | grafy/g1_cz_slozky.png/.svg | data/g1_cz_slozky_celkem.csv, data/g1_cz_klicova_cisla.csv |
| G1b Citlivost na definici zavřeného | grafy/g1b_cz_citlivost_definice.png/.svg | data/g1b_cz_citlivost_definice.csv |
| G2 Energetika × průmysl | grafy/g2_cz_energetika_prumysl.png/.svg | data/g2_cz_urovne_energetika_prumysl.csv, data/g2b_cz_nejvetsi_skoky_zarizeni.csv, data/g2c_cz_rocni_zmena_skupiny_Mt.csv |
| G3 Zavřená zařízení | grafy/g3_cz_zavrena_zarizeni.png/.svg | data/g3_cz_zavrena_zarizeni_X5.csv |
| G4 Firmy: tržby × emise | grafy/g4_firmy_trzby_emise.png/.svg | data/g4_firmy_dekompozice_okno_A.csv (26 firem) |
| G5 EU státy | grafy/g5_eu_staty.png/.svg | data/g5_eu_staty.csv |

Surová data: EUTL `verified_emissions_2025_en.xlsx` (extrakce 1. 4. 2026), stacionární zařízení (13 490 zařízení, 32 registrů; bez činností 10/50/60). Rok 2025 je předběžný.

## Tabulka neshod (dokument × data × návrh)
| # | Dokument říká | Data říkají | Řešení v twopageru |
|---|---|---|---|
| 1 | Poměr 70 / 30 (pokračující / zavřená) | Přísně 8,8 %, hlavní varianta (práh 5 %) 14,4 %, volně 30,7 %. Poměr 70 : 30 vznikl ručním přeřazením Liberty Ostrava a Vřesová. | Hlavní číslo 14,4 / 85,5 %; rozpětí 9–31 % uvedeno u čísla a v grafu G1b. |
| 2 | „99 %“ | Nereprodukovatelné. Čtyři největší zavřená zařízení = 77,9 %, pět = 92,6 % (ruční varianta). | Použito 78 % (čtyři zařízení). |
| 3 | Věta o zavírání zařízení v EU (DK/BE/PL/LU) | Za 2025 chybí hlášení u BG, DK, MT, LV, LU, PL, FR, XI; BE a NL jsou zkreslené přečíslováním. | Věta nahrazena; G5 ukazuje „všechna data“ a „bez 2025“. |
| 4 | Tabulky největších zavřených a rostoucích zařízení | Hodnoty sedí s CSV, ale Air Liquide (Botlek) a Olefiny II (Płock) vypadají jako přečíslování, ne zavření. Tabulka nárůstů používá rok 2024. | Do twopageru jen české zavřené (G3); přečíslování označeno jako odhad. |
| 5 | „60 / 20 / 10“ firem | Vzorek má 26 firem (ne 60): v nominálních tržbách 17 decoupling / 6 emise neklesly / 2 pokles hlavně tržeb / 1 hlavně intenzita; po očištění o inflaci 11 decoupling / 6 / 4 / 3 smíšené / 2. | Uvedeno 17 z 26 a 11 z 26; vzorek označen jako pilotní. |
| 6 | „41 %“ | 2013 → 2025, 40,9 %, předběžné 2025, stacionární zařízení, registr ČR. | Uvedeno −40,9 % včetně roku a rozsahu. |
| + | Důvody skoků (trh s elektřinou, poptávka po cementu) | Nejsou v datech EUTL. | Uvedeno jako „z veřejných zpráv“. |
| + | Liberty Ostrava „zavřená“ | Účet OPEN, 2025 předběžný, může jít o dočasnou odstávku. | Označeno u G3 a v textu. |
