# Surová data (nejsou v gitu)

Sem patří zdrojové soubory. Jsou velké a stahují se z veřejných zdrojů, proto se nekomitují (viz `docs/gitignore_navrh.txt`).

| Soubor / složka | Zdroj | Použití |
|---|---|---|
| `verified_emissions_2025_en.xlsx` | EUTL (EU Transaction Log), extrakce ověřených emisí, stav **1. 4. 2026**, list `data`, hlavička na 3. řádku | všechny skripty v `src/emise/` a `src/twopager/` |
| `emission-spot-primary-market-auction-report-2012-2025-data/` | EEX, reporty primárního trhu s aukcemi EU ETS, 14 ročních souborů (2012–2019 `.xls`, 2020–2025 `.xlsx`) | `aukce/build_wide.py` |

Autorka je má uložené na `G:\My Drive\EU_ETS1\` (tam jsou i další podklady: CITL cube, registr provozovatelů, složka „Výnosy Modernizační fond“).
Po zkopírování se skripty spouštějí bez úprav cest.
