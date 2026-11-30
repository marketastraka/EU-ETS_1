# CLEANUP_LOG – úklid repozitáře 30. 11. 2026

Větev: `cleanup/2026-11-30`. Výchozí stav = commit `3e2b298` („update“, větev `main`). Každý krok je samostatný commit.

## Co se stalo

| Commit | Obsah |
|---|---|
| `212e9e8` Úklid 1/4 | Archivace do `_archive/` (struktura zachována, `git mv`) |
| `15d4add` Úklid 2/4 | Nová struktura složek (228 souborů přesunuto bez změny obsahu) |
| `eabd291` Úklid 3/4 | Hardcodované cesty → relativní (6 skriptů, 1–4 % řádků) |
| Úklid 4/4 | `README.md`, `requirements.txt`, `docs/`, `data/raw/README.md`, tento log |

### Archivováno (`_archive/`, původní cesta zachována)
| Soubor / složka | Důvod |
|---|---|
| `uzavření_vs_snížení v průmyslu/` | starší kopie CZ-only analýzy; skripty a výstupy nahrazeny `src/emise/` a `outputs/cz/`; `ETS1_postup_a_kontext_EU_srovnani.md` je shodný s `docs/ETS1_postup_a_kontext.md` |
| `ets1_staty_rozklad_bez_cinnosti_20/`, `ets1_staty_rozklad_bez_energetiky/` | zastaralé varianty (podle kontextu) |
| `ets1_staty_rozklad_balik.zip` | pomocný balíček |
| `data.py` (kořen), `plátci vs příjemci/data.py` | scratch bez vstupního bodu (3. kopie byla ve složce `uzavření…`) |
| `plátci vs příjemci/glipse.py` | prázdný soubor |
| `Claude outputs/ets_prehled_staty.md` | duplikát souboru v `outputs/emise_vse/` |

### Přesunuto / přejmenováno
| Původně | Nově |
|---|---|
| `ets_*.py` (7 skriptů, včetně `ets_cz_rozklad.py` s ručními výjimkami) | `src/emise/` |
| `twopager/skripty/` | `src/twopager/` |
| `plátci vs příjemci/` | `aukce/` (README ponecháno samostatně) |
| `ets1_staty_rozklad/` | `outputs/emise_vse/` |
| `ets1_staty_rozklad_bez_spalovani/` | `outputs/emise_prumysl/` |
| `ets_cz_*.csv/png/svg` v kořeni | `outputs/cz/` |
| `ets_cz_postup*.ipynb`, `twopager/ets_cz_postup_zpracovani.ipynb` | `notebooks/` |
| `ETS1_postup_a_kontext.md` | `docs/` (cesty v něm aktualizovány) |
| `Claude outputs/*` | `outputs/firmy_trzby_co2/` (xlsx, grafy), `outputs/twopager_pdf/` (pdf), `aukce/doplnky/` (jiná verze `modernizacni_fond_vyplaty_a_narok.xlsx`) |

### Změněný kód (jen cesty)
`src/emise/ets_staty_rozklad.py`, `src/emise/ets_cz_rozklad.py` (výchozí vstup `data/raw/…`), `aukce/build_wide.py` (výchozí vstupní složka), `src/twopager/03_firmy.py`, `06_activity_scenar.py`, `11_ostatni_odvetvi_podsektory.py` (cesty k repu a `outputs/firmy_trzby_co2/`), `twopager/podklady.md` (odkazy na skripty).

## Ověření (před × po)
- `ets_staty_rozklad.py` – varianta „vše“: 133 CSV/MD, hashe shodné; souhrn, citlivost i kandidáti shodní bajt po bajtu s uloženými v repu.
- Varianta „průmysl“ (`ETS_VYRADIT_KODY=1,20`, `ETS_VYRADIT_ID=BG:95`) + `ets_top20_ukoncene.py`, `ets_top10_narust.py`, `ets_graf_porovnani.py`: souhrnný hash všech CSV/MD shodný před i po.
- `ets_staty_validace.py`: „VALIDACE OK“.
- `src/twopager/04_staty.py`: `g5n_eu_staty_2024.csv` shodný s uloženým.
- Neověřeno: `aukce/*.py` (vstupní reporty EEX nebyly zkoušeny), ostatní skripty twopageru (potřebují font Inter a Google tabulky), `ets_cz_rozklad.py` (jen syntaxe).
- Testováno v Linuxu s pandas 3.0.5; originály vznikly na Windows.

## Nejisté / k rozhodnutí
- Smazání `_archive/` (rozhodne autorka).
- `.gitignore`: jen návrh v `docs/gitignore_navrh.txt`; `data/raw/verified_emissions_2025_en.xlsx` je lokální kopie, v gitu není (do `.gitignore` zatím nepatří, takže ji nepřidávat přes `git add -A`).
- Licence chybí.
- `aukce/modernizacni_fond_vyplaty_a_narok.xlsx` a `aukce/doplnky/…` jsou dvě odlišné verze téhož souboru; zbývá rozhodnout, která platí.
- Složka `twopager/data/` a `trzby_firem/` obsahují částečně shodné soubory (`ets_cz_trzby_*`, `firmy_master.csv`) – nesloučeno.
- Pozn.: soubor `ETS1_postup_a_kontext.md` v Claude Projektu na claude.ai má staré cesty.

## Jak vrátit
- Celý úklid: `git checkout main` (původní stav je commit `3e2b298`).
- Jeden krok: `git revert <hash>`; archivovaný soubor vrátíš `git mv _archive/<cesta> <cesta>`.
