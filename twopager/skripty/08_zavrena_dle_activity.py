# -*- coding: utf-8 -*-
"""Zavřená zařízení (hlavní definice: emise klesly na nulu + ručně Liberty 73/410 a Vřesová 117) podle Real Activity (list Activity).
Spuštění: python3 -I 08_zavrena_dle_activity.py <dir s ets_staty_rozklad.py> <data/> <verified_emissions xlsx> <pilot50 xlsx s Activity>"""
import sys
SKR, OUT, XLSX, SHEET = sys.argv[1:5]
sys.argv = ['x', XLSX, '/tmp/ets_tmp_out']; sys.path.insert(0, SKR)
import pandas as pd, numpy as np, ets_staty_rozklad as S
df, f, raw = S.nacti_vse(XLSX); sl = S.nacti_sloucovani()
R = S.analyzuj_stat(df, 'CZ', 2025, sl, near_zero=0, rucne=(73, 410, 117)); L, E, cz = R['long'], R['E'], R['cz']
a = pd.read_excel(SHEET, sheet_name='Activity').dropna(subset=['Installation ID']); act = a.drop_duplicates('Installation ID').set_index('Installation ID')['Real Activity']
real = cz.PERMIT_IDENTIFIER.astype(str).str[:7].map(act).reindex(E.index)
real = real.fillna(pd.Series(np.where(cz.MAIN_ACTIVITY_TYPE_CODE.reindex(E.index).isin([1, 20]), 'Výroba elektřiny a tepla', 'Ostatní odvětví'), index=E.index))
kat = L.groupby('INSTALLATION_IDENTIFIER').kat.agg(lambda s: set(s))
def stav(i):
    k = kat.get(i, set())
    if 'zavrena' in k: return 'zavřené'
    if 'nova' in k: return 'nové'
    if 'mimo_rozsah' in k and not ({'pokracujici'} & k): return 'mimo rozsah'
    return 'pokračující'
t = pd.DataFrame({'id': E.index, 'nazev': cz.INSTALLATION_NAME.reindex(E.index).values, 'kod_EUTL': cz.MAIN_ACTIVITY_TYPE_CODE.reindex(E.index).values, 'real': real.values,
                  'stav': [stav(i) for i in E.index], 'E2013': E[2013].values/1e6, 'E2025': E[2025].values/1e6})
cl = L[L.kat == 'zavrena'].groupby('INSTALLATION_IDENTIFIER').agg(rok_zavreni=('rok', 'min'), dE=('zmena', lambda s: s.sum()/1e6))
t['rok_zavreni'] = t.id.map(cl.rok_zavreni); t['pokles_zavrene_Mt'] = t.id.map(cl.dE)
pr = L[L.kat == 'pokracujici'].groupby('INSTALLATION_IDENTIFIER').zmena.sum()/1e6; nv = L[L.kat == 'nova'].groupby('INSTALLATION_IDENTIFIER').zmena.sum()/1e6
t['zmena_pokracujici_Mt'] = t.id.map(pr); t['zmena_nova_Mt'] = t.id.map(nv)
t.to_csv(f'{OUT}/zarizeni_cz_stav_dle_activity.csv', index=False, encoding='utf-8-sig')
print(t.stav.value_counts().to_dict(), 'celkem', len(t))
pv = t.pivot_table(index='real', columns='stav', values='id', aggfunc='count', fill_value=0)
pv['celkem'] = pv.sum(axis=1); pv['podil_zavrenych_z_poctu_pct'] = 100*pv.get('zavřené', 0)/pv.celkem
g = t.groupby('real').agg(E2013_Mt=('E2013', 'sum'), E2025_Mt=('E2025', 'sum'), zavrena_dE_Mt=('pokles_zavrene_Mt', 'sum'), pokracujici_dE_Mt=('zmena_pokracujici_Mt', 'sum'), nova_dE_Mt=('zmena_nova_Mt', 'sum'))
g['zmena_pct'] = (g.E2025_Mt/g.E2013_Mt - 1)*100
hr = -(t.pokles_zavrene_Mt.sum() + t.zmena_pokracujici_Mt.clip(upper=0).sum())
out = pv.join(g); out['podil_na_zavrene_slozce_pct'] = 100*out.zavrena_dE_Mt/t.pokles_zavrene_Mt.sum()
out = out.sort_values('celkem', ascending=False); out.to_csv(f'{OUT}/zavrena_dle_activity_prehled.csv', encoding='utf-8-sig'); print(out.round(2).to_string())
c = t[t.stav == 'zavřené']; print('zavřených:', len(c), '| medián E v roce před zavřením (kt): ', round(t.loc[t.stav=='zavřené','E2013'].median()*1000,1), '| rok zavření:', c.rok_zavreni.value_counts().sort_index().to_dict())
print('velikost zavřených (E2013 Mt): <0,01:', int((c.E2013 < .01).sum()), '0,01–0,1:', int(((c.E2013 >= .01) & (c.E2013 < .1)).sum()), '>0,1:', int((c.E2013 >= .1).sum()))
