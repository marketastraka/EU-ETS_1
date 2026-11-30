# -*- coding: utf-8 -*-
"""Rozdělení „Ostatní odvětví“ na podsektory podle skutečné činnosti firmy (ruční zařazení dle veřejných zdrojů: weby firem, rejstříky).
Spuštění: python3 -I 11_ostatni_odvetvi_podsektory.py <data/>"""
import sys, pandas as pd
OUT = sys.argv[1]
S = {  # firma (přesný název v firmy_ostatni_odvetvi.csv) -> (podsektor, poznámka)
 'Hyundai Motor Manufacturing Czech s.r.o.': ('Automobilový a dopravní průmysl', 'automobilka'), 'ŠKODA AUTO a.s.': ('Automobilový a dopravní průmysl', 'automobilka (závod Kvasiny)'),
 'Iveco Czech Republic, a. s.': ('Automobilový a dopravní průmysl', 'autobusy'), 'Varroc Lighting Systems, s.r.o.': ('Automobilový a dopravní průmysl', 'automobilové osvětlení'),
 'Aircraft Industries, a.s.': ('Letecký a zbrojní průmysl', 'letadla (Kunovice)'), 'AERO Vodochody AEROSPACE a.s.': ('Letecký a zbrojní průmysl', 'letadla'),
 'Sellier & Bellot, a.s.': ('Letecký a zbrojní průmysl', 'munice'), 'Česká zbrojovka a.s.': ('Letecký a zbrojní průmysl', 'střelné zbraně'),
 'Trelleborg Wheel Systems Czech Republic a.s.': ('Pryž, pneumatiky a plasty', 'pneumatiky'), 'Nexen Tire Europe s.r.o.': ('Pryž, pneumatiky a plasty', 'pneumatiky'), 'Semperflex Optimit s.r.o': ('Pryž, pneumatiky a plasty', 'pryžové hadice'),
 'NET4GAS, s.r.o.': ('Přeprava a uskladnění plynu', 'kompresní stanice (tranzit plynu)'), 'SPP Storage, s.r.o.': ('Přeprava a uskladnění plynu', 'podzemní zásobník plynu'), 'Gas Storage CZ, s.r.o.': ('Přeprava a uskladnění plynu', 'podzemní zásobníky plynu'),
 'MND Energy Storage a.s.': ('Přeprava a uskladnění plynu', 'podzemní zásobník plynu'), 'Moravia Gas Storage a.s.': ('Přeprava a uskladnění plynu', 'podzemní zásobník plynu'),
 'ŠKO-ENERGO, s.r.o.': ('Teplo a energetické služby', 'teplárny pro Škoda Auto a okolí'), 'KOMTERM Morava, s.r.o.': ('Teplo a energetické služby', 'dodavatel tepla'), 'KOMTERM Čechy, s.r.o.': ('Teplo a energetické služby', 'dodavatel tepla'),
 'Veolia Průmyslové služby ČR, a.s.': ('Teplo a energetické služby', 'kotelny dolů a průmyslových areálů'), 'TON - ENERGO a.s': ('Teplo a energetické služby', 'teplárny skupiny TON (nábytek); ověřit'), 'ZVVZ ENERGO, s.r.o.': ('Teplo a energetické služby', 'teplárna Milevsko, dodávky energií ZVVZ'),
 'Amper Savings, a.s.': ('Teplo a energetické služby', 'EPC / energetické služby, zdroj tepla Gumotex Břeclav'),
 'OKK Koksovny, a.s.': ('Těžba, koksování a sanace', 'koksárna'), 'DIAMO, státní podnik': ('Těžba, koksování a sanace', 'sanace po těžbě uranu'),
 'AL INVEST Břidličná, a.s.': ('Kovy a strojírenství', 'hliník (válcované výrobky)'), 'Constellium Extrusions Děčín s.r.o.': ('Kovy a strojírenství', 'hliníkové profily'),
 'Liberty Engineering Products Ostrava a.s.': ('Kovy a strojírenství', 'strojírenská výroba'), 'ESAB CZ, s.r.o., člen koncernu': ('Kovy a strojírenství', 'svařovací technika'),
 'Seco Industries, s.r.o.': ('Kovy a strojírenství', 'strojírenství a slévárna (Jičín)'), 'Ammann Czech Republic a.s.': ('Kovy a strojírenství', 'stavební stroje (obalovací soupravy)'), 'PBS INDUSTRY, a.s.': ('Kovy a strojírenství', 'strojírenství (skupina PBS); ověřit'),
 'KRONOSPAN CR, spol s r.o.': ('Dřevo a nábytek', 'dřevotřískové desky'), 'Dřevozpracující družstvo': ('Dřevo a nábytek', 'dřevozpracování (Lukavec); ověřit'), 'Wotan Forest, a.s.': ('Dřevo a nábytek', 'dřevozpracování / lesnictví'),
 'Toray Textiles Central Europe s.r.o.': ('Textil', 'textilní výroba'), 'Tylex Letovice, akciová společnost': ('Textil', 'textilní výroba'), 'PLEAS a.s.': ('Textil', 'pleteniny, spodní prádlo'),
 'Pražská obalovna Herink, s.r.o.': ('Stavebnictví (obalovny)', 'asfaltové směsi'), 'PORR a.s.': ('Stavebnictví (obalovny)', 'stavebnictví, obalovna'),
 'ASAVET a.s.': ('Odpady a ostatní', 'zpracování živočišných odpadů'), 'GZ Media, a.s.': ('Odpady a ostatní', 'výroba nosičů (lisovna gramofonových desek)'),
}
x = pd.read_csv(f'{OUT}/firmy_ostatni_odvetvi.csv', dtype={'ico': str}); miss = [f for f in x.firma if f not in S]; print('nezařazeno:', miss)
x['podsektor'] = x.firma.map(lambda f: S[f][0]); x['cinnost'] = x.firma.map(lambda f: S[f][1])
x.to_csv(f'{OUT}/firmy_ostatni_odvetvi.csv', index=False, encoding='utf-8-sig')
t = pd.read_csv(f'{OUT}/zarizeni_cz_stav_dle_activity.csv'); o = t[t.real == 'Ostatní odvětví'].copy()
fi = pd.read_csv(f'{OUT}/firmy_ostatni_odvetvi.csv'); m = pd.read_csv(str(__import__('pathlib').Path(__file__).resolve().parents[2] / 'trzby_firem' / 'firmy_master.csv'), dtype={'ico': str}).dropna(subset=['ico']); m['k'] = m.ico.astype(float).astype(int)
own = {}
for r in m.itertuples():
    for i in str(r.installation_ids).split(';'):
        if i.strip(): own[int(i)] = r.drzitel
o['firma'] = o.id.map(lambda i: own.get(i)); o['podsektor'] = o.firma.map(lambda f: S[f][0])
pv = o.pivot_table(index='podsektor', columns='stav', values='id', aggfunc='count', fill_value=0)
for c in ['zavřené', 'pokračující', 'nové']:
    if c not in pv: pv[c] = 0
pv['celkem'] = pv[['zavřené', 'pokračující', 'nové']].sum(axis=1); pv['podil_zavrenych_pct'] = 100*pv['zavřené']/pv.celkem
pv['firem'] = fi.groupby('podsektor').size(); g = o.groupby('podsektor').agg(E2013_Mt=('E2013', 'sum'), E2025_Mt=('E2025', 'sum')); pv = pv.join(g)
pv['zmena_pct'] = (pv.E2025_Mt/pv.E2013_Mt - 1)*100; pv = pv.sort_values('celkem', ascending=False); pv.to_csv(f'{OUT}/ostatni_odvetvi_podsektory_prehled.csv', encoding='utf-8-sig')
o.to_csv(f'{OUT}/zarizeni_ostatni_odvetvi_podsektory.csv', index=False, encoding='utf-8-sig'); print(pv.round(2).to_string()); print(pv.celkem.sum())
