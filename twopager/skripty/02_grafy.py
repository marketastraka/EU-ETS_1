# -*- coding: utf-8 -*-
"""Jednotný styl grafů twopageru. Čte CSV z ../data (a z repozitáře), zapisuje PNG+SVG do ../grafy.
Spuštění: python3 -I 02_grafy.py <twopager složka> <složka s podklady z repozitáře (nahrané CSV)>"""
import sys, os, pandas as pd, numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import Rectangle
TP, REPO = sys.argv[1], sys.argv[2]
ALT = os.environ.get("ALT") == "activity"      # scénář: kategorizace dle listu Activity (06_activity_scenar.py); výstup do grafy_activity/
D, G = f"{TP}/data", f"{TP}/grafy" + ("_activity" if ALT else "")
os.makedirs(G, exist_ok=True)
for f in ["Regular", "Medium", "SemiBold", "Bold", "Italic"]:
    fm.fontManager.addfont(f"/usr/share/fonts/opentype/inter/Inter-{f}.otf")
plt.rcParams.update({"font.family": "Inter", "svg.fonttype": "none", "hatch.linewidth": 1.1, "axes.unicode_minus": True})
ZAV, NOVA, POK, SED = "#D55E00", "#009E73", "#0072B2", "#8C8C8C"      # paleta ze skriptů
INK, INK2, GRID = "#1f1f1f", "#52514e", "#e5e4e0"
W = 6.9                                                             # šířka grafu v palcích (= text strany A4)
def cz(x, n=1, sign=False):
    s = f"{abs(x):.{n}f}".replace(".", ",")
    if x < 0: return "−" + s
    return ("+" + s) if sign else s
import textwrap
def frame(h, title, sub, src, nt=1):
    fig = plt.figure(figsize=(W, h), dpi=300); fig.patch.set_facecolor("white")
    fig.text(0.0, 1 - 0.006, title, ha="left", va="top", fontsize=10.4, fontweight="bold", color=INK, linespacing=1.25)
    fig.text(0.0, 1 - 0.006 - (0.07 + 0.19 * nt) / h, sub, ha="left", va="top", fontsize=7.6, color=INK2)
    src = "\n".join("\n".join(textwrap.wrap(p, 128)) for p in src.split("\n"))
    fig.text(0.0, 0.004, src, ha="left", va="bottom", fontsize=6.2, color=INK2, linespacing=1.35)
    return fig
def save(fig, name):
    fig.savefig(f"{G}/{name}.png", dpi=300, facecolor="white"); fig.savefig(f"{G}/{name}.svg", facecolor="white"); plt.close(fig)
def clean(ax, grid="y"):
    for s in ["top", "right", "left"]: ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(INK2); ax.tick_params(colors=INK2, labelsize=7.4, length=0)
    ax.set_axisbelow(True)
    if grid == "y": ax.yaxis.grid(True, color=GRID, lw=0.8); 
    if grid == "x": ax.xaxis.grid(True, color=GRID, lw=0.8)

# ---------------------------------------------------------------- G1: složky poklesu v ČR
w = pd.read_csv(f"{D}/g1h_cz_slozky_hlavni.csv"); v = dict(zip(w.krok, w.Mt))
e13, zav, pok, nov, mim, e25 = [v[k] for k in ["emise 2013", "zavřená zařízení", "pokračující zařízení", "nová zařízení", "mimo rozsah ETS", "emise 2025"]]
gross = -(zav + pok + mim)
fig = frame(3.3, f"Zavřená zařízení tvoří {cz(-zav / gross * 100, 1)} % poklesu emisí v ČR, {cz(-pok / gross * 100, 1)} % je snižování v provozu",
            "Emise zařízení v EU ETS1 v ČR, 2013 → 2025, milionů tun CO₂ (Mt). Zavřená = emise klesly na nulu, plus ručně Liberty Ostrava a Vřesová.",
            "Zdroj: EUTL, ověřené emise (extrakce 1. 4. 2026), stacionární zařízení v ČR; výpočet autorů (ets_staty_rozklad.py; zavřená zařízení: emise klesly na nulu + ručně Liberty Ostrava a Sokolovská uhelná – Vřesová). Rok 2025 je předběžný (v ČR chybí hlášení u 11 zařízení, 0,14 Mt). Součet sedí včetně položky „mimo rozsah ETS“ (−0,005 Mt), která se v grafu nezobrazuje. Podíly jsou z hrubého poklesu 27,78 Mt.")
ax = fig.add_axes([0.075, 0.25, 0.90, 0.58]); clean(ax)
xs = np.arange(5); bw = 0.56
ax.bar(0, e13, bw, color=INK2, lw=0); ax.bar(4, e25, bw, color=INK2, lw=0)
ax.bar(1, -zav, bw, bottom=e13 + zav, color=ZAV, hatch="////", edgecolor="white", lw=0)
ax.bar(2, -pok, bw, bottom=e13 + zav + pok, color=POK, lw=0)
ax.bar(3, nov, bw, bottom=e13 + zav + pok, color=NOVA, hatch="..", edgecolor="white", lw=0)
lev = [e13, e13 + zav, e13 + zav + pok]
for i, y in enumerate(lev + [e13 + zav + pok + nov]):
    ax.plot([i + bw / 2, i + 1 - bw / 2], [y, y], color=INK2, lw=0.8)
ax.text(0, e13 + 1.2, f"{cz(e13, 2)} Mt", ha="center", va="bottom", fontsize=8.2, fontweight="bold", color=INK)
ax.text(1, e13 + 1.2, f"{cz(zav, 2)} Mt\n{cz(-zav / gross * 100)} % poklesu", ha="center", va="bottom", fontsize=8.2, fontweight="bold", color=INK, linespacing=1.25)
ax.text(2, e13 + zav + 1.2, f"{cz(pok, 2)} Mt\n{cz(-pok / gross * 100)} % poklesu", ha="center", va="bottom", fontsize=8.2, fontweight="bold", color=INK, linespacing=1.25)
ax.text(3, e13 + zav + pok + nov + 1.2, f"{cz(nov, 2, True)} Mt", ha="center", va="bottom", fontsize=8.2, fontweight="bold", color=INK)
ax.text(4, e25 + 1.2, f"{cz(e25, 2)} Mt", ha="center", va="bottom", fontsize=8.2, fontweight="bold", color=INK)
ax.set_xticks(xs); ax.set_xticklabels(["Emise 2013", "Zavřená zařízení", "Pokračující zařízení", "Nová zařízení", "Emise 2025 (předb.)"], fontsize=7.8, color=INK)
ax.set_ylim(0, 80); ax.set_yticks([0, 20, 40, 60]); ax.set_ylabel("Mt CO₂", fontsize=7.6, color=INK2); ax.set_xlim(-0.55, 4.55)
ax.text(2.95, 73.5, f"Čistý pokles {cz(-(e13 - e25), 2)} Mt ({cz(-(e13 - e25) / e13 * 100)} %)", fontsize=8.2, color=INK, ha="left", va="center", fontweight="semibold")
ax.annotate("", xy=(4.0, e25 + 8.6), xytext=(4.0, e13 + 1.3), arrowprops=dict(arrowstyle="-|>", color=INK2, lw=0.9, shrinkA=0, shrinkB=0)) if False else None
save(fig, "g1_cz_slozky")

# ---------------------------------------------------------------- G1b: citlivost definice
s = pd.read_csv(f"{D}/g1b_cz_citlivost_definice.csv")
lab = ["Přísně: emise klesly na nulu", "Nula nebo méně než 5 %\npředchozího roku", "HLAVNÍ: nula + ručně Liberty\nOstrava a Vřesová"]
fig = frame(2.25, "Zavřená zařízení tvoří 9–31 % poklesu podle definice „zavřené“;\nhlavní definice dává 31 %",
            "Podíl zavřených a pokračujících zařízení na hrubém poklesu emisí v ČR, 2013 → 2025, %.",
            "Zdroj: EUTL (extrakce 1. 4. 2026); výpočet autorů. Hlavní definice (tučně) je použita v celém dokumentu. U ručně přeřazených zařízení je započtena celá změna emisí od roku 2013, i pokles před zastavením provozu.", nt=2)
ax = fig.add_axes([0.30, 0.17, 0.69, 0.43]); clean(ax, None); ax.spines["bottom"].set_visible(False); ax.set_xticks([]); ax.set_yticks([])
bb = dict(boxstyle="round,pad=0.18", fc="white", ec="none")
for i, r in s.iterrows():
    y = 2 - i; a = r.podil_zavrena_pct; b = r.podil_pokracujici_pct
    ax.barh(y, a, 0.56, color=ZAV, hatch="////", edgecolor="white", lw=0); ax.barh(y, b, 0.56, left=a + 0.7, color=POK, lw=0)
    ax.text(a / 2, y, f"{cz(a, 0)} %", ha="center", va="center", color=INK, fontsize=7.8, fontweight="bold", bbox=bb)
    ax.text(a + 0.7 + b / 2, y, f"{cz(b, 0)} %", ha="center", va="center", color="white", fontsize=7.8, fontweight="bold")
    ax.text(-2, y, lab[i], ha="right", va="center", fontsize=7.6, color=INK, fontweight="bold" if i == 2 else "normal", linespacing=1.2)
ax.set_xlim(0, 101); ax.set_ylim(-0.5, 2.5)
ax.text(0, 2.62, "zavřená", fontsize=7.6, color=INK, ha="left", va="bottom", fontweight="semibold"); ax.text(100.5, 2.62, "pokračující", fontsize=7.6, color=INK, ha="right", va="bottom", fontweight="semibold")
save(fig, "g1b_cz_citlivost_definice")

# ---------------------------------------------------------------- G2: energetika × průmysl
lv = pd.read_csv(f"{D}/g2_alt_activity_urovne.csv" if ALT else f"{D}/g2_cz_urovne_energetika_prumysl.csv"); ch = pd.read_csv(f"{D}/g2c_alt_activity_rocni_zmena_skupiny_Mt.csv" if ALT else f"{D}/g2c_cz_rocni_zmena_skupiny_Mt.csv").set_index("rok")
if ALT:
    _en, _pr = lv.energetika_a_teplo_Mt.values, lv.prumysl_Mt.values
    fig = frame(3.35, f"Podle kategorizace v listu Activity klesl průmysl o {cz(abs(_pr[-1] / _pr[0] - 1) * 100, 0)} % a energetika o {cz(abs(_en[-1] / _en[0] - 1) * 100, 0)} %",
                "Emise zařízení v EU ETS1 v ČR, 2013–2025, Mt CO₂. Energetika = Real Activity „Výroba elektřiny a tepla“, průmysl = ostatní.",
                "Zdroj: EUTL (extrakce 1. 4. 2026); kategorizace zařízení z listu Activity (ets_cz_trzby_vs_co2_pilot50, spojeno přes číslo povolení CZ-xxxx); výpočet autorů (06_activity_scenar.py). Liberty Ostrava a Tameh Czech jsou zde průmysl (železo a ocel), Sokolovská uhelná–Vřesová energetika.\nRok 2025 je předběžný (prázdný bod). Příčiny skoků vycházejí z veřejných zpráv, ne z dat EUTL.")
else:
    fig = frame(3.35, "Skoky v ČR táhne energetika; průmysl klesl o desetinu a mění se jen pomalu",
                "Emise zařízení v EU ETS1 v ČR podle typu činnosti, 2013–2025, Mt CO₂. Energetika a teplo = spalování paliv (kódy činnosti 1 a 20).",
                "Zdroj: EUTL (extrakce 1. 4. 2026); výpočet autorů. „Energetika a teplo“ zahrnuje i Liberty Ostrava a Tameh Czech, protože jsou v registru vedeny pod kódem spalování paliv.\nRok 2025 je předběžný (prázdný bod). Příčiny skoků vycházejí z veřejných zpráv, ne z dat EUTL.")
ax = fig.add_axes([0.07, 0.21, 0.74, 0.60]); clean(ax)
yr = lv.rok.values; en = lv.energetika_a_teplo_Mt.values; pr = lv.prumysl_Mt.values
ax.plot(yr[:-1], en[:-1], color=INK, lw=2, marker="o", ms=4.2, mec="white", mew=1.0); ax.plot(yr[-2:], en[-2:], color=INK, lw=2, ls=(0, (2, 1.6)))
ax.plot(yr[-1], en[-1], marker="o", ms=5, mfc="white", mec=INK, mew=1.5)
ax.plot(yr[:-1], pr[:-1], color=INK2, lw=1.7, marker="s", ms=3.8, mec="white", mew=1.0); ax.plot(yr[-2:], pr[-2:], color=INK2, lw=1.7, ls=(0, (2, 1.6)))
ax.plot(yr[-1], pr[-1], marker="s", ms=5, mfc="white", mec=INK2, mew=1.5)
ax.set_xticks(yr); ax.set_xticklabels([str(y) if y != 2025 else "2025\npředb." for y in yr], fontsize=7.2); ax.set_ylim(0, 68 if not ALT else 52); ax.set_yticks([0, 20, 40, 60] if not ALT else [0, 10, 20, 30, 40, 50]); ax.set_xlim(2012.6, 2025.5)
ax.set_ylabel("Mt CO₂", fontsize=7.6, color=INK2)
def note(x, ytext, xpt, ypt, txt, ha="center"):
    ax.annotate(txt, xy=(xpt, ypt), xytext=(x, ytext), ha=ha, va="center", fontsize=6.9, color=INK, linespacing=1.25, arrowprops=dict(arrowstyle="-", color=INK2, lw=0.7, shrinkA=1, shrinkB=4))
if ALT:
    note(2020, 27.5, 2020, en[7], f"2020: {cz(ch.loc[2020,'energetika'], 1)} Mt\nChvaletice, Prunéřov 1")
    note(2022.6, 44, 2023, en[10], f"2023: {cz(ch.loc[2023,'energetika'], 1)} Mt\nChvaletice, Počerady")
    note(2022.0, 8, 2023, pr[10], f"2023: {cz(ch.loc[2023,'prumysl'], 1)} Mt\nLiberty Ostrava, Tameh")
    note(2024.35, 4.2, 2024, pr[11], f"2024: {cz(ch.loc[2024,'prumysl'], 1)} Mt\nLiberty Ostrava, Tameh")
else:
    note(2020, 28, 2020, en[7], f"2020: {cz(ch.loc[2020,'energetika'], 1)} Mt\nChvaletice, Prunéřov 1")
    note(2020.8, 62.5, 2021, en[8], f"2021: {cz(ch.loc[2021,'energetika'], 1, True)} Mt\nChvaletice, Ledvice (růst)")
    note(2023.7, 57.5, 2023, en[10], f"2023: {cz(ch.loc[2023,'energetika'], 1)} Mt\nChvaletice, Počerady,\nLiberty Ostrava")
    note(2024.7, 45, 2024, en[11], f"2024: {cz(ch.loc[2024,'energetika'], 1)} Mt\nLiberty Ostrava, Tameh")
ax.text(2025.65, en[-1] + 0.2, (f"Energetika a teplo\n{cz(en[0], 1)} → {cz(en[-1], 1)} Mt ({cz((en[-1] / en[0] - 1) * 100, 0)} %)" if ALT else f"Energetika a teplo\n{cz(en[0], 1)} → {cz(en[-1], 1)} Mt\n({cz((en[-1] / en[0] - 1) * 100, 0)} %)"), fontsize=7.4, color=INK, va="center", ha="left", fontweight="semibold", linespacing=1.3, clip_on=False)
ax.text(2025.65, pr[-1] + 0.2, (f"Průmysl\n{cz(pr[0], 1)} → {cz(pr[-1], 1)} Mt ({cz((pr[-1] / pr[0] - 1) * 100, 0)} %)" if ALT else f"Průmysl\n{cz(pr[0], 1)} → {cz(pr[-1], 1)} Mt\n({cz((pr[-1] / pr[0] - 1) * 100, 0)} %)"), fontsize=7.4, color=INK, va="center", ha="left", fontweight="semibold", linespacing=1.3, clip_on=False)
save(fig, "g2_cz_energetika_prumysl")

# ---------------------------------------------------------------- G3: top zavřená zařízení
z = pd.read_csv(f"{D}/g3h_cz_zavrena_zarizeni_hlavni.csv"); tot = z.dE_Mt.sum(); n_all = len(z)
z["skupina"] = z.INSTALLATION_IDENTIFIER.replace({410: 73}); zz = z.groupby("skupina").agg(dE_Mt=("dE_Mt", "sum"), nazev=("nazev", "first"), rucne=("rucne", "max"), E25=("E2025_Mt", "sum")).sort_values("dE_Mt")
top = zz.head(4).copy(); rest = tot - top.dE_Mt.sum(); n_rest = len(z) - 5
nm_ = {117: "Vřesová (Sokolovská uhelná)", 73: "Liberty Ostrava", 421: "TAMEH Czech", 126: "Elektrárna Prunéřov 1", 123: "Elektrárna Mělník 3"}
note_ = {117: f"ruční přeřazení · emise 2025: {cz(top.loc[117, 'E25'], 2)} Mt", 73: "ruční přeřazení · účet otevřený · 2025 bez hlášení", 421: "zavřeno 2024", 126: "zavřeno 2021", 123: "zavřeno 2022"}
rows = [(nm_[i], -r.dE_Mt, note_[i]) for i, r in top.iterrows()]
rows.append((f"Dalších {n_rest} zařízení", -rest, ""))
podil2 = (top.dE_Mt.iloc[:2].sum() / tot) * 100
fig = frame(2.75, f"Vřesová a Liberty Ostrava tvoří {cz(podil2, 0)} % zavřené složky",
            "Zavřená zařízení v ČR podle příspěvku k poklesu emisí 2013 → 2025, Mt CO₂ (hlavní definice).",
            "Zdroj: EUTL (extrakce 1. 4. 2026), účty a poslední rok emisí; výpočet autorů. U ručně přeřazených zařízení je započtena celá změna emisí od roku 2013. Liberty Ostrava má v registru otevřený účet a rok 2025 je předběžný. Vřesová v roce 2025 stále vykazuje emise. Tameh Czech je dodavatelem energií pro Liberty Ostrava.")
ax = fig.add_axes([0.37, 0.27, 0.45, 0.52]); clean(ax, "x"); ax.spines["bottom"].set_visible(False)
for i, (nm, val, yr_) in enumerate(rows):
    y = len(rows) - 1 - i; last = i == len(rows) - 1
    ax.barh(y, val, 0.58, color=ZAV, hatch="////", edgecolor="white", lw=0, alpha=0.55 if last else 1)
    ax.text(val + 0.04, y, f"{cz(val, 2)} Mt · {cz(val / -tot * 100, 0)} %", va="center", fontsize=7.8, fontweight="bold", color=INK)
    ax.text(-0.04, y + (0.13 if yr_ else 0), nm, va="center", ha="right", fontsize=7.8, color=INK)
    if yr_: ax.text(-0.04, y - 0.19, yr_, va="center", ha="right", fontsize=6.6, color=INK2)
ax.set_xlim(0, 4.3); ax.set_ylim(-0.6, len(rows) - 0.4); ax.set_yticks([]); ax.set_xticks([0, 1, 2, 3, 4]); ax.set_xticklabels(["0", "1", "2", "3", "4 Mt"], fontsize=7.2)
save(fig, "g3_cz_zavrena_zarizeni")

# ---------------------------------------------------------------- G4: firmy bez skoků (tržby × emise)
f = pd.read_csv(f"{D}/g4_firmy_dekompozice_5let.csv")
def cnt(col):
    m = {"decoupling (emise ↓, tržby ↑)": "dec", "emise nepoklesly": "up", "převážně aktivita": "akt", "smíšené": "mix", "převážně intenzita": "int"}
    return f[col].map(m).value_counts().reindex(["dec", "up", "akt", "mix", "int"]).fillna(0).astype(int)
cN, cR = cnt("clsN"), cnt("clsR"); nf = len(f)
fig = frame(4.8, "Firmy snižují emise na korunu tržeb; po očištění\no inflaci je ale pokrok zhruba poloviční",
            f"{nf} velkých českých firem s aspoň 5 lety tržeb, bez firem s insolvencí nebo zavřením; pilotní vzorek, typicky 2015 → 2024.",
            f"Zdroj: justice.cz (účetní závěrky), výroční zprávy, Eurostat PPI; dekompozice LMDI (05_firmy_nove.py). Tržby ≠ fyzická výroba. Vzorek nelze zobecnit na celé ETS1." + (" Podíl na poklesu průmyslu je počítán bez Liberty Ostrava a TAMEH Czech (zavřeny, mimo vzorek); s nimi je podíl 26 %." if ALT else ""), nt=2)
SC = 3.9 / 4.8
T = lambda y: 1 - (1 - y) * SC
AY = None
axA = fig.add_axes([0.19, T(0.50), 0.36, 0.24 * SC]); clean(axA, None); axA.spines["bottom"].set_visible(False); axA.set_xticks([]); axA.set_yticks([])
cols = {"dec": "#3b3a37", "up": "#9a9893", "akt": "#c9c7c1", "mix": "#e4e2dc", "int": "#6d6b66"}
nm = {"dec": "emise klesly, tržby rostly", "up": "emise neklesly", "akt": "pokles hlavně tržeb (výroby)", "mix": "smíšené", "int": "pokles hlavně emisní náročnosti"}
for yy, (cc, lab_) in zip([2.2, 0], [(cN, "V nominálních\ntržbách"), (cR, "Po očištění\no inflaci")]):
    left = 0
    for k in ["dec", "up", "akt", "mix", "int"]:
        v_ = cc[k]
        if v_ == 0: continue
        axA.barh(yy, v_, 0.8, left=left, color=cols[k], lw=0)
        axA.text(left + v_ / 2, yy, str(v_), ha="center", va="center", fontsize=7.8, fontweight="bold", color="white" if k in ("dec", "int", "up") else INK)
        left += v_ + 0.25
    axA.text(-0.6, yy, lab_, ha="right", va="center", fontsize=7.6, color=INK, linespacing=1.2)
axA.set_xlim(0, nf + 1.2); axA.set_ylim(-0.6, 3.0)
fig.text(0.19, T(0.765), f"Počet firem z {nf}", fontsize=7.8, fontweight="semibold", color=INK, va="bottom")
for j, k in enumerate(["dec", "up", "akt", "mix", "int"]):
    cx_ = 0.0 if j < 3 else 0.33; yy = T(0.355 - 0.062 * (j % 3))
    fig.patches.append(Rectangle((cx_, yy - 0.014 * SC), 0.014, 0.028 * SC, transform=fig.transFigure, fc=cols[k], ec=INK2 if k == "mix" else "none", lw=0.4))
    fig.text(cx_ + 0.022, yy, nm[k], fontsize=6.9, color=INK, va="center")
axB = fig.add_axes([0.66, T(0.50), 0.33, 0.24 * SC]); clean(axB, "x"); axB.set_yticks([])
vals = {"N": (f.actN.sum() / 1e6, f.intN.sum() / 1e6), "R": (f.actR.sum() / 1e6, f.intR.sum() / 1e6)}
for yy, k, lab_ in [(2.2, "N", "nominální tržby"), (0, "R", "tržby očištěné o inflaci")]:
    a_, i_ = vals[k]
    axB.barh(yy + 0.25, a_, 0.4, color=POK, alpha=0.35, hatch="..", edgecolor="white", lw=0); axB.barh(yy - 0.25, i_, 0.4, color=POK, lw=0)
    axB.text(max(a_, 0) + 0.15, yy + 0.25, cz(a_, 1, True), va="center", fontsize=7.6, fontweight="bold", color=INK)
    axB.text(i_ - 0.15, yy - 0.25, cz(i_, 1), va="center", ha="right", fontsize=7.6, fontweight="bold", color=INK)
    axB.text(-11.5, yy + 0.78, lab_, ha="left", va="center", fontsize=6.9, color=INK2)
axB.set_xlim(-11.5, 7.6); axB.set_ylim(-0.6, 3.2); axB.axvline(0, color=INK2, lw=0.8); axB.set_xticks([-10, -5, 0, 5]); axB.set_xticklabels(["−10", "−5", "0", "+5"], fontsize=7.2)
fig.text(0.66, T(0.765), "Příspěvek k emisím, Mt CO₂", fontsize=7.8, fontweight="semibold", color=INK, va="bottom")
for j, (txt, hat) in enumerate([("emisní náročnost (emise na koruně tržeb)", None), ("aktivita (změna tržeb)", "..")]):
    yy = T(0.355 - 0.062 * j)
    fig.patches.append(Rectangle((0.66, yy - 0.012 * SC), 0.014, 0.024 * SC, transform=fig.transFigure, fc=POK, alpha=1 if hat is None else 0.35, ec="white", lw=0, hatch=hat))
    fig.text(0.685, yy, txt, fontsize=6.9, color=INK, va="center")
# podíl 25 firem na poklesu emisí v průmyslu
pp = pd.read_csv(f"{D}/g4b_podil_firem_na_poklesu_2015_2024.csv")
if ALT:      # podíl dle kategorizace Activity (g4b_alt_activity_podil.csv, řádek „list Activity“)
    _a = pd.read_csv(f"{D}/g4b_alt_activity_podil.csv").iloc[2]; pp.loc[0, ["pokles_firmy_prumysl_Mt", "pokles_prumysl_celkem_Mt", "podil_na_prumyslu_pct"]] = [_a.pokles_firmy_prumysl_Mt, _a.pokles_prumysl_celkem_Mt, _a.podil_na_prumyslu_pct]
vp = pp.podil_na_prumyslu_pct[0]
fig.text(0.0, 0.285, f"Podíl těchto {nf} firem na poklesu emisí průmyslu v ČR ({'bez energetiky a bez 2 zavřených hutních podniků' if ALT else 'mimo spalování paliv'}), 2015 → 2024", fontsize=7.8, fontweight="semibold", color=INK, va="bottom")
axC = fig.add_axes([0.19, 0.225, 0.62, 0.032]); clean(axC, None); axC.spines["bottom"].set_visible(False); axC.set_xticks([]); axC.set_yticks([])
axC.barh(0, 100, 1, color="#ececea", lw=0); axC.barh(0, vp, 1, color=POK, lw=0); axC.set_xlim(0, 100); axC.set_ylim(-0.5, 0.5)
axC.text(vp + 1.5, 0, f"{cz(vp, 0)} % ({cz(-pp.pokles_firmy_prumysl_Mt[0], 1)} z {cz(-pp.pokles_prumysl_celkem_Mt[0], 1)} Mt)", va="center", ha="left", fontsize=7.8, fontweight="bold", color=INK)
save(fig, "g4_firmy_trzby_emise")


# ---------------------------------------------------------------- G5: státy EU, 2013 → 2024, vše × jen průmysl
CZN = {"AT": "Rakousko", "BE": "Belgie", "BG": "Bulharsko", "CY": "Kypr", "CZ": "Česko", "DE": "Německo", "DK": "Dánsko", "EE": "Estonsko", "ES": "Španělsko", "FI": "Finsko", "FR": "Francie", "GR": "Řecko", "HR": "Chorvatsko", "HU": "Maďarsko", "IE": "Irsko", "IS": "Island", "IT": "Itálie", "LT": "Litva", "LU": "Lucembursko", "LV": "Lotyšsko", "MT": "Malta", "NL": "Nizozemsko", "NO": "Norsko", "PL": "Polsko", "PT": "Portugalsko", "RO": "Rumunsko", "SE": "Švédsko", "SI": "Slovinsko", "SK": "Slovensko", "XI": "Severní Irsko"}
e5 = pd.read_csv(f"{D}/g5n_eu_staty_2024.csv")
A5, P5 = e5[e5.varianta == "vse"].set_index("stat"), e5[e5.varianta == "prumysl"].set_index("stat")
poradi = [k for k in A5.sort_values("zmena_pct").index if k not in ("GB", "LI")]
n5 = len(poradi); rh5 = 0.148; H5 = 1.15 + n5 * rh5 + 1.05
fig = frame(H5, "Z čeho se skládá pokles emisí v EU ETS1 po státech",
            "Změna emisí 2013 → 2024, % emisí roku 2013. Vlevo všechna stacionární zařízení, vpravo jen průmysl (bez spalování paliv).",
            "Zdroj: EUTL (extrakce 1. 4. 2026), ověřené emise stacionárních zařízení; výpočet autorů (ets_staty_rozklad.py, g5n_eu_staty_2024.csv). Zavřená = emise 0/chybí nebo < 5 % předchozího roku, bez ručního přeřazení (proto má ČR jiná čísla než v hlavní definici). Konec v roce 2024, protože za 2025 u řady států chybí hlášení. Vpravo je základ emise průmyslu roku 2013 bez zařízení s kódy činnosti 1 a 20; Malta a Severní Irsko tam nemají žádné zařízení. Vynechány GB (po brexitu bez dat) a LI (zanedbatelné emise). U BE a NL jde zčásti o přečíslování zařízení (odhad podle názvů a časování, ne potvrzený fakt), proto je zavřená složka nadsazená a nová složka u BE také.", nt=1)
ytop5 = 1 - (0.07 + 0.19 + 0.30) / H5
comp = [("pokracujici_pct", "Pokračující zařízení (skutečné snižování)", POK), ("zavrena_pct", "Zavřená zařízení", ZAV), ("mimo_rozsah_pct", "Mimo rozsah ETS", SED), ("nova_pct", "Nová zařízení", NOVA)]
# legenda
lx = [0.0, 0.40, 0.66, 0.82]; yl = ytop5 + 0.0
fig.lines.append(plt.Line2D([0.003], [yl], marker="D", ms=4.6, mfc="white", mec=INK, mew=1.2, transform=fig.transFigure, ls="none"))
fig.text(0.017, yl, "čistá změna", fontsize=6.9, color=INK, va="center")
for (col_, lab_, c_), x_ in zip(comp, [0.13, 0.31, 0.48, 0.64]):
    fig.patches.append(Rectangle((x_, yl - 0.008), 0.014, 0.016, transform=fig.transFigure, fc=c_, ec="none"))
    fig.text(x_ + 0.02, yl, lab_.replace(" (skutečné snižování)", ""), fontsize=6.9, color=INK, va="center")
top_axes = ytop5 - 0.28 / H5; ah5 = n5 * rh5 / H5
for pi, (T, ttl, x0, wd, xl) in enumerate([(A5, "Všechna stacionární zařízení", 0.125, 0.365, (-92, 38)), (P5, "Jen průmysl (bez spalování paliv)", 0.605, 0.385, (-52, 32))]):
    ax = fig.add_axes([x0, top_axes - ah5, wd, ah5]); clean(ax, "x"); ax.set_yticks([]); ax.set_ylim(-0.5, n5 - 0.5); ax.set_xlim(*xl)
    ax.axvline(0, color=INK2, lw=0.8, zorder=4)
    fig.text(0.0 if pi == 0 else x0, top_axes + 0.012, ttl, fontsize=7.8, fontweight="semibold", color=INK, va="bottom")
    for i, k in enumerate(poradi):
        y = n5 - 1 - i
        if k == "CZ": ax.add_patch(Rectangle((xl[0], y - 0.5), xl[1] - xl[0], 1, fc="#f3f1ec", ec="none", zorder=0))
        if pi == 0: ax.text(xl[0] - 1.5, y, CZN[k] if k in CZN else k, ha="right", va="center", fontsize=7.2, color=INK, fontweight="bold" if k == "CZ" else "normal")
        if k not in T.index: continue
        pb = nb = 0.0
        for col_, lab_, c_ in comp:
            v = float(T.loc[k, col_])
            b = pb if v >= 0 else nb
            ax.barh(y, v, 0.70, left=b, color=c_, edgecolor="white", lw=0.4, zorder=3)
            if v >= 0: pb += v
            else: nb += v
        ax.plot(float(T.loc[k, "zmena_pct"]), y, marker="D", ms=3.6, mfc="white", mec=INK, mew=1.0, zorder=5, ls="none")
    ax.set_xticks([t for t in range(-100, 41, 20) if xl[0] <= t <= xl[1]]); ax.set_xticklabels([f"{t}".replace("-", "−") for t in range(-100, 41, 20) if xl[0] <= t <= xl[1]], fontsize=6.9)
    ax.spines["bottom"].set_visible(True)
save(fig, "g5_eu_staty")
