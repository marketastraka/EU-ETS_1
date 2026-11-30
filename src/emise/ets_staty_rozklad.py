# -*- coding: utf-8 -*-
"""
EU ETS1: rozklad poklesu ověřených emisí stacionárních zařízení po členských státech.

Zobecnění skriptu ets_cz_rozklad.py (původní soubory se nepřepisují). Metodika kategorií
(zavřená / nová / pokračující / mimo rozsah) je stejná jako u ČR, parametrizovaná.

Spuštění:
    python ets_staty_rozklad.py [cesta_k_xlsx] [vystupni_slozka]
Proměnné prostředí (volitelné): ETS_XLSX, ETS_OUT, ETS_SLOUCENI (CSV s potvrzenými sloučeními).

Výstup (vystupni_slozka):
    ets_souhrn_staty.csv, ets_kandidati_slouceni.csv, ets_validace_*.csv,
    ets_graf_staty_pct.png/.svg, ets_graf_staty_Mt.png/.svg, ets_graf_vlajky.png/.svg,
    <KOD>/ets_<kod>_rozklad_podklady.csv, ets_<kod>_zarizeni_klasifikace.csv, ets_<kod>_top10_zavrena.csv

ROZHODNUTÍ A PŘEDPOKLADY (zaznamenáno při práci)
1) Klíč zařízení = (REGISTRY_CODE, INSTALLATION_IDENTIFIER). ID je unikátní jen uvnitř registru
   státu, napříč státy se opakuje (ověřeno: 7 876 duplicit přes celý soubor, 0 uvnitř státu).
2) Stacionární = ACCOUNT_TYPE začíná "OPERATOR" a kód činnosti není 10/50/60.
3) Poslední rok státu = poslední rok, kdy stát vykazuje nenulové emise. U GB to vychází 2020
   (po brexitu v souboru nulové/prázdné hodnoty) – GB se proto nesrovnává s ostatními (jiné období).
4) Výchozí práh „téměř nula“ NEAR_ZERO = 5 %: zařízení s 0 < E_t < 5 % E_{t-1} se klasifikuje jako zavřené
   a do složky „zavřená“ jde celá změna dE (aby součet sedl). U reprodukce ČR se používá 0 %.
5) Hrubý pokles = součet těch kategoriových součtů (2014→poslední rok), které jsou záporné
   (zavřená, pokračující, mimo rozsah, případně nejasné). Podíly a vlajky se počítají z něj.
   Pozor: „pokračující“ je čisté saldo zařízení (poklesy minus nárůsty).
6) Ruční přeřazení zařízení (Liberty Ostrava, Sokolovská uhelná u ČR) je ve výchozím stavu VYPNUTÉ,
   aby byly státy srovnatelné. Zapíná se jen přes RUCNE_ZAVRENO.
7) Sloučení zařízení se NEPROVÁDÍ automaticky. Skript vypíše kandidáty (ets_kandidati_slouceni.csv);
   potvrzené páry se dodají CSV (sloupce: registry, src, dst, nazev) přes ETS_SLOUCENI. Výjimka: CZ 424->121
   (Ledvice 4), potvrzeno už dříve.
"""
import os
import re
import sys
import numpy as np
import pandas as pd
from difflib import SequenceMatcher
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path

# ----------------------------------------------------------------- parametry
XLSX = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("ETS_XLSX", str(Path(__file__).resolve().parents[2] / "data" / "raw" / "verified_emissions_2025_en.xlsx"))
OUT = Path(sys.argv[2] if len(sys.argv) > 2 else os.environ.get("ETS_OUT", "ets_staty_vystup"))
SLOUCENI_CSV = os.environ.get("ETS_SLOUCENI", "")
VYRADIT_KODY = [int(x) for x in os.environ.get("ETS_VYRADIT_KODY", "").split(",") if x.strip()]   # např. "20" nebo "1,20"
if os.environ.get("ETS_BEZ_ENERGETIKY", "") == "1":
    VYRADIT_KODY = [1, 20]
BEZ_ENERGETIKY = bool(VYRADIT_KODY)
KODY_TXT = ", ".join(map(str, VYRADIT_KODY))

BASE = 2013
LAST_DEFAULT = 2025
NEAR_ZERO = 0.05                    # práh „téměř nula“ (podíl z E_{t-1})
NEAR_ZERO_VAR = [0.0, 0.02, 0.05, 0.10]
THR_ALOKACE = 0.15
CATS = ["zavrena", "nova", "pokracujici", "nejasne", "mimo_rozsah"]

# prahy vlajek
F_ZAVRENO = 0.50                    # podíl zavřených na hrubém poklesu
F_POKLES = 0.50                     # celkový pokles 2013 -> poslední rok
F_NOVA = 0.10                       # nová zařízení kompenzují > 10 % hrubého poklesu
F_KONC = 0.30                       # jedno zařízení > 30 % zavřených emisí
F_MIMO = 0.05                       # mimo rozsah > 5 % poklesu
F_NEHLASENO = 0.05                  # nehlášeno v posledním roce > 5 % emisí předchozího roku
# detekce kandidátů na sloučení
K_MIN_T = 10_000                    # zavřené zařízení s E_{t-1} aspoň 10 kt
K_MAX_DRZITEL = 8                   # držitel s víc než 8 zařízeními ve státě = zástupný text, ignoruje se
K_PODOBNOST = 0.88                  # podobnost názvů (difflib) jako druhé kritérium vedle shodného držitele
K_POMER = (0.3, 3.0)
K_POMER_NAZEV = (0.5, 2.0)          # užší pásmo, pokud se páruje jen podle názvu                # nárůst cílového zařízení / E_{t-1} zdroje

SLOUCENI_DEFAULT = [("CZ", 424, 121, "ČEZ - Elektrárna Ledvice (včetně Ledvic 4)")]
RUCNE_ZAVRENO = {}                  # např. {"CZ": {73, 410, 117}}; výchozí vypnuto

SEKTOR = {
    1: "Energetika a teplo", 20: "Energetika a teplo", 2: "Rafinerie", 21: "Rafinerie", 3: "Koks", 22: "Koks",
    4: "Železo a ocel", 5: "Železo a ocel", 23: "Železo a ocel", 24: "Železo a ocel", 25: "Železo a ocel",
    6: "Cement a vápno", 29: "Cement a vápno", 30: "Cement a vápno", 7: "Sklo", 31: "Sklo",
    8: "Keramika", 32: "Keramika", 9: "Papír a celulóza", 35: "Papír a celulóza", 36: "Papír a celulóza",
    26: "Neželezné kovy", 27: "Neželezné kovy", 28: "Neželezné kovy",
    33: "Minerální vlna a sádra", 34: "Minerální vlna a sádra",
    37: "Chemie", 38: "Chemie", 39: "Chemie", 40: "Chemie", 41: "Chemie", 42: "Chemie", 43: "Chemie", 44: "Chemie",
    45: "Ostatní (CCS)", 46: "Ostatní (CCS)", 47: "Ostatní (CCS)", 99: "Jiné (opt-in)",
}
COL = {"zavrena": "#D55E00", "nova": "#009E73", "pokracujici": "#0072B2", "nejasne": "#8C8C8C", "mimo_rozsah": "#8C8C8C"}
INK, INK2, GRID = "#1f1f1f", "#52514e", "#e5e4e0"
matplotlib.rcParams.update({"font.family": "DejaVu Sans", "svg.fonttype": "none"})
cz_ = lambda x, n=2: f"{x:.{n}f}".replace(".", ",")


# ---------------------------------------------------------------- načtení
def nacti_vse(xlsx):
    """Načte list data, vyfiltruje stacionární zařízení; vrací (df, přehled filtru)."""
    raw = pd.read_excel(xlsx, sheet_name="data", header=2)
    n0 = len(raw)
    acc = raw["ACCOUNT_TYPE"].astype(str).str.upper()
    kod = raw["MAIN_ACTIVITY_TYPE_CODE"]
    stac = acc.str.startswith("OPERATOR") & ~kod.isin([10, 50, 60])
    filtr = pd.DataFrame({
        "krok": ["řádků v souboru", "vyřazeno: ne-OPERATOR účet (letectví/námořní)", "vyřazeno: kód činnosti 10/50/60 u OPERATOR účtů", "stacionární zařízení"],
        "pocet": [n0, int((~acc.str.startswith("OPERATOR")).sum()), int((acc.str.startswith("OPERATOR") & kod.isin([10, 50, 60])).sum()), int(stac.sum())]})
    df = raw[stac].copy()
    # ruční vyřazení konkrétních zařízení, např. ETS_VYRADIT_ID="BG:95" (uhelná elektrárna vedená pod kódem 99)
    for tok in [t for t in os.environ.get("ETS_VYRADIT_ID", "").split(",") if t.strip()]:
        reg, iid = tok.split(":")
        n_pred = len(df)
        df = df[~((df["REGISTRY_CODE"] == reg) & (df["INSTALLATION_IDENTIFIER"] == int(iid)))]
        assert len(df) == n_pred - 1, f"Zařízení {tok} nenalezeno"
        print("Ručně vyřazeno zařízení", tok)
    assert not df.duplicated(["REGISTRY_CODE", "INSTALLATION_IDENTIFIER"]).any(), "Duplicitní klíč (stát, ID)"
    assert df["INSTALLATION_IDENTIFIER"].notna().all()
    ch = [c for c in df.columns if c.startswith("CH_")]
    if not df[ch].isna().all().all():
        print("POZOR: CH_* sloupce u stacionárních zařízení nejsou prázdné")
    return df, filtr, raw


def nacti_sloucovani():
    s = [tuple(x) for x in SLOUCENI_DEFAULT]
    if SLOUCENI_CSV and Path(SLOUCENI_CSV).exists():
        t = pd.read_csv(SLOUCENI_CSV)
        s += [(r.registry, int(r.src), int(r.dst), str(r.get("nazev", ""))) for _, r in t.iterrows()]
    return s


def priprav_stat(df, kod, years, sloucit):
    """Pro jeden stát: indexované zařízení, slučování (součet emisí a přídělů), matice E, A, EXCL."""
    cz = df[df["REGISTRY_CODE"] == kod].copy().set_index("INSTALLATION_IDENTIFIER", drop=False)
    cols = [c for c in cz.columns if re.match(r"^(VERIFIED_EMISSIONS|ALLOCATION\w*)_\d{4}$", str(c))]
    for reg, src, dst, nazev in sloucit:
        if reg != kod:
            continue
        if BEZ_ENERGETIKY and not (src in cz.index and dst in cz.index):
            continue
        assert src in cz.index and dst in cz.index, f"Sloučená zařízení {reg} {src}->{dst} nejsou v datech"
        cz.loc[dst, cols] = cz.loc[[src, dst], cols].apply(pd.to_numeric, errors="coerce").sum(min_count=1)
        if nazev:
            cz.loc[dst, "INSTALLATION_NAME"] = nazev
        cz = cz.drop(index=src)
    raw = pd.DataFrame({y: cz[f"VERIFIED_EMISSIONS_{y}"] for y in years})
    EXCL = raw.apply(lambda s: s.astype(str).str.strip().str.lower() == "excluded")
    E = raw.apply(pd.to_numeric, errors="coerce")
    A = pd.DataFrame({y: pd.to_numeric(cz[f"ALLOCATION_{y}"], errors="coerce") for y in years})
    return cz, E, A, EXCL


# ---------------------------------------------------------------- rozklad
def rozklad(E, A, EXCL, cz, years, thr=THR_ALOKACE, mode="vse", near_zero=0.0, rucne=()):
    """
    mode 'vse'     = zavřeno: E_{t-1}>0 a E_t==0/chybí (kromě Excluded), plus „téměř nula“ (0<E_t<near_zero*E_{t-1})
         'alokace' = přísné kritérium přes pokles přídělu (> thr), zbytek „nejasné“
         'posledni'= t-1 je poslední rok s E>0; 'closure' = 'posledni' a ACCOUNT_CLOSURE != OPEN
    Vrací (agg po letech, long po zařízeních a letech). Součet složek = změna celkových emisí (assert).
    """
    E0, A0 = E.fillna(0.0), A.fillna(0.0)
    pos = E0 > 0
    ever_before = pos.cumsum(axis=1).shift(1, axis=1).fillna(0) > 0
    last_pos = (pos * np.array(years)).max(axis=1).where(pos.any(axis=1))
    closure_set = cz["ACCOUNT_CLOSURE"].astype(str).str.upper().ne("OPEN").reindex(E.index)
    rows = []
    for t in years[1:]:
        p = t - 1
        d = E0[t] - E0[p]
        stopped = (E0[p] > 0) & (E0[t] == 0)
        excl = stopped & EXCL[t]
        if mode == "vse":
            closed = (stopped & ~excl) | ((E0[p] > 0) & (E0[t] > 0) & (E0[t] < near_zero * E0[p]))
        elif mode == "alokace":
            drop = (A0[p] > 0) & ((A0[p] - A0[t]) / A0[p].replace(0, np.nan) > thr)
            closed = stopped & ~excl & drop
        elif mode == "posledni":
            closed = stopped & ~excl & (last_pos == p)
        else:
            closed = stopped & ~excl & (last_pos == p) & closure_set
        unclear = stopped & ~excl & ~closed
        new = (E0[t] > 0) & ~ever_before[t]
        cat = pd.Series("pokracujici", index=E.index)
        cat[new] = "nova"; cat[closed] = "zavrena"; cat[unclear] = "nejasne"; cat[excl] = "mimo_rozsah"
        if len(rucne):
            r = pd.Series(E.index.isin(list(rucne)), index=E.index) & ~excl & ~new
            cat[r] = "zavrena"
        rows.append(pd.DataFrame({"rok": t, "kat": cat, "zmena": d, "E_prev": E0[p], "E_t": E0[t]}))
    long = pd.concat(rows).reset_index().rename(columns={"index": "INSTALLATION_IDENTIFIER"})
    agg = long.pivot_table(index="rok", columns="kat", values="zmena", aggfunc="sum", fill_value=0.0)
    for k in CATS:
        if k not in agg:
            agg[k] = 0.0
    agg = agg[CATS]
    agg["celkem_zmena"] = E0.sum().diff().reindex(agg.index)
    agg["emise_celkem"] = E0.sum().reindex(agg.index)
    agg["n_zavrena"] = long[long.kat == "zavrena"].groupby("rok").size().reindex(agg.index).fillna(0).astype(int)
    agg["n_nejasne"] = long[long.kat == "nejasne"].groupby("rok").size().reindex(agg.index).fillna(0).astype(int)
    assert np.allclose(agg[CATS].sum(axis=1), agg["celkem_zmena"], atol=1e-6), "Složky nesedí na celkovou změnu!"
    return agg, long


def kumulativne(agg):
    k = agg[CATS].cumsum()
    k["celkem"] = k.sum(axis=1)
    assert np.allclose(k["celkem"], agg["emise_celkem"] - (agg["emise_celkem"].iloc[0] - agg["celkem_zmena"].iloc[0]), atol=1e-6)
    return k


def hruby_pokles(c):
    """c = součty kategorií za celé období. Hrubý pokles = součet záporných složek (kladné číslo)."""
    return -float(c[[k for k in CATS if c[k] < 0]].sum())


def citlivost(E, A, EXCL, cz, years, rucne=()):
    var = [("X=0 % (jen emise 0/chybí)", dict(mode="vse", near_zero=0.0)),
           ("X=2 %", dict(mode="vse", near_zero=0.02)),
           (f"X={int(NEAR_ZERO*100)} % (výchozí)", dict(mode="vse", near_zero=NEAR_ZERO)),
           ("X=10 %", dict(mode="vse", near_zero=0.10)),
           ("přídělem: pokles > 15 %", dict(mode="alokace")),
           ("poslední rok s E>0", dict(mode="posledni")),
           ("poslední rok s E>0 a účet uzavřen", dict(mode="closure"))]
    out = []
    for nm, kw in var:
        a, _ = rozklad(E, A, EXCL, cz, years, rucne=rucne, **kw)
        c = a[CATS].sum()
        h = hruby_pokles(c)
        r = {"varianta": nm, "pokles_celkem_Mt": -c.sum() / 1e6, "hruby_pokles_Mt": h / 1e6}
        r.update({f"{k}_Mt": c[k] / 1e6 for k in CATS})
        r["podil_zavrena_%"] = 100 * -c["zavrena"] / h if h > 0 else np.nan
        out.append(r)
    return pd.DataFrame(out).round(2)


# ---------------------------------------------------------------- top10, kandidáti, klasifikace
def top_zavrena(long, cz, n=10):
    z = long[long.kat == "zavrena"].copy()
    z = z.join(cz[["INSTALLATION_NAME", "IDENTIFIER_IN_REG", "MAIN_ACTIVITY_TYPE_CODE", "ACCOUNT_CLOSURE"]], on="INSTALLATION_IDENTIFIER")
    z["sektor"] = z["MAIN_ACTIVITY_TYPE_CODE"].map(SEKTOR).fillna("neznámý kód " + z["MAIN_ACTIVITY_TYPE_CODE"].astype(str))
    nova = long[long.kat == "nova"].join(cz[["IDENTIFIER_IN_REG"]], on="INSTALLATION_IDENTIFIER")
    poz = []
    for r in z.itertuples():
        p = []
        if pd.notna(r.IDENTIFIER_IN_REG) and len(nova[(nova.IDENTIFIER_IN_REG == r.IDENTIFIER_IN_REG) & nova.rok.between(r.rok - 1, r.rok + 1)]):
            p.append("stejný držitel má v okolních letech nové zařízení – možné přečíslování/převod")
        if str(r.ACCOUNT_CLOSURE).upper() == "OPEN":
            p.append("účet je stále OPEN – možná jen odstávka")
        if r.E_t > 0:
            p.append("zbytkové emise (práh „téměř nula“)")
        poz.append("; ".join(p))
    z["poznamka"] = poz
    z = z.sort_values("E_prev", ascending=False).head(n)
    return pd.DataFrame({
        "název": z.INSTALLATION_NAME.values, "držitel": z.IDENTIFIER_IN_REG.values, "sektor": z.sektor.values,
        "emise v posledním roce provozu [t]": z.E_prev.round(0).values,
        "poslední rok provozu": (z.rok - 1).values, "rok zavření (první rok bez emisí)": z.rok.values,
        "ACCOUNT_CLOSURE": z.ACCOUNT_CLOSURE.values, "poznámka": z.poznamka.values})


def kandidati_slouceni(kod, long, cz, E, years):
    """Zavřené zařízení + zařízení téhož státu s nárůstem emisí v t-1..t+1 srovnatelného objemu a buď STEJNÝM držitelem
    (IDENTIFIER_IN_REG), nebo podobným názvem. Nepřeřazuje se, jen se vypíše."""
    E0 = E.fillna(0.0)
    dE = E0.diff(axis=1)
    cls = long.set_index(["INSTALLATION_IDENTIFIER", "rok"])["kat"]
    z = long[(long.kat == "zavrena") & (long.E_prev >= K_MIN_T)]
    holder = cz["IDENTIFIER_IN_REG"].copy()
    # IDENTIFIER_IN_REG bývá zástupný text ("Operator Account", u IT/RO/GB/IE stovky zařízení) -> pro párování nepoužitelný
    cnt = holder.map(holder.value_counts())
    holder[(holder.astype(str).str.strip().str.lower() == "operator account") | (cnt > K_MAX_DRZITEL)] = np.nan
    out = []
    nm = cz["INSTALLATION_NAME"].astype(str).str.lower().str.replace(r"[^\w]+", " ", regex=True).str.strip()
    for r in z.itertuples():
        i = r.INSTALLATION_IDENTIFIER
        h = holder.get(i)
        ys = [y for y in (r.rok - 1, r.rok, r.rok + 1) if y in dE.columns and y > years[0]]
        if not ys:
            continue
        G = dE.loc[:, ys].drop(index=i)
        yy_best = G.idxmax(axis=1); g_best = G.max(axis=1)
        ok = (g_best / r.E_prev >= K_POMER[0]) & (g_best / r.E_prev <= K_POMER[1])
        for j in G.index[ok]:
            stejny_drz = pd.notna(h) and holder.get(j) == h
            sim = SequenceMatcher(None, nm[i], nm[j]).ratio()
            if not (stejny_drz or (sim >= K_PODOBNOST and K_POMER_NAZEV[0] <= g_best[j] / r.E_prev <= K_POMER_NAZEV[1])):
                continue
            yy, g = yy_best[j], g_best[j]
            out.append(dict(stat=kod, zdroj_id=i, zdroj_nazev=cz.loc[i, "INSTALLATION_NAME"], rok_zavreni=r.rok, zdroj_E_prev_t=round(r.E_prev),
                            drzitel=cz.loc[i, "IDENTIFIER_IN_REG"], cil_id=j, cil_nazev=cz.loc[j, "INSTALLATION_NAME"], rok_narustu=yy, narust_t=round(g),
                            pomer_narust_ku_zdroji=round(g / r.E_prev, 2), cil_kategorie_v_roce_narustu=cls.get((j, yy), ""),
                            cil_emise_posledni_rok_t=round(E0.loc[j, years[-1]]),
                            shoda=("držitel+název" if stejny_drz and sim >= K_PODOBNOST else "držitel" if stejny_drz else "název"),
                            podobnost_nazvu=round(sim, 2)))
    return pd.DataFrame(out)


def klasifikace(long, cz, years):
    w = long.pivot(index="INSTALLATION_IDENTIFIER", columns="rok", values="kat")
    w.insert(0, "kód činnosti", cz["MAIN_ACTIVITY_TYPE_CODE"].reindex(w.index))
    w.insert(0, "název", cz["INSTALLATION_NAME"].reindex(w.index))
    return w.reset_index()


# ---------------------------------------------------------------- analýza jednoho státu
def analyzuj_stat(df, kod, last, sloucit, near_zero=NEAR_ZERO, base=BASE, rucne=()):
    years = list(range(base, last + 1))
    cz, E, A, EXCL = priprav_stat(df, kod, years, sloucit)
    agg, long = rozklad(E, A, EXCL, cz, years, mode="vse", near_zero=near_zero, rucne=rucne)
    return dict(kod=kod, years=years, cz=cz, E=E, A=A, EXCL=EXCL, agg=agg, long=long, k=kumulativne(agg))


def souhrn_radek(R, with_flags=True):
    agg, long, E, cz, years = R["agg"], R["long"], R["E"], R["cz"], R["years"]
    c = agg[CATS].sum()
    e0 = agg["emise_celkem"].iloc[0] - agg["celkem_zmena"].iloc[0]
    e1 = agg["emise_celkem"].iloc[-1]
    h = hruby_pokles(c)
    pokles = e0 - e1
    zav = long[long.kat == "zavrena"]
    zt = zav.assign(c=-zav.zmena).groupby("INSTALLATION_IDENTIFIER")["c"].sum().sort_values(ascending=False)
    top_id = zt.index[0] if len(zt) else None
    top_sh = zt.iloc[0] / zt.sum() if len(zt) and zt.sum() > 0 else np.nan
    nova_ids = long[long.kat == "nova"]["INSTALLATION_IDENTIFIER"].unique()
    nova_e_last = E.loc[nova_ids, years[-1]].fillna(0).sum() if len(nova_ids) else 0.0
    # nehlášeno v posledním roce: E_{last-1}>0, E_last prázdné (ne 0, ne Excluded)
    p, t = years[-2], years[-1]
    nehl = (E[p].fillna(0) > 0) & E[t].isna() & ~R["EXCL"][t]
    nehl_t = E.loc[nehl, p].sum()
    r = {"stat": R["kod"], "posledni_rok": years[-1], "n_zarizeni": len(cz),
         "emise_2013_Mt": e0 / 1e6, "emise_posledni_Mt": e1 / 1e6, "pokles_Mt": pokles / 1e6, "pokles_pct": 100 * pokles / e0 if e0 else np.nan,
         "zavrena_Mt": c["zavrena"] / 1e6, "nova_Mt": c["nova"] / 1e6, "pokracujici_Mt": c["pokracujici"] / 1e6,
         "mimo_rozsah_Mt": c["mimo_rozsah"] / 1e6, "nejasne_Mt": c["nejasne"] / 1e6, "hruby_pokles_Mt": h / 1e6,
         "podil_zavrena_%": 100 * -c["zavrena"] / h if h else np.nan, "podil_pokracujici_%": 100 * -c["pokracujici"] / h if h else np.nan,
         "zavrena_k_cistemu_poklesu_%": 100 * -c["zavrena"] / pokles if pokles > 0 else np.nan,
         "podil_mimo_rozsah_%": 100 * -c["mimo_rozsah"] / h if h else np.nan, "podil_nova_%_hrubeho_poklesu": 100 * c["nova"] / h if h else np.nan,
         "n_zavrenych_zarizeni": zav["INSTALLATION_IDENTIFIER"].nunique(), "n_novych_zarizeni": len(nova_ids),
         "nova_emise_posledni_Mt": nova_e_last / 1e6, "nova_podil_emisi_posledni_%": 100 * nova_e_last / e1 if e1 else np.nan,
         "top_zavrene_zarizeni": cz.loc[top_id, "INSTALLATION_NAME"] if top_id is not None else "",
         "top_zavrene_podil_%": 100 * top_sh if pd.notna(top_sh) else np.nan,
         "nehlaseno_posledni_rok_n": int(nehl.sum()), "nehlaseno_posledni_rok_Mt": nehl_t / 1e6,
         "nehlaseno_podil_emisi_predchoziho_roku_%": 100 * nehl_t / E[p].fillna(0).sum() if E[p].fillna(0).sum() else np.nan}
    if with_flags:
        f = {"V_uzavirani_>50%": r["podil_zavrena_%"] > 100 * F_ZAVRENO,
             "V_pokles_>50%": r["pokles_pct"] > 100 * F_POKLES,
             "V_nova_>10%": (c["nova"] / h > F_NOVA) if h else False,
             "V_koncentrace_>30%": (top_sh > F_KONC) if pd.notna(top_sh) else False,
             "V_mimo_rozsah_>5%": (r["podil_mimo_rozsah_%"] > 100 * F_MIMO) if pd.notna(r["podil_mimo_rozsah_%"]) else False,
             "V_nehlaseno_posledni_rok": r["nehlaseno_podil_emisi_predchoziho_roku_%"] > 100 * F_NEHLASENO}
        r.update({k: bool(v) for k, v in f.items()})
    return r


def typ_poklesu(r):
    z, p = r["podil_zavrena_%"], r["podil_pokracujici_%"]
    if pd.isna(z):
        return "bez poklesu"
    if z > 100 * F_ZAVRENO:
        return "uzavírání"
    if z < 25 and p >= 60:
        return "skutečný pokles (pokračující)"
    return "kompozice obojího"


# ---------------------------------------------------------------- grafy
def graf_staty(S, soubor, pct=True, jen_vlajky=False):
    d = S.copy()
    if jen_vlajky:
        d = d[d["vlajka_any"]]
    if pct:
        for k in ["zavrena", "nova", "pokracujici", "mimo_rozsah", "nejasne"]:
            d[f"g_{k}"] = 100 * d[f"{k}_Mt"] / d["emise_2013_Mt"]
        d["celk"] = -d["pokles_pct"]; unit = "% emisí roku 2013"
    else:
        for k in ["zavrena", "nova", "pokracujici", "mimo_rozsah", "nejasne"]:
            d[f"g_{k}"] = d[f"{k}_Mt"]
        d["celk"] = -d["pokles_Mt"]; unit = "Mt CO₂e"
    d["g_mimo"] = d["g_mimo_rozsah"] + d["g_nejasne"]
    d = d.sort_values("celk", ascending=True)  # nejzápornější (největší pokles) první = nahoře
    n = len(d)
    H = 0.30 * n + 3.6
    fig, ax = plt.subplots(figsize=(11.5, H), dpi=100)
    fig.subplots_adjust(left=0.17, right=0.95, top=1 - 0.9 / H, bottom=1.9 / H)
    y = np.arange(n)[::-1]
    pos_b = np.zeros(n); neg_b = np.zeros(n)
    for key, lab, col in [("pokracujici", "Pokračující zařízení (skutečné snižování)", COL["pokracujici"]),
                          ("zavrena", "Zavřená zařízení", COL["zavrena"]), ("mimo", "Mimo rozsah ETS", "#9a9a9a"),
                          ("nova", "Nová zařízení", COL["nova"])]:
        v = d[f"g_{key}"].values
        base_ = np.where(v >= 0, pos_b, neg_b)
        ax.barh(y, v, left=base_, color=col, height=0.72, label=lab, edgecolor="white", linewidth=0.6, zorder=3)
        pos_b += np.where(v >= 0, v, 0); neg_b += np.where(v < 0, v, 0)
    ax.plot(d["celk"].values, y, ls="none", marker="D", ms=5, color=INK, mfc="white", mew=1.3, zorder=5, label="Čistá změna")
    lab = [f"{r.stat}" + (f"  ({r.posledni_rok})" if r.posledni_rok != LAST_DEFAULT else "")
           for r in d.itertuples()]
    ax.set_yticks(y); ax.set_yticklabels(lab, fontsize=10)
    ax.axvline(0, color=INK2, lw=1)
    ax.grid(axis="x", color=GRID, lw=0.8); ax.set_axisbelow(True)
    for s_ in ("top", "right", "left"):
        ax.spines[s_].set_visible(False)
    ax.tick_params(colors=INK2, length=0, labelsize=10)
    ax.set_xlabel(f"Kumulativní změna 2013 → poslední rok, {unit}", color=INK2)
    ax.legend(loc="upper center", bbox_to_anchor=(0.45, -0.07 * 12 / H * 1.0), frameon=False, fontsize=9, labelcolor=INK2, ncol=3)
    ttl = "Z čeho se skládá pokles emisí v EU ETS1 po státech" + (f" (bez činnosti {KODY_TXT})" if BEZ_ENERGETIKY else "") + (" – státy s vlajkou" if jen_vlajky else "")
    fig.text(0.02, 0.975, ttl, fontsize=16.5, fontweight="bold", color=INK, va="top")
    fig.text(0.02, 0.012, "Zdroj: EU ETS / EUTL, verified emissions 2025 (extrakce 1. 4. 2026), vlastní výpočet. Stacionární zařízení; rok 2025 je předběžný.\n"
             "Zavřená = emise na 0/chybí nebo < 5 % předchozího roku." + (f" Vyřazena činnost {KODY_TXT} (spalování paliv)." if BEZ_ENERGETIKY else "") + " U států s uvedeným rokem jiné období.",
             fontsize=8.4, color=INK2, va="bottom", linespacing=1.5)
    for ext, kw in (("png", dict(dpi=250)), ("svg", {})):
        fig.savefig(str(soubor) + "." + ext, facecolor="white", **kw)
    plt.close(fig)


# ---------------------------------------------------------------- main
def main():
    OUT.mkdir(parents=True, exist_ok=True)
    df, filtr, raw = nacti_vse(XLSX)
    if BEZ_ENERGETIKY:
        n_pred = len(df)
        df = df[~df["MAIN_ACTIVITY_TYPE_CODE"].isin(VYRADIT_KODY)].copy()
        print(f"Vyřazeno {n_pred - len(df)} zařízení (kódy činnosti {KODY_TXT}), zbývá {len(df)}")
    sloucit = nacti_sloucovani()
    staty = sorted(df["REGISTRY_CODE"].unique())
    print("Státy v datech:", staty)
    filtr.to_csv(OUT / "ets_validace_filtr.csv", index=False, encoding="utf-8-sig")
    neznam = sorted(set(df.MAIN_ACTIVITY_TYPE_CODE) - set(SEKTOR))
    print("Kódy činností bez mapování na sektor:", neznam or "žádné")

    souhrn, cit_all, kand, val_poc, val_soucty = [], [], [], [], []
    excl_hist = {}
    for kod in staty:
        d = df[df.REGISTRY_CODE == kod]
        tot = {y: pd.to_numeric(d[f"VERIFIED_EMISSIONS_{y}"], errors="coerce").fillna(0).sum() for y in range(BASE, LAST_DEFAULT + 1)}
        nz = [y for y, v in tot.items() if v > 0]
        if not nz:
            print(f"{kod}: žádné nenulové emise 2013–2025, přeskočeno ({len(d)} zařízení)")
            souhrn.append({"stat": kod, "poznamka": "bez nenulových emisí 2013–2025 – přeskočeno", "n_zarizeni": len(d)})
            continue
        last = max(nz)
        R = analyzuj_stat(df, kod, last, sloucit, rucne=RUCNE_ZAVRENO.get(kod, ()))
        r = souhrn_radek(R)
        # citlivost na předběžný poslední rok: stejný rozklad s posledním rokem o 1 menším
        R1 = analyzuj_stat(df, kod, last - 1, sloucit, rucne=RUCNE_ZAVRENO.get(kod, ()))
        r1 = souhrn_radek(R1, with_flags=False)
        r["pokles_pct_bez_posledniho_roku"] = r1["pokles_pct"]; r["podil_zavrena_%_bez_posledniho_roku"] = r1["podil_zavrena_%"]
        r["typ_poklesu_bez_posledniho_roku"] = typ_poklesu(r1) if pd.notna(r1["podil_zavrena_%"]) else ""
        # citlivost na práh téměř nula: kolik zařízení/tun se přeřadí oproti X=0
        for x in NEAR_ZERO_VAR[1:]:
            Rx = analyzuj_stat(df, kod, last, sloucit, near_zero=x, rucne=RUCNE_ZAVRENO.get(kod, ()))
            R0 = analyzuj_stat(df, kod, last, sloucit, near_zero=0.0, rucne=RUCNE_ZAVRENO.get(kod, ()))
            a = Rx["long"].set_index(["INSTALLATION_IDENTIFIER", "rok"]); b = R0["long"].set_index(["INSTALLATION_IDENTIFIER", "rok"])
            moved = (a.kat == "zavrena") & (b.kat != "zavrena")
            r[f"prerazeno_X{int(x*100)}_n_zarizeni"] = int(a[moved].reset_index().INSTALLATION_IDENTIFIER.nunique())
            r[f"prerazeno_X{int(x*100)}_Mt"] = -a.loc[moved, "zmena"].sum() / 1e6
        kc = kandidati_slouceni(kod, R["long"], R["cz"], R["E"], R["years"])
        r["n_kandidatu_slouceni"] = len(kc); r["kandidati_slouceni_zdroj_Mt"] = kc.drop_duplicates(["zdroj_id", "rok_zavreni"]).zdroj_E_prev_t.sum() / 1e6 if len(kc) else 0.0
        if len(kc):
            kand.append(kc)
        c = citlivost(R["E"], R["A"], R["EXCL"], R["cz"], R["years"], rucne=RUCNE_ZAVRENO.get(kod, ()))
        c.insert(0, "stat", kod); cit_all.append(c)
        if kod == "GB":
            r["poznamka"] = "po brexitu v datech nulové hodnoty od 2021; období 2013–2020, nesrovnatelné s ostatními"
        souhrn.append(r)
        # výstupy po státech
        sd = OUT / kod; sd.mkdir(exist_ok=True)
        k, agg = R["k"], R["agg"]
        pod = pd.concat([(agg / 1e6).add_suffix("_Mt").drop(columns=["n_zavrena_Mt", "n_nejasne_Mt"]), agg[["n_zavrena", "n_nejasne"]],
                         (k / 1e6).add_prefix("kum_").add_suffix("_Mt")], axis=1).round(4)
        pod.index.name = "rok"
        lk = kod.lower()
        pod.to_csv(sd / f"ets_{lk}_rozklad_podklady.csv", encoding="utf-8-sig")
        klasifikace(R["long"], R["cz"], R["years"]).to_csv(sd / f"ets_{lk}_zarizeni_klasifikace.csv", index=False, encoding="utf-8-sig")
        top_zavrena(R["long"], R["cz"]).to_csv(sd / f"ets_{lk}_top10_zavrena.csv", index=False, encoding="utf-8-sig")
        c.drop(columns="stat").to_csv(sd / f"ets_{lk}_citlivost.csv", index=False, encoding="utf-8-sig")
        # validace: součty stav vs. soubor, počty zařízení
        raw_tot = pd.Series({y: pd.to_numeric(d[f"VERIFIED_EMISSIONS_{y}"], errors="coerce").fillna(0).sum() for y in R["years"]})
        mine = R["E"].fillna(0).sum()
        val_soucty.append(dict(stat=kod, max_abs_rozdil_t=float((raw_tot - mine).abs().max()), n_zarizeni_soubor=len(d), n_zarizeni_po_slouceni=len(R["cz"]),
                               n_zarizeni_v_klasifikaci=R["long"]["INSTALLATION_IDENTIFIER"].nunique()))
        excl_hist[kod] = int(R["EXCL"].values.sum())
        print(f"{kod}: {r['emise_2013_Mt']:.2f} -> {r['emise_posledni_Mt']:.2f} Mt ({last}), zavřená {r['podil_zavrena_%']:.0f} % hrubého poklesu")

    S = pd.DataFrame(souhrn)
    vf = [c for c in S.columns if c.startswith("V_")]
    S["vlajka_any"] = S[vf].fillna(False).any(axis=1) if vf else False
    # GB není srovnatelné období: vlajky se uvádějí, ale do grafů nejde
    S["typ_poklesu"] = S.apply(lambda r: typ_poklesu(r) if pd.notna(r.get("podil_zavrena_%")) else "", axis=1)
    num = S.select_dtypes("number").columns
    S[num] = S[num].round(3)
    S.to_csv(OUT / "ets_souhrn_staty.csv", index=False, encoding="utf-8-sig")
    pd.concat(cit_all).to_csv(OUT / "ets_citlivost_staty.csv", index=False, encoding="utf-8-sig")
    K = pd.concat(kand) if kand else pd.DataFrame()
    if len(K):
        K = K.sort_values("zdroj_E_prev_t", ascending=False)
    K.to_csv(OUT / "ets_kandidati_slouceni.csv", index=False, encoding="utf-8-sig")
    pd.DataFrame(val_soucty).to_csv(OUT / "ets_validace_soucty.csv", index=False, encoding="utf-8-sig")

    # grafy (bez GB, jiné období)
    G = S[S["emise_2013_Mt"].notna() & (S["emise_2013_Mt"] > 0.05) & (S["stat"] != "GB")]
    graf_staty(G, OUT / "ets_graf_staty_pct", pct=True)
    graf_staty(G, OUT / "ets_graf_staty_Mt", pct=False)
    if G["vlajka_any"].any():
        graf_staty(G, OUT / "ets_graf_vlajky", pct=True, jen_vlajky=True)
    print("\nHotovo ->", OUT.resolve())


if __name__ == "__main__":
    main()
