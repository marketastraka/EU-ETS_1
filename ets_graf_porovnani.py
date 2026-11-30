# -*- coding: utf-8 -*-
"""Dva grafy vedle sebe: všechna stacionární zařízení vs. jen průmysl (bez činností 1 a 20 = spalování paliv).
Spuštění: python ets_graf_porovnani.py souhrn_vse.csv souhrn_bez_spalovani.csv vystup_prefix"""
import sys
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.argv = [sys.argv[0], "x"] + sys.argv[1:]   # modul ets_staty_rozklad čte argv při importu
import ets_staty_rozklad as m
a_csv, b_csv, pref = sys.argv[2:5]
A = pd.read_csv(a_csv).set_index("stat"); B = pd.read_csv(b_csv).set_index("stat")
ok = [s for s in A.index if s in B.index and s != "GB" and A.loc[s, "emise_2013_Mt"] > 0.05 and B.loc[s, "emise_2013_Mt"] > 0.05]
COLS = [("pokracujici", "Pokračující zařízení (skutečné snižování)", m.COL["pokracujici"]), ("zavrena", "Zavřená zařízení", m.COL["zavrena"]),
        ("mimo", "Mimo rozsah ETS", "#9a9a9a"), ("nova", "Nová zařízení", m.COL["nova"])]

def vals(S, pct):
    d = S.loc[ok].copy()
    f = (lambda k: 100 * d[f"{k}_Mt"] / d["emise_2013_Mt"]) if pct else (lambda k: d[f"{k}_Mt"])
    out = pd.DataFrame({k: f(k) for k in ["pokracujici", "zavrena", "nova"]})
    out["mimo"] = f("mimo_rozsah") + f("nejasne")
    out["celk"] = -(100 * d["pokles_pct"] / 100 if pct else d["pokles_Mt"])
    return out

def kresli(ax, v, order, ttl, lab_years, unit):
    y = np.arange(len(order))[::-1]
    v = v.loc[order]
    pos_b = np.zeros(len(order)); neg_b = np.zeros(len(order))
    for key, lab, col in COLS:
        x = v[key].values
        ax.barh(y, x, left=np.where(x >= 0, pos_b, neg_b), color=col, height=0.72, edgecolor="white", linewidth=0.6, zorder=3, label=lab)
        pos_b += np.where(x >= 0, x, 0); neg_b += np.where(x < 0, x, 0)
    ax.plot(v["celk"].values, y, ls="none", marker="D", ms=5, color=m.INK, mfc="white", mew=1.3, zorder=5, label="Čistá změna")
    ax.axvline(0, color=m.INK2, lw=1); ax.grid(axis="x", color=m.GRID, lw=0.8); ax.set_axisbelow(True)
    for s_ in ("top", "right", "left"):
        ax.spines[s_].set_visible(False)
    ax.tick_params(colors=m.INK2, length=0, labelsize=9.5)
    ax.set_yticks(y); ax.set_yticklabels([s + (f" ({lab_years[s]})" if lab_years[s] != 2025 else "") for s in order], fontsize=10)
    ax.set_title(ttl, loc="left", fontsize=12.5, color=m.INK, pad=10)
    ax.set_xlabel(f"Změna 2013 → poslední rok, {unit}", color=m.INK2, fontsize=10)

def graf(pct):
    va, vb = vals(A, pct), vals(B, pct)
    order = list(va.sort_values("celk").index)       # stejné pořadí států v obou panelech (podle všech zařízení)
    n = len(order); H = 0.30 * n + 3.8
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(17, H), dpi=100, sharey=True)
    fig.subplots_adjust(left=0.05, right=0.985, top=1 - 1.3 / H, bottom=2.0 / H, wspace=0.08)
    unit = "% emisí roku 2013" if pct else "Mt CO₂e"
    ly = lambda S: {s: int(S.loc[s, "posledni_rok"]) for s in order}
    kresli(ax1, va, order, "Všechna stacionární zařízení", ly(A), unit)
    kresli(ax2, vb, order, "Jen průmysl (bez elektráren a tepláren)", ly(B), unit)
    ax2.tick_params(labelleft=False)
    h, l = ax1.get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", bbox_to_anchor=(0.5, 0.045), ncol=5, frameon=False, fontsize=10, labelcolor=m.INK2)
    fig.text(0.015, 1 - 0.25 / H, "Z čeho se skládá pokles emisí v EU ETS1 po státech", fontsize=18, fontweight="bold", color=m.INK, va="top")
    fig.text(0.015, 0.012, "Zdroj: EU ETS / EUTL, verified emissions 2025 (extrakce 1. 4. 2026), vlastní výpočet. Stacionární zařízení; rok 2025 je předběžný (u řady států chybí hlášení).\n"
             "Pravý graf: vyřazena činnost „spalování paliv“ (kódy 1 a 20), tj. elektrárny, teplárny a průmyslové kotelny; procenta jsou z emisí roku 2013 bez těchto zařízení. "
             "Zavřená = emise 0/chybí nebo < 5 % předchozího roku. Stejné pořadí států v obou grafech.",
             fontsize=8.8, color=m.INK2, va="bottom", linespacing=1.5)
    for ext, kw in (("png", dict(dpi=220)), ("svg", {})):
        fig.savefig(f"{pref}_{'pct' if pct else 'Mt'}.{ext}", facecolor="white", **kw)
    plt.close(fig)
graf(True); graf(False)
print("hotovo", len(ok), "států")
