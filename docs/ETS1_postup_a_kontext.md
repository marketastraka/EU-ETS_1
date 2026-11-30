# EU ETS1 – rozklad poklesu emisí po státech: postup, rozhodnutí, výstupy (stav 26. 11. 2026; cesty aktualizovány po úklidu 30. 11. 2026)

> Souhrn práce z konverzace v projektu „EU ETS_1 Příjemci a plátci“. Slouží jako kontext pro další konverzace: co se udělalo, proč, kde jsou soubory a co je nejisté. Čísla jsou z dat (`verified_emissions_2025_en.xlsx`), u každého je uveden zdroj.

## 1. Zadání (metaprompt)
Pro každý členský stát zjistit, z čeho pochází pokles ověřených emisí stacionárních zařízení v EU ETS1: **zavírání** (emise na 0/chybí) × **skutečné snižování** (pokračující zařízení) × **nová zařízení** × **mimo rozsah ETS** (`"Excluded"`). Zobecnit hotovou analýzu pro ČR na všechny státy, porovnat a zvýraznit zajímavé případy. Pravidla: nevymýšlet čísla, u neshod zastavit a říct, česky, desetinná čárka, barvy `zavrena #D55E00`, `nova #009E73`, `pokracujici #0072B2`, šedá = mimo rozsah. Původní soubory nepřepisovat.

## 2. Vstupní data a pasti (ověřeno)
- Soubor: `G:\My Drive\EU_ETS1\verified_emissions_2025_en.xlsx`, list `data`, `header=2`, extrakce EUTL **2026-04-01**. 18 993 řádků; po filtru stacionárních zařízení **13 490** (vyřazeno 1 516 letectví a 3 987 námořních). 32 kódů registru (`REGISTRY_CODE`).
- Stacionární = `ACCOUNT_TYPE` začíná `OPERATOR` a kód činnosti není 10/50/60. Prázdné = nehlášeno, `0` = skutečná nula, `"Excluded"` = mimo rozsah (není zavření).
- **Klíč zařízení = (`REGISTRY_CODE`, `INSTALLATION_IDENTIFIER`).** ID se opakuje napříč státy (7 876 duplicit), uvnitř státu je unikátní.
- `IDENTIFIER_IN_REG` je název držitele, ale u IT, RO, GB, IE je z velké části zástupný text „Operator Account“ → pro párování zařízení nepoužitelný.
- **GB** má v datech emise jen do 2020 (od 2021 nuly/prázdné), v souhrnu je jako období 2013–2020 a není v grafech. **XI** (Severní Irsko) má data do 2025. **LI** má zanedbatelné emise. Data jsou srovnatelná od 2013.
- **Rok 2025 je předběžný.** Nehlášeno za 2025 (podíl emisí 2024): BG 63 zař. / 13,93 Mt (73 %), DK 256 / 7,69 Mt (93 %), MT 74 %, LV 45 %, LU 38 %, PL 261 / 42,58 Mt (28,6 %), FR 143 / 11,28 Mt (17,7 %), XI 14,6 %. U těchto států je podíl „zavřených“ z velké části artefakt chybějících hlášení.
- Všechny kódy činností jsou mapovány na sektory/činnosti (slovník `SEKTOR`, `AKTIVITA` v `ets_spolecne.py`); nechybí žádný kód.

## 3. Metodika (jako u ČR, parametrizovaná)
Pro každé zařízení a rok t (2014–poslední rok státu) je změna dE = E_t − E_{t−1} zařazena do jedné kategorie:
- **zavřená:** E_{t−1} > 0 a E_t == 0/chybí (ne Excluded); nově také „téměř nula“ 0 < E_t < **5 %** E_{t−1} (práh parametr, varianty 0/2/5/10 %). Do složky jde celá dE.
- **nová:** dříve nikdy E > 0, v t E > 0. **mimo rozsah:** E_{t−1} > 0 a v t „Excluded“. **pokračující:** zbytek (i návraty po mezeře).
- Součet složek přesně sedí na změnu emisí státu (assert). Kumulativně vůči 2013.
- **Hrubý pokles** = součet záporných kategoriových součtů; podíly a vlajky z něj. „Pokračující“ je čisté saldo zařízení (poklesy minus nárůsty), proto u států, kde pokračující emise netto rostly (NL, CY, IE, EE v průmyslu), vychází podíl zavřených 100 % – čtěte i sloupec `zavrena_k_cistemu_poklesu_%`.
- Citlivostní analýza (7 variant) po státech: `ets_citlivost_staty.csv`. Varianta „bez posledního roku“ (rok 2025 vynechán) je v souhrnu.
- Vlajky (prahy parametry): podíl zavřených > 50 %, pokles > 50 %, nová > 10 % hrubého poklesu, jedno zavřené zařízení > 30 % zavřených emisí, mimo rozsah > 5 %, nehlášeno v posledním roce > 5 % emisí předchozího roku. Spouštějí se u 25 z 32 kódů (málo rozlišují; koncentrace se spouští u většiny malých států). Uživatelka je z grafů nakonec nechtěla.

## 4. Klíčová rozhodnutí a jejich důvod
| Rozhodnutí | Důvod |
|---|---|
| Základ = **čistá metodika bez ručních výjimek** (ruční přeřazení Liberty Ostrava, Sokolovská uhelná vypnuto, zapíná se `RUCNE_ZAVRENO`) | Kořenová verze `ets_cz_rozklad.py` s ručním přeřazením dává pro ČR zavřených 8,52 Mt; zadání (a verze v podsložce) 2,45 Mt. Pro srovnání států ruční výjimky nejdou. Uživatelka původně vybrala kořenovou verzi, základ jsem zvolil čistý a řekl to. |
| Práh „téměř nula“ **5 %** | Výchozí z metapromptu; ČR: zavřená 4,0 Mt (14,4 % hrubého poklesu), přeřazeno 18 zařízení / 1,56 Mt. |
| Sloučení zařízení se **neprovádí automaticky** | Jen kandidáti (`ets_kandidati_slouceni.csv`), potvrzení uživatelkou. Výjimka CZ Ledvice 424→121 (potvrzeno dříve). |
| GB mimo srovnání | Data jen do 2020. |
| „Bez elektráren a tepláren“ = vyřazení **činností 1 a 20** (spalování paliv) | V datech nejde oddělit elektrárny od tepláren a průmyslových kotelen. Uživatelka to výslovně chtěla (vyřazuje se i teplárna). |
| **TEC Varna (BG, id 95)** vyřazena **jen z pravého/„průmyslového“ grafu a žebříčku** (`ETS_VYRADIT_ID=BG:95`) | Informace uživatelky, že jde o uhelnou elektrárnu (v datech vedena pod kódem 99). V levém grafu („vše“) zůstává. |
| Top 20 ukončených: jen státy EU (bez GB, XI, NO, IS, LI), poslední rok s emisemi 2013–2023, bez později „Excluded“, bez podezření na přečíslování | Aby žebříček nebyl tvořen přečíslováním. |

## 5. Co se zjistilo (hlavní čísla)
- **Reprodukce ČR:** pokles 27,68 Mt, zavřená 2,45 Mt, nová 0,09, pokračující −25,32 (X = 0 %), shoda s `ets_cz_citlivost.csv`.
- **Validace:** součty po státech = soubor (rozdíl 0 t), počty zařízení sedí (rozdíl 1 = sloučení Ledvic), vyřazené řádky jsou jen letectví/námořní, 5 zařízení ověřeno proti původním řádkům.
- **Pět nejzajímavějších států (celý ETS1):** **BE** (zavřená 9,90 Mt = 59 %, nová +7,66 Mt, čistý pokles 20,1 %; ArcelorMittal Gent a BASF Antwerpen přečíslovány v 2021), **NL** (zavřená 28,2 Mt = 111 % čistého poklesu; chemické jednotky „BKG“ sloučeny v 2021), **BG** (pokles 82,7 %, zavřená 64 %, bez 2025 jen 41,9 % / 26 %), **PL** (zavřená 55,5 Mt = 53 %; bez 2025 pokles 27,7 %, zavřená 21 %), **EE** (pokles 74 %, zavřená jen 4 % → skutečné snižování).
- **ČR:** pokles 40,9 % (67,71 → 40,03 Mt), zavřená 14,4 % hrubého poklesu (X = 5 %); bez spalování pokles jen ~11 %.
- **Proč je v grafu Belgie čistá změna malá:** nová zařízení tvoří +25 % emisí 2013 (renumbering), proti −39 % zavřených.
- **Top 20 ukončených zařízení v EU (bez spalování)** s činností: `ets_top20_ukoncena_zarizeni_EU_bez_spalovani.csv` (vede Air Liquide NL – SMR2 / vodík, Olefiny II PL / chemie, BOREALIS FR / amoniak, Refinaria do Porto, cementárny Lafarge FR). Verze se spalováním (vedou uhelné elektrárny, např. Uniper Maasvlakte 3) je v `…_vse.csv`.
- **Top 10 nárůstu emisí 2013 → 2024 (průmysl):** `ets_top10_narust_emisi_EU_bez_spalovani.csv`. Pořadí podle nárůstu po odečtení souvisejících zavřených zařízení. Vede Płock (PL, +4,5 Mt), Solvay Sodi (BG), Górażdże (PL) – **Płock a Solvay jsou pravděpodobně sloučení/přesun emisí** (poznámka v CSV).
- **Nová zařízení v BG:** 10 zařízení (součet prvního roku 0,17 Mt); TPP Varna je pravděpodobně pokračování TEC Varna (účet uzavřen 2017).

## 6. Skripty (po úklidu 30. 11. 2026 v `src/emise/`)
| Soubor | Co dělá |
|---|---|
| `ets_staty_rozklad.py` | Hlavní analýza po státech; `analyzuj_stat`, citlivost, vlajky, kandidáti na sloučení, grafy. |
| `ets_staty_validace.py` | Reprodukce ČR, kontrola součtů, filtru a 5 zařízení. |
| `ets_graf_porovnani.py` | Dva grafy vedle sebe: vše × průmysl (bez elektráren a tepláren). |
| `ets_top20_ukoncene.py` | Top 20 ukončených zařízení v EU (s činností). |
| `ets_top10_narust.py` | Top 10 nárůstu emisí (areály sloučené podle základu názvu). |
| `ets_spolecne.py` | Společné: státy EU, číselník činností česky, `stem()`. |

Spuštění (parametry přes argumenty/proměnné prostředí, cesty nejsou napevno):
```
python src/emise/ets_staty_rozklad.py <xlsx> <vystup>             # vše
ETS_VYRADIT_KODY=1,20 python src/emise/ets_staty_rozklad.py <xlsx> <vystup> # bez spalování paliv
ETS_VYRADIT_ID=BG:95  ...                                         # vyřadit konkrétní zařízení
ETS_SLOUCENI=potvrzene.csv ...                                    # CSV: registry,src,dst,nazev
python src/emise/ets_graf_porovnani.py <souhrn_vse.csv> <souhrn_bez.csv> <prefix>
python src/emise/ets_top20_ukoncene.py <xlsx> <vystup> [1,20]
python src/emise/ets_top10_narust.py   <xlsx> <vystup> [1,20]
```
Pozn.: `ets_top20_ukoncene.py` i `ets_top10_narust.py` čtou `ets_kandidati_slouceni.csv` z výstupní složky.

## 7. Výstupní složky (`outputs/`)
- `outputs/emise_vse/` (dříve `ets1_staty_rozklad/`) – vše (všechna stacionární zařízení): `ets_souhrn_staty.csv`, `ets_kandidati_slouceni.csv`, `ets_citlivost_staty.csv`, `ets_validace_*.csv`, `ets_prehled_staty.md` (1stránkový přehled), grafy `ets_graf_staty_pct/Mt`, `ets_graf_vlajky`, podsložky po státech (`<KOD>/ets_<kod>_rozklad_podklady|zarizeni_klasifikace|top10_zavrena.csv`).
- `outputs/emise_prumysl/` (dříve `ets1_staty_rozklad_bez_spalovani/`) – **aktuální finální verze „průmysl“** (kódy 1 a 20 vyřazeny, BG:95 vyřazeno): grafy `ets_graf_staty_*`, **`ets_graf_porovnani_pct/Mt`** (vlevo vše, vpravo průmysl, stejné pořadí států, nadpis „Jen průmysl (bez elektráren a tepláren)“), top 20 ukončených, top 10 nárůstu, plné tabulky.
- Zastaralé verze (`bez_cinnosti_20`, `bez_energetiky`) a pomocný zip jsou v `_archive/`.

## 8. Omezení a známá nejistota
1. **Rok 2025 předběžný** (viz výše) – zavřená složka u BG, DK, MT, LV, LU, PL, FR, XI nadsazená.
2. **Přečíslování/sloučení zařízení** není ve všech případech zachyceno (kandidáty jen podle držitele nebo podobnosti názvu). Největší známé případy: BE (Gent, BASF), NL (BKG), PL (Płock), BG (TEC/TPP Varna), SE (SSAB Luleå × Luleå KVV).
3. **Vyřazení podle kódu činnosti u zařízení** rozděluje areály s jednotkami různých kódů a může vyřadit velké hutě či továrny vedené pod kódem 20 (např. U. S. Steel Košice). Lepší by bylo seskupení na úrovni areálu.
4. Činnost je kód z registru, ne podrobný popis provozu (druh paliva v datech není).
5. Práh „téměř nula“ mění složku zavřených výrazně (DE při 5 %: 10,98 Mt přeřazeno oproti X = 0).

## 9. Otevřené kroky
- Potvrdit seznam sloučení z `ets_kandidati_slouceni.csv` (140 kandidátů; BE a NL nejdůležitější) a přepočítat.
- Rozhodnout, zda Płock a Solvay Sodi rozpočítat/vyřadit z top 10 nárůstu.
- **Navazující část „plátci vs. příjemci“** (zatím nedělat bez návrhu): navrhnout srovnání emise × bezplatný příděl (`ALLOCATION`) × aukční objem (výnos EUR / cena = tCO₂); pozor na kódy států (Řecko `GR` v emisích × `EL` v aukcích; `IF, MF, IX, MX, SF` nejsou státy) a na to, že aukční hodnoty po státech jsou výnosy v EUR.
- Případně seskupení na úrovni areálu místo filtru podle kódu činnosti.

## 10. Chronologie konverzace
1. Metaprompt → přečten repozitář, reprodukce ČR, zjištěn chybějící xlsx v repu (otevřena složka G:) a dvě odlišné verze skriptu.
2. Zobecnění na 32 registrů, validace, přehled (5 států), grafy po státech.
3. Úpravy grafu: bez energetiky → bez činnosti 20 → bez činností 1 a 20; vlajky z grafů pryč.
4. Dotazy: nová zařízení v Bulharsku, „spalování čeho?“ (v datech druh paliva není), Belgie.
5. Top 20 ukončených zařízení v EU (+ činnost), TEC Varna vyřazena z průmyslové části.
6. Společný graf vše × průmysl, top 10 nárůstu emisí (+ činnost).
