# -*- coding: utf-8 -*-
"""Scénář: kategorizace zařízení v ČR podle listu Activity (Real Activity) místo kódů činnosti EUTL.
energetika = 'Výroba elektřiny a tepla'; vše ostatní = průmysl. Zařízení mimo list Activity: dle kódu EUTL (1/20 = energetika).
Spuštění: python3 -I 06_activity_scenar.py <dir s ets_staty_rozklad.py> <data/> <verified_emissions xlsx> <pilot50 xlsx s listem Activity>"""
import sys, os
SKR, OUT, XLSX, SHEET = sys.argv[1:5]
sys.argv = ['x', XLSX, '/tmp/ets_tmp_out']; sys.path.insert(0, SKR)
import pandas as pd, numpy as np, ets_staty_rozklad as S
df, filtr, raw = S.nacti_vse(XLSX); sl = S.nacti_sloucovani()
R = S.analyzuj_stat(df, 'CZ', 2025, sl, near_zero=0.05); L, E, cz = R['long'], R['E'], R['cz']
a = pd.read_excel(SHEET, sheet_name='Activity').dropna(subset=['Installation ID'])
# ID z listu Activity (CZ-0294) = začátek PERMIT_IDENTIFIER v EUTL (CZ-0294-05), ne INSTALLATION_IDENTIFIER
act = a.drop_duplicates('Installation ID').set_index('Installation ID')['Real Activity']
pk = cz.PERMIT_IDENTIFIER.astype(str).str[:7].reindex(E.index)
kod = cz.MAIN_ACTIVITY_TYPE_CODE.reindex(E.index)
ENERG = 'Výroba elektřiny a tepla'
real = pd.Series({i: act.get(pk[i], None) for i in E.index})
en_old = kod.isin([1, 20])
en_new = real.fillna('').eq(ENERG) | (real.isna() & en_old)
print('zařízení ČR:', len(E), '| v listu Activity:', int(real.notna().sum()), '| mimo list:', int(real.isna().sum()), '(z toho energetika dle kódu:', int((real.isna() & en_old).sum()), ')')
print('energetika stará/nová:', int(en_old.sum()), int(en_new.sum()), '| přesun do průmyslu:', int((en_old & ~en_new).sum()), '| přesun do energetiky:', int((~en_old & en_new).sum()))
lv = pd.DataFrame({'rok': E.columns, 'energetika_a_teplo_Mt': E[en_new].sum().values/1e6, 'prumysl_Mt': E[~en_new].sum().values/1e6})
lv.to_csv(f'{OUT}/g2_alt_activity_urovne.csv', index=False, encoding='utf-8-sig')
Lx = L.copy(); Lx['skupina'] = np.where(Lx.INSTALLATION_IDENTIFIER.map(en_new), 'energetika', 'prumysl')
Lx.groupby(['rok', 'skupina']).zmena.sum().div(1e6).unstack().to_csv(f'{OUT}/g2c_alt_activity_rocni_zmena_skupiny_Mt.csv', encoding='utf-8-sig')
Lx['nazev'] = Lx.INSTALLATION_IDENTIFIER.map(cz.INSTALLATION_NAME)
sk = Lx.reindex(Lx.zmena.abs().sort_values(ascending=False).index).head(15)[['rok', 'nazev', 'skupina', 'kat', 'zmena']]; sk['zmena_Mt'] = sk.zmena/1e6
sk.drop(columns='zmena').to_csv(f'{OUT}/g2b_alt_activity_nejvetsi_skoky.csv', index=False, encoding='utf-8-sig')
# přesunutá zařízení: největší
mv = pd.DataFrame({'nazev': cz.INSTALLATION_NAME.reindex(E.index), 'kod': kod, 'real': real, 'E2015': E[2015]/1e6, 'E2024': E[2024]/1e6, 'E2013': E[2013]/1e6})
mv[en_old & ~en_new].sort_values('E2013', ascending=False).head(15).to_csv(f'{OUT}/g2d_alt_activity_prechod_do_prumyslu.csv', encoding='utf-8-sig')
mv[~en_old & en_new].to_csv(f'{OUT}/g2e_alt_activity_prechod_do_energetiky.csv', encoding='utf-8-sig')
# sektory průmyslu
sek = pd.DataFrame({'sektor': real.where(~en_new, ENERG).fillna('(mimo list, kód EUTL)'), '2013': E[2013]/1e6, '2015': E[2015]/1e6, '2024': E[2024]/1e6}).groupby('sektor').sum().sort_values('2013', ascending=False)
sek.to_csv(f'{OUT}/g2f_alt_activity_sektory.csv', encoding='utf-8-sig'); print(sek.round(2).to_string())
print(lv.iloc[[0, 2, 11, 12]].round(2).to_string())
# podíl firem z G4 na poklesu průmyslu 2015 -> 2024 (stejný vzorek firem jako v g4_firmy_dekompozice_5let.csv)
fm = pd.read_csv(sys.argv[2] if False else f'{OUT}/../data/g4_firmy_dekompozice_5let.csv') if False else pd.read_csv(f'{OUT}/g4_firmy_dekompozice_5let.csv')
from pathlib import Path
REPO = str(Path(__file__).resolve().parents[2])
m = pd.read_csv(f'{REPO}/trzby_firem/firmy_master.csv', dtype={'ico': str}).dropna(subset=['ico']); m['k'] = m.ico.astype(int)
ids = lambda x: [int(i) for i in str(x).split(';') if i.strip()]
ii = sorted({i for k in fm.ico for i in ids(m[m.k == k].installation_ids.iloc[0]) if i in E.index})
d = lambda idx: (E.loc[idx, 2024].sum() - E.loc[idx, 2015].sum()) / 1e6
ip_new = [i for i in ii if not en_new[i]]; ip_old = [i for i in ii if not en_old[i]]
ind_new = E.index[~en_new]; ind_old = E.index[~en_old]
res = pd.DataFrame([
  dict(varianta='kódy EUTL (dosud)', zarizeni_firem_v_prumyslu=len(ip_old), pokles_firmy_prumysl_Mt=d(ip_old), pokles_prumysl_celkem_Mt=d(ind_old), podil_na_prumyslu_pct=100*d(ip_old)/d(ind_old)),
  dict(varianta='list Activity (nově)', zarizeni_firem_v_prumyslu=len(ip_new), pokles_firmy_prumysl_Mt=d(ip_new), pokles_prumysl_celkem_Mt=d(ind_new), podil_na_prumyslu_pct=100*d(ip_new)/d(ind_new))])
# varianta bez Liberty Ostrava (45193258) a TAMEH Czech (28615425): zařízení se vyřadí z celkového průmyslu
vyl = {i for k in (45193258, 28615425) for i in ids(m[m.k == k].installation_ids.iloc[0]) if i in E.index}
ind_x = [i for i in ind_new if i not in vyl]; ip_x = [i for i in ip_new if i not in vyl]
res.loc[len(res)] = dict(varianta='list Activity, bez Liberty Ostrava a TAMEH', zarizeni_firem_v_prumyslu=len(ip_x), pokles_firmy_prumysl_Mt=d(ip_x), pokles_prumysl_celkem_Mt=d(ind_x), podil_na_prumyslu_pct=100*d(ip_x)/d(ind_x))
print('vyřazená zařízení Liberty+TAMEH:', sorted(vyl), 'emise 2015 %.2f Mt' % (E.loc[sorted(vyl), 2015].sum()/1e6))
res['emise_2015_firmy_Mt'] = [E.loc[ip_old, 2015].sum()/1e6, E.loc[ip_new, 2015].sum()/1e6, E.loc[ip_x, 2015].sum()/1e6]
res['emise_2015_prumysl_Mt'] = [E.loc[ind_old, 2015].sum()/1e6, E.loc[ind_new, 2015].sum()/1e6, E.loc[ind_x, 2015].sum()/1e6]
res['podil_na_emisich_2015_pct'] = 100*res.emise_2015_firmy_Mt/res.emise_2015_prumysl_Mt
res.to_csv(f'{OUT}/g4b_alt_activity_podil.csv', index=False, encoding='utf-8-sig'); print(res.round(2).to_string())
# 38 firem: kolik jejich zařízení patří dle Activity k energetice
chk = [(k, [i for i in ids(m[m.k == k].installation_ids.iloc[0]) if i in E.index and en_new[i]]) for k in fm.ico]
print('firmy ze vzorku s „energetickými“ zařízeními dle Activity:', [(fm[fm.ico == k].firma.iloc[0], v) for k, v in chk if v])
