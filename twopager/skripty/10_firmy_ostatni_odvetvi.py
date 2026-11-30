# -*- coding: utf-8 -*-
"""Seznam firem (IČO z listu Activity) se zařízeními v Real Activity „Ostatní odvětví“.
Spuštění: python3 -I 10_firmy_ostatni_odvetvi.py <data/> <pilot50 xlsx s Activity> <firmy_master.csv>"""
import sys, pandas as pd, numpy as np
OUT, SHEET, FM = sys.argv[1:4]
t = pd.read_csv(f'{OUT}/zarizeni_cz_stav_dle_activity.csv')
a = pd.read_excel(SHEET, sheet_name='Activity').dropna(subset=['Installation ID']).drop_duplicates('Installation ID')
m = pd.read_csv(FM, dtype={'ico': str}).dropna(subset=['ico']); m['k'] = m.ico.astype(float).astype(int)
own = {}
for r in m.itertuples():
    for i in str(r.installation_ids).split(';'):
        if i.strip(): own[int(i)] = (r.k, r.drzitel)
t['ico'] = t.id.map(lambda i: own.get(i, (None, None))[0]); t['drzitel'] = t.id.map(lambda i: own.get(i, (None, None))[1])
# doplnění IČO u zařízení bez držitele z listu Activity (přes číslo povolení)
import sys as _s
o = t[t.real == 'Ostatní odvětví'].copy()
print('zařízení v Ostatní odvětví:', len(o), '| bez držitele ve firmy_master:', int(o.ico.isna().sum()), o[o.ico.isna()].nazev.tolist())
o['firma'] = o.drzitel.fillna(o.nazev); o['klic'] = o.ico.fillna(-o.id).astype(int)
def agg(g):
    s = g.stav.value_counts()
    return pd.Series({'firma': g.firma.iloc[0], 'ico': g.ico.iloc[0] if pd.notna(g.ico.iloc[0]) else None, 'zarizeni_celkem': len(g), 'zavrena': int(s.get('zavřené', 0)), 'pokracujici': int(s.get('pokračující', 0)), 'nova': int(s.get('nové', 0)),
      'emise_2013_Mt': g.E2013.sum(), 'emise_2025_Mt': g.E2025.sum(), 'nazvy_zarizeni': '; '.join(g.nazev.astype(str).head(6)) + (' …' if len(g) > 6 else ''), 'kody_EUTL': ','.join(sorted(set(g.kod_EUTL.astype(str))))})
x = o.groupby('klic').apply(agg).reset_index(drop=True)
x['zmena_pct'] = np.where(x.emise_2013_Mt > 0, (x.emise_2025_Mt/x.emise_2013_Mt - 1)*100, np.nan)
x['stav_firmy'] = np.where(x.zavrena == x.zarizeni_celkem, 'všechna zařízení zavřená', np.where(x.zavrena > 0, 'část zařízení zavřená', np.where(x.pokracujici == 0, 'jen nová', 'všechna pokračují / nová')))
x = x.sort_values(['emise_2013_Mt', 'zarizeni_celkem'], ascending=False).reset_index(drop=True); x.insert(0, 'poradi', x.index + 1)
x.to_csv(f'{OUT}/firmy_ostatni_odvetvi.csv', index=False, encoding='utf-8-sig')
print(len(x), 'firem; emise 2013 %.2f Mt, 2025 %.2f Mt' % (x.emise_2013_Mt.sum(), x.emise_2025_Mt.sum())); print(x.stav_firmy.value_counts().to_dict())
print(x.head(15)[['firma', 'zarizeni_celkem', 'zavrena', 'pokracujici', 'emise_2013_Mt', 'emise_2025_Mt', 'stav_firmy']].round(3).to_string())
