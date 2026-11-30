# EU ETS1 – příjemci a plátci

Analýza systému obchodování s emisními povolenkami EU (EU ETS1): **kdo v něm platí a kdo z něj čerpá**. Repozitář má dvě propojené části:

1. **Emise (plátci):** z čeho pochází pokles ověřených emisí stacionárních zařízení po státech (2013–2025): zavírání zařízení × skutečné snižování × nová zařízení × zařízení vyňatá ze systému. Hlavní výstup: srovnání 32 registrů a rozbor ČR.
2. **Aukce a Modernizační fond (příjemci):** kolik z aukcí povolenek připadá kterému státu a kolik vyplácí Modernizační fond.

Navazuje `twopager/` – podklady k dvoustránce „Je pokles emisí v ČR způsoben přesunem výroby do zahraničí?“.

## Rychlý start (Windows)

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Pak stáhni vstupní data (viz [`data/raw/README.md`](data/raw/README.md)) a spusť hlavní analýzu:

```
python src/emise/ets_staty_rozklad.py data/raw/verified_emissions_2025_en.xlsx outputs/emise_vse
```

Trvá asi minutu (graf a tabulky pro každý stát). Bez druhého argumentu se výstup uloží do `ets_staty_vystup/`.

### Všechny kroky části „emise“

| Co | Příkaz |
|---|---|
| Vše (všechna stacionární zařízení) | `python src/emise/ets_staty_rozklad.py <xlsx> outputs/emise_vse` |
| Jen průmysl (bez spalování paliv; činnosti 1 a 20, bez TEC Varna) | PowerShell: `$env:ETS_VYRADIT_KODY="1,20"; $env:ETS_VYRADIT_ID="BG:95"; python src/emise/ets_staty_rozklad.py <xlsx> outputs/emise_prumysl` |
| Společný graf vše × průmysl | `python src/emise/ets_graf_porovnani.py outputs/emise_vse/ets_souhrn_staty.csv outputs/emise_prumysl/ets_souhrn_staty.csv outputs/emise_prumysl/ets_graf_porovnani` |
| Top 20 ukončených zařízení v EU | `python src/emise/ets_top20_ukoncene.py <xlsx> outputs/emise_prumysl 1,20` |
| Top 10 nárůstu emisí | `python src/emise/ets_top10_narust.py <xlsx> outputs/emise_prumysl 1,20` |
| Kontrola (reprodukce ČR, součty, náhodných 5 zařízení) | `python src/emise/ets_staty_validace.py <xlsx> outputs/emise_vse` (proměnné `ETS_VYRADIT_*` nesmí být nastavené) |
| Rozbor jen ČR s ručními výjimkami (Liberty Ostrava, Sokolovská uhelná) | `python src/emise/ets_cz_rozklad.py [xlsx] [výstupní složka]` |

Top 20 a top 10 čtou `ets_kandidati_slouceni.csv` z výstupní složky, takže před nimi musí proběhnout `ets_staty_rozklad.py` do stejné složky. Parametry (práh „téměř nula“, vyřazené činnosti, potvrzená sloučení) jsou popsané v záhlaví `ets_staty_rozklad.py`.

### Aukce a Modernizační fond

Podrobně v [`aukce/README.md`](aukce/README.md). Z kořene repozitáře:

```
$env:ETS_OUT_PATH="aukce"; python aukce/build_wide.py   # PowerShell; sloučí 14 ročních reportů EEX z data/raw/emission-spot-…
                                                   # (bez ETS_OUT_PATH se výstup zapíše do složky se vstupními daty)
cd aukce
python vynosy_statu.py                     # výnos z aukcí připadající státům
python mf_vyplaty_po_statech.py            # schválené výplaty z Modernizačního fondu
```

### Twopager

Skripty `src/twopager/01_…` až `11_…` se spouštějí po sobě; argumenty jsou v záhlaví každého souboru. Skript `04_staty.py` jsem po úklidu ověřil, ostatní jen z hlediska cest. Grafy používají font Inter (`/usr/share/fonts/opentype/inter/`), na Windows je potřeba cestu v `02_grafy.py` a `09_graf_zavrena_activity.py` upravit. Vstupem jsou i tabulky v `trzby_firem/`.

## Struktura repozitáře

```
README.md  requirements.txt
data/raw/            surová data (nejsou v gitu, viz README uvnitř)
src/emise/           skripty analýzy emisí po státech (a ČR)
src/twopager/        očíslované skripty podkladů dvoustránky
aukce/               aukce EEX a Modernizační fond: skripty, data, validace, vlastní README
trzby_firem/         tržby firem k párování s emisemi (pilot 50 + doplněk, master tabulka firem)
twopager/            data, grafy a PDF dvoustránky, podklady.md
outputs/emise_vse/       výsledky analýzy – všechna zařízení
outputs/emise_prumysl/   výsledky – jen průmysl (aktuální finální verze)
outputs/cz/              výstupy rozboru ČR (ets_cz_*)
outputs/firmy_trzby_co2/ aktivita × intenzita u firem, grafy CO2 / tržby
outputs/twopager_pdf/    starší verze PDF dvoustránky
notebooks/           notebooky s postupem pro ČR
docs/                kontext a rozhodnutí, slovník pojmů, návrh .gitignore, CLEANUP_LOG.md
_archive/            zastaralé a duplicitní soubory (rozhodni o smazání)
```

## Hlavní výstupy

- `outputs/emise_vse/ets_souhrn_staty.csv` – rozklad poklesu po státech (zavřená, nová, pokračující, mimo rozsah; Mt a podíly), `ets_citlivost_staty.csv` (7 variant), `ets_prehled_staty.md` (jednostránkový přehled), grafy `ets_graf_staty_pct/Mt`.
- `outputs/emise_prumysl/` – totéž jen pro průmysl, `ets_graf_porovnani_*` (vlevo vše, vpravo průmysl), žebříčky `ets_top20_ukoncena_zarizeni_*` a `ets_top10_narust_emisi_*`.
- `outputs/emise_vse/<KÓD>/` – podklady po státech (klasifikace zařízení, top 10 zavřených).
- `aukce/eu_ets_auctions_*.csv`, `vynosy_statu_po_letech.csv`, `mf_vyplaty_po_statech.csv`.

Metodika, rozhodnutí a jejich důvody jsou v [`docs/ETS1_postup_a_kontext.md`](docs/ETS1_postup_a_kontext.md), pojmy ve [`docs/slovnik_pojmu.md`](docs/slovnik_pojmu.md).

## Známá omezení

- **Rok 2025 je předběžný.** U BG, DK, MT, LV, LU, PL, FR a XI chybí hlášení části zařízení, takže podíl „zavřených“ je nadsazený.
- **Přečíslování zařízení** není zachyceno vždy (BE, NL, PL Płock a další); kandidáti na sloučení jsou v `ets_kandidati_slouceni.csv` a potvrzují se ručně.
- GB má v datech emise jen do 2020, proto není ve srovnání.
- Vyřazení spalování podle kódu činnosti dělí areály s různými kódy; činnost je kód z registru, ne popis provozu ani palivo.
- Hodnoty po státech v aukčních reportech jsou výnosy v EUR, ne tCO2 (objem je dopočet).
- Reprodukce ověřena na pandas 3.0.5 (Linux); skripty mimo `src/emise/` (aukce, twopager) nejsou automaticky testované.
- Licence repozitáře zatím není určena.
