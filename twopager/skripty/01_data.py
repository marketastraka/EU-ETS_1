# -*- coding: utf-8 -*-
"""Podklady pro twopager. Používá funkce z ets_staty_rozklad.py (jen import, žádný zápis do původních složek).
Spuštění: python3 -I 01_data.py <xlsx EUTL> <složka s ets_*.py> <výstupní složka data/>"""
import sys, os
XLSX, SKR, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
sys.argv = ['x', XLSX, '/tmp/ets_tmp_out']
sys.path.insert(0, SKR)
import pandas as pd, numpy as np
import ets_staty_rozklad as S
os.makedirs(OUT, exist_ok=True)
df, filtr, raw = S.nacti_vse(XLSX)
sl = S.nacti_sloucovani()
R = S.analyzuj_stat(df, 'CZ', 2025, sl, near_zero=0.05)       # čistá metodika, práh 5 %
agg, L, E, cz = R['agg'], R['long'], R['E'], R['cz']
c = agg[S.CATS].sum(); g = S.hruby_pokles(c)
# 1) složky celkem (waterfall)
w = pd.DataFrame({'krok': ['emise 2013', 'zavřená zařízení', 'pokračující zařízení', 'nová zařízení', 'mimo rozsah ETS', 'emise 2025'],
                  'Mt': [E[2013].sum()/1e6, c.zavrena/1e6, c.pokracujici/1e6, c.nova/1e6, c.mimo_rozsah/1e6, E[2025].sum()/1e6]})
w.to_csv(f'{OUT}/g1_cz_slozky_celkem.csv', index=False, encoding='utf-8-sig')
pd.DataFrame({'ukazatel': ['hrubý pokles Mt', 'čistý pokles Mt', 'pokles %', 'podíl zavřených (z hrubého) %', 'podíl pokračujících (z hrubého) %'],
              'hodnota': [g/1e6, -c.sum()/1e6, -c.sum()/E[2013].sum()*100, -c.zavrena/g*100, -c.pokracujici/g*100]}).to_csv(f'{OUT}/g1_cz_klicova_cisla.csv', index=False, encoding='utf-8-sig')
# 1b) citlivost definice zavřené
rows = []
for lab, nz, ru in [('Přísně: emise klesly na nulu (práh 0 %)', 0, ()), ('Hlavní: nula nebo méně než 5 % předchozího roku', 0.05, ()), ('Volně: + ručně Liberty Ostrava a Vřesová', 0, (73, 410, 117))]:
    Rx = S.analyzuj_stat(df, 'CZ', 2025, sl, near_zero=nz, rucne=ru); cx = Rx['agg'][S.CATS].sum(); gx = S.hruby_pokles(cx)
    rows.append(dict(varianta=lab, zavrena_Mt=-cx.zavrena/1e6, hruby_pokles_Mt=gx/1e6, podil_zavrena_pct=-cx.zavrena/gx*100, podil_pokracujici_pct=-cx.pokracujici/gx*100))
pd.DataFrame(rows).to_csv(f'{OUT}/g1b_cz_citlivost_definice.csv', index=False, encoding='utf-8-sig')
# 2) úrovně emisí energetika × průmysl
kod = cz.MAIN_ACTIVITY_TYPE_CODE.reindex(E.index)
en = kod.isin([1, 20])
lv = pd.DataFrame({'rok': E.columns, 'energetika_a_teplo_Mt': E[en].sum().values/1e6, 'prumysl_Mt': E[~en].sum().values/1e6})
lv.to_csv(f'{OUT}/g2_cz_urovne_energetika_prumysl.csv', index=False, encoding='utf-8-sig')
# 2b) největší roční skoky zařízení
Lx = L.copy(); Lx['nazev'] = Lx.INSTALLATION_IDENTIFIER.map(cz.INSTALLATION_NAME); Lx['kod'] = Lx.INSTALLATION_IDENTIFIER.map(kod)
Lx['skupina'] = np.where(Lx.kod.isin([1, 20]), 'energetika', 'prumysl')
sk = Lx.reindex(Lx.zmena.abs().sort_values(ascending=False).index).head(40)[['rok', 'nazev', 'skupina', 'kat', 'zmena']]
sk['zmena_Mt'] = sk.zmena/1e6; sk.drop(columns='zmena').to_csv(f'{OUT}/g2b_cz_nejvetsi_skoky_zarizeni.csv', index=False, encoding='utf-8-sig')
Lx.groupby(['rok', 'skupina']).zmena.sum().div(1e6).unstack().to_csv(f'{OUT}/g2c_cz_rocni_zmena_skupiny_Mt.csv', encoding='utf-8-sig')
# 3) zavřená zařízení (top)
z = Lx[Lx.kat == 'zavrena'].groupby('INSTALLATION_IDENTIFIER').agg(dE_Mt=('zmena', lambda s: s.sum()/1e6), roky=('rok', lambda s: ','.join(map(str, s))))
z['nazev'] = cz.INSTALLATION_NAME.reindex(z.index); z['ucet'] = cz.ACCOUNT_CLOSURE.reindex(z.index)
z['podil_zavrene_slozky_pct'] = z.dE_Mt/(c.zavrena/1e6)*100
z = z.sort_values('dE_Mt'); z['kumulativne_pct'] = z.podil_zavrene_slozky_pct.cumsum()
z.to_csv(f'{OUT}/g3_cz_zavrena_zarizeni_X5.csv', encoding='utf-8-sig')
# roční složky
ag = agg.copy()/1e6; ag.to_csv(f'{OUT}/g1c_cz_rocni_slozky_Mt.csv', encoding='utf-8-sig')
print(w.round(3).to_string()); print(pd.read_csv(f'{OUT}/g1_cz_klicova_cisla.csv').round(2)); print(pd.DataFrame(rows).round(2).to_string()); print(z.head(6).round(3).to_string())

# ---- HLAVNÍ DEFINICE (rozhodnutí autorky): zavřená = emise klesly na nulu + ručně Liberty Ostrava (73, 410) a Vřesová (117)
RUC = (73, 410, 117)
Rh = S.analyzuj_stat(df, 'CZ', 2025, sl, near_zero=0.0, rucne=RUC)
aggh, Lh, Eh, czh = Rh['agg'], Rh['long'], Rh['E'], Rh['cz']
ch = aggh[S.CATS].sum(); gh = S.hruby_pokles(ch)
pd.DataFrame({'krok': ['emise 2013', 'zavřená zařízení', 'pokračující zařízení', 'nová zařízení', 'mimo rozsah ETS', 'emise 2025'],
              'Mt': [Eh[2013].sum()/1e6, ch.zavrena/1e6, ch.pokracujici/1e6, ch.nova/1e6, ch.mimo_rozsah/1e6, Eh[2025].sum()/1e6]}).to_csv(f'{OUT}/g1h_cz_slozky_hlavni.csv', index=False, encoding='utf-8-sig')
pd.DataFrame({'ukazatel': ['hrubý pokles Mt', 'čistý pokles Mt', 'pokles %', 'podíl zavřených (z hrubého) %', 'podíl pokračujících (z hrubého) %'],
              'hodnota': [gh/1e6, -ch.sum()/1e6, -ch.sum()/Eh[2013].sum()*100, -ch.zavrena/gh*100, -ch.pokracujici/gh*100]}).to_csv(f'{OUT}/g1h_cz_klicova_cisla_hlavni.csv', index=False, encoding='utf-8-sig')
zh = Lh[Lh.kat == 'zavrena'].groupby('INSTALLATION_IDENTIFIER').agg(dE_Mt=('zmena', lambda s: s.sum()/1e6), roky=('rok', lambda s: ','.join(map(str, sorted(set(s))))))
zh['nazev'] = czh.INSTALLATION_NAME.reindex(zh.index); zh['ucet'] = czh.ACCOUNT_CLOSURE.reindex(zh.index)
zh['rucne'] = zh.index.isin(RUC); zh['E2025_Mt'] = Eh[2025].reindex(zh.index).fillna(0)/1e6
zh['podil_zavrene_slozky_pct'] = zh.dE_Mt/(ch.zavrena/1e6)*100
zh = zh.sort_values('dE_Mt'); zh['kumulativne_pct'] = zh.podil_zavrene_slozky_pct.cumsum()
zh.to_csv(f'{OUT}/g3h_cz_zavrena_zarizeni_hlavni.csv', encoding='utf-8-sig')
print(pd.read_csv(f'{OUT}/g1h_cz_klicova_cisla_hlavni.csv').round(2)); print(zh.head(7).round(3).to_string())
