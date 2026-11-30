# -*- coding: utf-8 -*-
"""Top 50 držitelů zařízení v ČR mimo energetiku podle kategorizace v listu Activity, řazeno podle maxima ročních emisí 2013–2024.
Držitel = IČO z firmy_master.csv (installation_ids). Firma je „neenergetická“ podle součtu emisí jejích zařízení, která mají Real Activity ≠ Výroba elektřiny a tepla.
Spuštění: python3 -I 07_top50_neenergeticke.py <dir s ets_staty_rozklad.py> <data/> <verified_emissions xlsx> <pilot50 xlsx s Activity> <firmy_master.csv>"""
import sys
SKR, OUT, XLSX, SHEET, FM = sys.argv[1:6]
sys.argv = ['x', XLSX, '/tmp/ets_tmp_out']; sys.path.insert(0, SKR)
import pandas as pd, numpy as np, ets_staty_rozklad as S
df, f, raw = S.nacti_vse(XLSX); sl = S.nacti_sloucovani()
R = S.analyzuj_stat(df, 'CZ', 2025, sl, near_zero=0.05); E, cz = R['E'], R['cz']
a = pd.read_excel(SHEET, sheet_name='Activity').dropna(subset=['Installation ID']); act = a.drop_duplicates('Installation ID').set_index('Installation ID')['Real Activity']
real = cz.PERMIT_IDENTIFIER.astype(str).str[:7].map(act).reindex(E.index)
real = real.fillna(pd.Series(np.where(cz.MAIN_ACTIVITY_TYPE_CODE.reindex(E.index).isin([1, 20]), 'Výroba elektřiny a tepla', 'Ostatní odvětví'), index=E.index))
m = pd.read_csv(FM, dtype={'ico': str}).dropna(subset=['ico'])
own = {}
for r in m.itertuples():
    for i in str(r.installation_ids).split(';'):
        if i.strip(): own[int(i)] = (r.ico, r.drzitel)
nb = [i for i in E.index if i not in own]; print('zařízení bez držitele ve firmy_master:', len(nb), '| z toho neenergetických (dle Activity):', int((real[nb] != 'Výroba elektřiny a tepla').sum()), '| jejich emise 2013 %.2f Mt, 2024 %.2f Mt' % (E.loc[[i for i in nb if real[i] != 'Výroba elektřiny a tepla'], 2013].sum()/1e6, E.loc[[i for i in nb if real[i] != 'Výroba elektřiny a tepla'], 2024].sum()/1e6))
t = pd.DataFrame({'id': E.index, 'ico': [own.get(i, (None, None))[0] for i in E.index], 'drzitel': [own.get(i, (None, None))[1] for i in E.index], 'real': real.values,
                  'nazev': cz.INSTALLATION_NAME.reindex(E.index).values, 'E2013': E[2013].values, 'E2015': E[2015].values, 'E2024': E[2024].values, **{f'Y{y}': E[y].values for y in range(2013, 2025)}})
ne = t[t.real != 'Výroba elektřiny a tepla']
def agg(g):
    sek = g.groupby('real').E2013.sum().sort_values(ascending=False)
    ymax = max(g[f'Y{y}'].sum() for y in range(2013, 2025))/1e6
    return pd.Series({'maximum_ročních_emisí_Mt': ymax, 'drzitel': g.drzitel.iloc[0], 'hlavni_odvetvi_dle_Activity': sek.index[0] , 'zarizeni_neenergeticka': len(g),
                      'emise_2013_Mt': g.E2013.sum()/1e6, 'emise_2015_Mt': g.E2015.sum()/1e6, 'emise_2024_Mt': g.E2024.sum()/1e6})
x = ne[ne.ico.notna()].groupby('ico').apply(agg).reset_index()
x['zmena_2013_2024_pct'] = np.where(x.emise_2013_Mt > 0, (x.emise_2024_Mt/x.emise_2013_Mt - 1)*100, np.nan)
x['podil_na_neenergetice_2024_pct'] = x.emise_2024_Mt / (ne.E2024.sum()/1e6) * 100; x['podil_na_neenergetice_2013_pct'] = x.emise_2013_Mt / (ne.E2013.sum()/1e6) * 100
x = x.sort_values('maximum_ročních_emisí_Mt', ascending=False).head(50).reset_index(drop=True); x.insert(0, 'poradi', x.index + 1)
x['kum_podil_2024_pct'] = x.podil_na_neenergetice_2024_pct.cumsum()
x.to_csv(f'{OUT}/top50_neenergeticke_firmy_activity.csv', index=False, encoding='utf-8-sig')
print(len(ne), 'neenergetických zařízení; emise 2024 celkem %.2f Mt, 2013 %.2f Mt' % (ne.E2024.sum()/1e6, ne.E2013.sum()/1e6))
print(x.round(2).to_string())
