"""ČR: co firmy 'doplatily' (verified - allocated) x cena vs co ČR dostala (národní aukce + Modernizační fond).
Použití: python cz_zaplatila_vs_dostala.py [xlsx_emise] [eex_revenue_csv] [vystup]
Vše stacionární zařízení ČR (bez letectví); free = ALLOCATION + ALLOCATION_RESERVE + ALLOCATION_TRANSITIONAL.
Cena = vážený průměr clearing price aukcí EUA za rok (váha = objem aukce)."""
import sys, pandas as pd, numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

XLSX = sys.argv[1] if len(sys.argv) > 1 else "../data/raw/verified_emissions_2025_en.xlsx"
EEX  = sys.argv[2] if len(sys.argv) > 2 else "eu_ets_auctions_wide_revenue_eur.csv"
OUT  = sys.argv[3] if len(sys.argv) > 3 else "../outputs/cz_zaplatila_vs_dostala"
YEARS = range(2013, 2026)

d = pd.read_excel(XLSX, sheet_name="data", header=2)
st = d[(d.REGISTRY_CODE == "CZ") & d.ACCOUNT_TYPE.astype(str).str.startswith("OPERATOR")
       & ~d.MAIN_ACTIVITY_TYPE_CODE.isin([10, 50, 60])]
num = lambda s: pd.to_numeric(s, errors="coerce").fillna(0.0)
col = lambda p, y: num(st[f"{p}_{y}"]).sum() if f"{p}_{y}" in st else 0.0

r = pd.read_csv(EEX, encoding="utf-8-sig")
eua = r[r.certificate == "EUA"]
price = eua.groupby("year").apply(lambda g: (g.auction_price_eur * g.auction_volume_tco2).sum() / g.auction_volume_tco2.sum(), include_groups=False)
nat = r.groupby("year").revenue_eur_CZ.sum() / 1e6          # EUA + EUAA, mil. EUR
mfrev = r.groupby("year").revenue_eur_MF.sum()

MF = {"BG":(14344600,9427107,0),"CZ":(38293205,24241131,129279193),"EE":(6828423,4040189,0),"EL":(0,19431383,0),
 "HR":(7712679,4424968,5146608),"LV":(3537025,1923899,0),"LT":(6312607,3655409,7486240),"HU":(17488622,11158616,4000000),
 "PL":(106626556,65797356,0),"PT":(0,16545534,0),"RO":(29426080,18661823,143617972),"SK":(15056917,9234717,30138100),"SI":(0,3847799,0)}
def mf_share(y):
    w = {k: v[0] + v[2] + (v[1] if y >= 2024 else 0) for k, v in MF.items()}; return w["CZ"] / sum(w.values())
mfpay = {2021:320, 2022:1340, 2023:1848, 2024:1283, 2025:1788}      # schválené výplaty, mil. EUR (aukce/mf_vyplaty_po_statech.csv)

rows = []
for y in YEARS:
    ver = col("VERIFIED_EMISSIONS", y) / 1e6
    fre = sum(col(p, y) for p in ["ALLOCATION", "ALLOCATION_RESERVE", "ALLOCATION_TRANSITIONAL"]) / 1e6
    p = price[y]
    mf = mfrev.get(y, 0) * mf_share(y) / 1e6 if mfrev.get(y, 0) > 0 else 0.0
    rows.append(dict(rok=y, verified_Mt=ver, free_Mt=fre, deficit_Mt=ver - fre, cena_EUR=p,
                     hodnota_emisi_mil=ver * p, hodnota_free_mil=fre * p,
                     doplatek_firem_mil=(ver - fre) * p,
                     narodni_aukce_mil=nat[y], mf_nárok_mil=mf, mf_vyplaty_mil=mfpay.get(y, np.nan)))
t = pd.DataFrame(rows).rename(columns={"mf_nárok_mil": "mf_narok_mil"})
t["dostala_celkem_mil"] = t.narodni_aukce_mil + t.mf_narok_mil
t["saldo_mil"] = t.dostala_celkem_mil - t.doplatek_firem_mil
tot = t.sum(numeric_only=True); tot["rok"] = "Σ"; tot["cena_EUR"] = tot.doplatek_firem_mil / tot.deficit_Mt
t2 = pd.concat([t, pd.DataFrame([tot])], ignore_index=True)
t2.round(2).to_csv(f"{OUT}/cz_zaplatila_vs_dostala.csv", index=False, encoding="utf-8-sig")
print(t2.round(1).to_string(index=False))
# kontroly
assert abs((t.verified_Mt - t.free_Mt - t.deficit_Mt).abs().max()) < 1e-9
assert abs(t.doplatek_firem_mil.sum() - (t.deficit_Mt * t.cena_EUR).sum()) < 1e-6

# ---- graf
BLUE, ORANGE, GREEN, GREY = "#0072B2", "#D55E00", "#009E73", "#999999"
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False})
cs = lambda v, _=None: f"{v:,.0f}".replace(",", " ")
fig, ax = plt.subplots(figsize=(11, 6))
x = np.arange(len(t)); w = 0.38
ax.bar(x - w/2, t.doplatek_firem_mil, w, color=ORANGE, label="Doplatek firem: (verified − allocated) × cena")
ax.bar(x + w/2, t.narodni_aukce_mil, w, color=BLUE, label="ČR: národní výnos z aukcí (EEX)")
ax.bar(x + w/2, t.mf_narok_mil, w, bottom=t.narodni_aukce_mil, color=GREEN, label="ČR: Modernizační fond (odhad nároku)")
ax.axhline(0, color="black", lw=0.8)
ax.set_xticks(x, t.rok.astype(str)); ax.yaxis.set_major_formatter(FuncFormatter(cs))
ax.set_ylabel("mil. EUR (nominálně)")
ax.set_title("Česko: co firmy doplatily za povolenky × co ČR dostala zpět z aukcí a Modernizačního fondu", loc="left", fontsize=12)
ax.legend(frameon=False, loc="upper left")
fig.text(0.01, 0.01, "Stacionární zařízení v ČR; deficit × vážená průměrná cena aukcí EUA. MF = odhad pro rata; Inovační fond není zahrnut. Zdroj: EUTL, EEX, Komise.", fontsize=8, color="#555")
fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(f"{OUT}/cz_zaplatila_vs_dostala.png", dpi=160); plt.close(fig)

# graf 2: saldo kumulativně + cena
fig, ax = plt.subplots(figsize=(11, 5))
ax.bar(x, t.saldo_mil, color=[GREEN if v >= 0 else ORANGE for v in t.saldo_mil])
ax.axhline(0, color="black", lw=0.8); ax.set_xticks(x, t.rok.astype(str)); ax.yaxis.set_major_formatter(FuncFormatter(cs))
ax.set_ylabel("mil. EUR"); ax.set_title("Saldo: (národní aukce + MF) − doplatek firem", loc="left", fontsize=12)
ax2 = ax.twinx(); ax2.plot(x, t.cena_EUR, color=BLUE, marker="o", label="Průměrná cena aukcí (EUR/t, pravá osa)"); ax2.set_ylabel("EUR/t")
ax2.spines["top"].set_visible(False); ax2.legend(frameon=False, loc="upper left")
fig.tight_layout(); fig.savefig(f"{OUT}/cz_saldo_a_cena.png", dpi=160)
