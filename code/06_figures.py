"""Figures 2-5 from results/ (Figure 1 is the system-boundary schematic in the manuscript, TikZ)."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, str(Path(__file__).parent))
from pro_style import apply, PALETTE
apply(); plt.rcParams.update({"pdf.fonttype": 42, "ps.fonttype": 42, "font.size": 8.5, "axes.labelsize": 8.5,
                              "legend.fontsize": 7.5, "xtick.labelsize": 7.5, "ytick.labelsize": 7.5, "axes.titlesize": 9})
ROOT = Path(__file__).resolve().parents[1]; RES = ROOT / "results"; FIG = ROOT / "figures"; FIG.mkdir(exist_ok=True)
W2 = 7.0  # double-column width (in)
S = json.load(open(RES / "embodied_summary.json"))
ACC = list(S)
SITE_LAB = {"US_ASHBURN": "Ashburn, VA", "US_PHOENIX": "Phoenix, AZ", "US_COUNCILBLUFFS": "Council Bluffs, IA",
            "IE_DUBLIN": "Dublin", "SG_SINGAPORE": "Singapore", "FI_HAMINA": "Hamina", "TW_CHANGHUA": "Changhua"}
def save(fig, name):
    fig.savefig(FIG / f"{name}.pdf"); fig.savefig(FIG / f"{name}.png", dpi=300); plt.close(fig)
def panel(ax, s): ax.set_title(s, loc="left", fontweight="bold")

# Fig 2: embodied water by component (withdrawal) and consumption split (direct vs electricity)
fig, axs = plt.subplots(1, 2, figsize=(W2, 2.9))
x = np.arange(len(ACC)); bottom = np.zeros(len(ACC))
for comp, col, lab in (("logic", PALETTE[0], "Logic dies"), ("hbm", PALETTE[1], "HBM stacks"), ("interposer", PALETTE[6], "Interposer")):
    v = np.array([S[a][f"{comp}_withdrawal"]["median"] for a in ACC])
    axs[0].bar(x, v, 0.62, bottom=bottom, color=col, label=lab); bottom += v
lo = np.array([S[a]["total_withdrawal"]["p05"] for a in ACC]); hi = np.array([S[a]["total_withdrawal"]["p95"] for a in ACC])
med = np.array([S[a]["total_withdrawal"]["median"] for a in ACC])
axs[0].errorbar(x, med, yerr=[med - lo, hi - med], fmt="none", ecolor="#1A1A1A", capsize=3, lw=0.9)
axs[0].set_xticks(x, ACC, rotation=20, ha="right"); axs[0].set_ylabel("Fab water withdrawal (L per accelerator)")
axs[0].legend(loc="upper left"); panel(axs[0], "(a) Withdrawal by component")
d = np.array([S[a]["total_direct_cons"]["median"] for a in ACC]); i_ = np.array([S[a]["total_indirect_cons"]["median"] for a in ACC])
axs[1].bar(x, d, 0.62, color=PALETTE[5], label="Direct (fab consumption)")
axs[1].bar(x, i_, 0.62, bottom=d, color=PALETTE[3], label="Indirect (fab electricity)")
lo = np.array([S[a]["total_cons"]["p05"] for a in ACC]); hi = np.array([S[a]["total_cons"]["p95"] for a in ACC]); med = np.array([S[a]["total_cons"]["median"] for a in ACC])
axs[1].errorbar(x, med, yerr=[med - lo, hi - med], fmt="none", ecolor="#1A1A1A", capsize=3, lw=0.9)
axs[1].set_xticks(x, ACC, rotation=20, ha="right"); axs[1].set_ylabel("Consumptive water (L per accelerator)")
axs[1].set_ylim(0, hi.max() * 1.32); axs[1].legend(loc="upper left", ncol=2, columnspacing=1.0); panel(axs[1], "(b) Consumption: direct and electricity")
fig.tight_layout(); save(fig, "Fig2")

# Fig 3: embodied share of life-cycle consumption, volumetric vs scarcity-weighted (H100 and newest accelerator)
E_ = pd.read_csv(RES / "embodied_vs_operational.csv")
pick = [a for a in ("H100 SXM5", "B200") if a in ACC] or ACC[:2]
fig, axs = plt.subplots(1, 2, figsize=(W2, 3.6), sharey=True)
arch = ["dry", "average", "evaporative"]; sites = list(SITE_LAB)
for ax, metric, title in ((axs[0], "share_vol", "(a) Volumetric consumption"), (axs[1], "share_scarcity", "(b) Scarcity-weighted (AWARE 2.0)")):
    for k, a in enumerate(pick):
        for j, ar in enumerate(arch):
            sub = E_[(E_.accelerator == a) & (E_.archetype == ar)].set_index("site").loc[sites]
            yy = np.arange(len(sites)) + (k * 3 + j - 2.5) * 0.12
            ax.errorbar(sub[f"{metric}_median"] * 100, yy, xerr=[(sub[f"{metric}_median"] - sub[f"{metric}_p05"]) * 100, (sub[f"{metric}_p95"] - sub[f"{metric}_median"]) * 100],
                        fmt="o" if k == 0 else "s", ms=3.2, lw=0.8, capsize=0, color=PALETTE[j], mfc=PALETTE[j] if k == 0 else "white",
                        label=f"{a}, {ar}")
    ax.set_xscale("log"); ax.set_xlabel("Embodied share of life-cycle water (%)"); panel(ax, title)
axs[0].set_yticks(np.arange(len(sites)), [SITE_LAB[s] for s in sites]); axs[0].invert_yaxis()
hh, ll = axs[0].get_legend_handles_labels()
fig.legend(hh, ll, loc="lower center", ncol=3, bbox_to_anchor=(0.5, -0.01), columnspacing=1.2)
fig.tight_layout(rect=(0, 0.13, 1, 1)); save(fig, "Fig3")

# Fig 4: water scarcity at fab and data-centre sites: AWARE native (annual, monthly range) vs Aqueduct basin BWS
st = pd.read_csv(RES / "site_stress.csv")
st = st.sort_values(["role", "CF_annual_nonagri"])
fig, axs = plt.subplots(1, 2, figsize=(W2, 3.4), sharey=True)
y = np.arange(len(st)); col = st.role.map({"fab_logic": PALETTE[0], "fab_package": PALETTE[6], "fab_memory": PALETTE[1], "datacenter": PALETTE[2]})
axs[0].hlines(y, st.aware_month_min, st.aware_month_max, color="#BBBBBB", lw=2.2)
axs[0].scatter(st.CF_annual_nonagri, y, c=col, s=18, zorder=3)
axs[0].set_xscale("log"); axs[0].set_xlabel("AWARE 2.0 CF, non-agri. (m$^3$ world-eq./m$^3$)")
axs[0].axvline(1, color="#1A1A1A", lw=0.6, ls=":"); panel(axs[0], "(a) Basin-resolved AWARE 2.0")
axs[1].hlines(y, st.bws_month_min, st.bws_month_max, color="#BBBBBB", lw=2.2)
axs[1].scatter(st.bws_raw, y, c=col, s=18, zorder=3)
axs[1].set_xscale("log"); axs[1].set_xlabel("Baseline water stress (ratio)")
for v in (0.1, 0.2, 0.4, 0.8): axs[1].axvline(v, color="#1A1A1A", lw=0.5, ls=":")
panel(axs[1], "(b) Aqueduct 4.0 sub-basin")
lab4 = [(f"{o} {n}" if isinstance(o, str) and o else n) for o, n in zip(st.operator, st.name.str.replace(r" \(.*\)", "", regex=True))]
axs[0].set_yticks(y, lab4); 
from matplotlib.lines import Line2D
h = [Line2D([], [], marker="o", ls="", color=c, label=l) for c, l in ((PALETTE[0], "Logic fab"), (PALETTE[6], "Packaging"), (PALETTE[1], "Memory fab"), (PALETTE[2], "Data centre"))]
axs[1].legend(handles=h, loc="lower right")
fig.tight_layout(); save(fig, "Fig4")

# Fig 5: Sobol total-order indices
LAB = {"k_dram": "DRAM wafer water (k_dram)", "duty": "Duty factor", "grid_q": "Power-plant factors", "c_cons": "Fab consumption ratio",
       "fw_q": "Freshwater-cooled share", "y_stack": "HBM stack yield", "d0": "Logic defect density", "life": "Service life",
       "m_logic": "Leading-edge multiplier", "area_q": "Die area (range)", "int_q": "Interposer area", "pue": "PUE", "wue_q": "Site WUE",
       "y_dram": "DRAM die yield", "w_tsmc": "TSMC water per wafer", "m_int": "Interposer wafer factor", "y_int": "Interposer yield",
       "kwh_m3_dram": "DRAM fab kWh per m$^3$", "kwh_m3_logic": "Logic fab kWh per m$^3$"}
sob = json.load(open(RES / "sobol.json"))
keys = list(sob); names = list(next(iter(sob.values())))
fig, axs = plt.subplots(1, len(keys), figsize=(W2, 3.0), sharey=True)
axs = np.atleast_1d(axs)
order = np.argsort([-np.mean([sob[k][n]["ST"] for k in keys]) for n in names]); top = [names[i] for i in order[:10]]
for ax, k in zip(axs, keys):
    st_ = [sob[k][n]["ST"] for n in top]; s1 = [sob[k][n]["S1"] for n in top]
    yy = np.arange(len(top))
    ax.barh(yy, st_, 0.6, color=PALETTE[0], label="Total order $S_T$"); ax.barh(yy, s1, 0.3, color=PALETTE[3], label="First order $S_1$")
    a, lab = k.split("|"); ax.set_title(f"{a}\n" + {"embodied_cons": "embodied consumption", "embodied_share_vol": "embodied share"}[lab], fontsize=7.5, loc="left")
    ax.set_xlim(0, 1)
axs[0].set_yticks(np.arange(len(top)), [LAB.get(n, n) for n in top]); axs[0].invert_yaxis(); axs[-1].legend(loc="lower right")
fig.tight_layout(); save(fig, "Fig5")
print("figures written")
