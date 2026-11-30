# -*- coding: utf-8 -*-
"""Graf: počet zařízení ČR podle Real Activity a stavu (zavřená / pokračující / nová). Spuštění: python3 -I 09_graf_zavrena_activity.py <twopager>"""
import sys, pandas as pd, numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
TP = sys.argv[1]
for f in ["Regular", "Medium", "SemiBold", "Bold"]: fm.fontManager.addfont(f"/usr/share/fonts/opentype/inter/Inter-{f}.otf")
plt.rcParams.update({"font.family": "Inter", "svg.fonttype": "none", "axes.unicode_minus": True})
INK, INK2, GRID = "#1f1f1f", "#52514e", "#e5e4e0"; ZAV, NOVA, POK = "#D55E00", "#009E73", "#0072B2"
cz = lambda x, n=0: f"{x:.{n}f}".replace(".", ",")
d = pd.read_csv(f"{TP}/data/zavrena_dle_activity_prehled.csv", index_col=0)
ps = pd.read_csv(f"{TP}/data/ostatni_odvetvi_podsektory_prehled.csv", index_col=0)
# Energetické podsektory z „ostatního odvětví“ se přičtou k energetice (Výroba elektřiny a tepla)
ENE = ["Teplo a energetické služby", "Přeprava a uskladnění plynu"]; NAZ_ENE = "Energetický průmysl"
C4 = ["zavřené", "pokračující", "nové", "celkem"]
d.loc["Výroba elektřiny a tepla", C4] = d.loc["Výroba elektřiny a tepla", C4].values + ps.loc[ENE][C4].sum().values
d.loc["Ostatní odvětví", C4] = d.loc["Ostatní odvětví", C4].values - ps.loc[ENE][C4].sum().values
d = d.rename(index={"Výroba elektřiny a tepla": NAZ_ENE}); d["podil_zavrenych_z_poctu_pct"] = 100 * d["zavřené"] / d.celkem
d.to_csv(f"{TP}/data/zavrena_dle_activity_prehled_energeticky.csv"); ps = ps.drop(index=ENE); N_OST = int(d.loc["Ostatní odvětví", "celkem"])
MALE = ["Dřevo a nábytek", "Pryž, pneumatiky a plasty", "Textil", "Stavebnictví (obalovny)", "Těžba, koksování a sanace", "Odpady a ostatní"]
sub = ps.drop(index=MALE); mal = ps.loc[MALE][["zavřené", "pokračující", "nové", "celkem"]].sum()
sub.loc["Ostatní (dřevo, textil, pryž, stavebnictví, těžba, odpady)", ["zavřené", "pokračující", "nové", "celkem"]] = mal.values
sub["podil_zavrenych_pct"] = 100 * sub["zavřené"] / sub.celkem; sub = sub.sort_values("celkem", ascending=True)
sub = pd.concat([sub[sub.index.str.startswith("Ostatní (")], sub[~sub.index.str.startswith("Ostatní (")]])
main = d.drop(index="Ostatní odvětví").rename(columns={"podil_zavrenych_z_poctu_pct": "podil_zavrenych_pct"}).sort_values("celkem", ascending=True)
main = d.rename(columns={"podil_zavrenych_z_poctu_pct": "podil_zavrenych_pct"}).sort_values("celkem", ascending=True)
main = pd.concat([main.loc[["Ostatní odvětví"]], main.drop(index="Ostatní odvětví")])
rows = [(i, r, True) for i, r in main.iterrows()]
NR = len(rows); fig = plt.figure(figsize=(6.9, 4.8), dpi=300); ax = fig.add_axes([0.40, 0.20, 0.55, 0.61])
for s_ in ["top", "right", "left"]: ax.spines[s_].set_visible(False)
ax.spines["bottom"].set_color(INK2); ax.tick_params(colors=INK2, labelsize=7.2, length=0); ax.xaxis.grid(True, color=GRID, lw=0.8); ax.set_axisbelow(True)
nm = {"Ostatní minerály (keramika, cihly, minerální vlna, sádra)": "Ostatní minerály (keramika, cihly…)"}
ylab = []; first = {"zavřené": True}
for k, (nme, r, top) in enumerate(rows):
    ylab.append(nme if r is not None else "")
    if r is None:
        ax.text(0, k, f"Ostatní odvětví ({N_OST} zařízení) rozdělené podle činnosti firem:", ha="left", va="center", fontsize=7.4, color=INK, fontweight="bold"); continue
    l = 0
    for col, c in [("zavřené", ZAV), ("pokračující", POK), ("nové", NOVA)]:
        v = r[col]
        if v > 0:
            ax.barh(k, v, 0.62, left=l, color=c, edgecolor="white", lw=1.2, label=("emise klesly na nulu" if col == "zavřené" else col) if first.get(col, True) else None); first[col] = False
            if v >= 6: ax.text(l + v / 2, k, str(int(v)), ha="center", va="center", fontsize=6.8, color="white", fontweight="bold")
        l += v
    ax.text(r.celkem + 2, k, f"{int(r.celkem)}  ·  {cz(r.podil_zavrenych_pct)} % s emisemi na nule", va="center", fontsize=6.9, color=INK)
ax.set_yticks(range(NR)); ax.set_yticklabels([nm.get(n, n) if rows[i][1] is not None else "" for i, n in enumerate(ylab)], fontsize=7.0, color=INK)
for lbl, (n_, r_, top) in zip(ax.get_yticklabels(), rows):
    if r_ is not None and not top: lbl.set_color(INK2)
ax.set_xlim(0, 290); ax.set_xticks([0, 50, 100, 150]); ax.set_ylim(-0.6, NR - 0.4)
fig.text(0.0, 0.99, "Zařízení, jejichž emise klesly na nulu, podle Activity", fontsize=9.6, fontweight="bold", color=INK, va="top")
fig.text(0.0, 0.955, f"Počet zařízení v EU ETS1 v ČR podle Real Activity a stavu 2013 → 2025 (celkem {int(d.celkem.sum())}, u {int(d['zavřené'].sum())} z nich emise klesly na nulu).", fontsize=7.6, color=INK2, va="top")
h, lb = ax.get_legend_handles_labels(); fig.legend(h, lb, loc="upper left", bbox_to_anchor=(0.40, 0.935), ncol=3, frameon=False, fontsize=7.2)
fig.text(0.0, 0.005, "Zdroj: EUTL (extrakce 1. 4. 2026); Real Activity z listu Activity; výpočet autorů (08_zavrena_dle_activity.py,\n09_graf_zavrena_activity.py).\nEnergetický průmysl = Real Activity „Výroba elektřiny a tepla“ + firmy s teplem, energetickými službami a plynem\n(z „ostatního odvětví“, zařazeno ručně podle činnosti firmy; 11_ostatni_odvetvi_podsektory.py).\nEmise klesly na nulu = zařízení přestalo v EUTL hlásit emise (neznamená zavření firmy), plus ručně Liberty Ostrava (ID 73, 410) a Vřesová (ID 117). Rok 2025 je předběžný.", fontsize=6.0, color=INK2, va="bottom", linespacing=1.4)
fig.savefig(f"{TP}/grafy/g6_zavrena_dle_activity.png", dpi=300, facecolor="white"); fig.savefig(f"{TP}/grafy/g6_zavrena_dle_activity.svg", facecolor="white")
