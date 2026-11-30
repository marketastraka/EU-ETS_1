# EU ETS1: z čeho pochází pokles emisí po státech (přehled)

Zdroj: verified_emissions_2025_en.xlsx (EUTL, extrakce 1. 4. 2026), stacionární zařízení, 2013 → poslední rok státu. Všechna čísla jsou z `ets_souhrn_staty.csv`. Zavřená = emise 0/chybí nebo < 5 % předchozího roku; podíly jsou z hrubého poklesu (součet záporných složek).

**Hlavní zjištění.** Vlajkou je označeno 25 z 32 kódů, takže vlajky samy o sobě málo rozlišují. Koncentrace (>30 %) se spouští u většiny malých států s pár zavřenými zařízeními. Pro interpretaci jsou důležitější tři věci níže: předběžný rok 2025, přečíslování zařízení a nekomparabilita GB.

**Pět nejzajímavějších států**

1. **Belgie** – zavřená 9,90 Mt = 59 % hrubého poklesu, nová zařízení +7,66 Mt, čistý pokles jen 20,1 %. Dvě největší „zavření“ z roku 2021 (ArcelorMittal Gent 1: 3,46 Mt; BASF Antwerpen 127a: 3,01 Mt) mají ve stejném roce téměř stejně velký nárůst zařízení s podobným názvem (+3,99 Mt; +3,00 Mt). Skoro jistě jde o přečíslování, ne o zavření. Po sloučení by zavřená klesla zhruba o 6,5 Mt a nová řádově o stejnou hodnotu (ke kontrole).
2. **Nizozemsko** – zavřená 28,2 Mt, tedy 111 % čistého poklesu (86,95 → 61,61 Mt); pokračující zařízení emise netto zvýšila o 2,6 Mt. Část jsou skutečná zavření uhelných elektráren (Maasvlakte 3, Gelderland, Rotterdam), ale chemické jednotky „BKG“ z roku 2021 (Chemelot, Dow, Yara, Shell) mají nárůst v sousedních jednotkách. Možné přečíslování, 19 kandidátů.
3. **Bulharsko (a stejně Dánsko, Malta, Lotyšsko, Lucembursko)** – pokles 82,7 %, zavřená 64 %. Za rok 2025 ale chybí hlášení u 63 zařízení s 13,93 Mt emisí v 2024 (73 % emisí 2024). Bez roku 2025 je pokles 41,9 % a zavřená jen 25,9 %. Dánsko: 256 nehlášených zařízení (93 %), pokles 98,1 % → 61,7 %, zavřená 42 % → 7 %. Zavření je zde převážně artefakt neúplných dat.
4. **Polsko** – největší absolutní zavřená složka (55,5 Mt, 53 % hrubého poklesu), ale 261 zařízení (42,58 Mt, 28,6 % emisí 2024) nemá za 2025 hlášení. Bez 2025: pokles 27,7 %, zavřená 21,2 %. Největší „zavřená“ zařízení (4,77 Mt; 3,37 Mt) jsou z roku 2025, tedy nejistá. 72 kandidátů na sloučení.
5. **Estonsko** – pokles 74,1 %, zavřená jen 4,2 % hrubého poklesu. Skutečné snižování v pokračujících zařízeních (−11,3 Mt); data bez 2025 to potvrzují (71,8 %). Opak Belgie a Nizozemska. Podobně Finsko, Slovinsko, Německo (zavřená 12 %), ČR (14 %).

**ČR pro srovnání.** Pokles 40,9 % (67,71 → 40,03 Mt). Reprodukce původního skriptu sedí přesně (27,68 Mt, zavřená 2,45 Mt při X = 0 %). S výchozím prahem 5 % je zavřená 4,0 Mt (14,4 % hrubého poklesu), přeřazeno 18 zařízení / 1,56 Mt. Kořenová verze skriptu s ručním přeřazením Liberty a Sokolovské dává 8,52 Mt (30,8 %), zde je vypnuta kvůli srovnatelnosti.

**Co je jisté.** Součty po státech přesně sedí na soubor, rozklad sedí na změnu emisí (assert), ČR je reprodukována, namátkově ověřeno 5 zařízení.
**Co je nejisté.** Rok 2025 (zejména BG, DK, MT, LV, LU, PL, FR, XI); přečíslování mimo shodu držitele či podobnost názvu (SK: U. S. Steel Košice figuruje jako nové, 3,23 Mt nových); práh „téměř nula“ mění zavřenou složku výrazně (DE: 10,98 Mt při 5 %); GB má data jen do 2020 a není srovnatelné; LI má zanedbatelné emise.
