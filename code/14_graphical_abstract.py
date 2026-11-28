"""Graphical abstract (Elsevier: landscape, >=1328x531 px, readable at 13x5 cm) from results/ only."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, str(Path(__file__).parent))
from pro_style import apply, PALETTE
import icons as I
apply(); plt.rcParams.update({"font.size": 10, "axes.titlesize": 11, "xtick.labelsize": 9, "ytick.labelsize": 9, "legend.fontsize": 9})
ROOT = Path(__file__).resolve().parents[1]; RES = ROOT / "results"
S = json.load(open(RES / "embodied_summary.json")); ACC = list(S)
E = pd.read_csv(RES / "embodied_vs_operational.csv")
SITE = {"US_PHOENIX": "Phoenix", "FI_HAMINA": "Hamina", "TW_CHANGHUA": "Changhua", "US_COUNCILBLUFFS": "Council Bluffs", "US_ASHBURN": "Ashburn",
        "IE_DUBLIN": "Dublin", "SG_SINGAPORE": "Singapore"}
fig, axs = plt.subplots(1, 2, figsize=(8.0, 3.6), gridspec_kw={"width_ratios": [1, 1.1]})
x = np.arange(len(ACC)); b = np.zeros(len(ACC))
for comp, col, lab in (("logic", PALETTE[0], "Logic dies"), ("hbm", PALETTE[1], "HBM memory"), ("interposer", PALETTE[6], "Interposer")):
    v = np.array([S[a][f"{comp}_withdrawal"]["median"] for a in ACC]); axs[0].bar(x, v, 0.65, bottom=b, color=col, label=lab); b += v
for i, a in enumerate(ACC):
    sh = S[a]["hbm_withdrawal"]["median"] / S[a]["total_withdrawal"]["median"]
    axs[0].text(i, b[i] + 60, f"{sh:.0%}\nHBM", ha="center", va="bottom", fontsize=8.5, color=PALETTE[1], fontweight="bold")
axs[0].set_xticks(x, [a.replace(" SXM5", "").replace(" SXM4", "").replace(" SXM", "") for a in ACC])
axs[0].set_ylim(0, b.max() * 1.35); axs[0].set_ylabel("Fab water (L per accelerator)")
axs[0].legend(loc="upper left", frameon=False); axs[0].set_title("Memory dominates manufacturing water", loc="left", fontweight="bold")
a = "H100 SXM5" if "H100 SXM5" in ACC else ACC[1]
sub = E[(E.accelerator == a) & (E.archetype == "dry")].set_index("site").loc[list(SITE)]
v = sub.share_scarcity_median.values * 100; y = np.arange(len(SITE))
cols = [PALETTE[1] if s == "SG_SINGAPORE" else PALETTE[0] for s in SITE]
axs[1].barh(y, v, color=cols, height=0.62)
for yi, vi in zip(y, v): axs[1].text(vi + 1.2, yi, (f"{vi:.0f}%" if vi >= 1 else f"{vi:.1f}%"), va="center", fontsize=9)
axs[1].set_yticks(y, list(SITE.values())); axs[1].set_xlim(0, max(v) * 1.22)
axs[1].set_xlabel(f"Manufacturing share of scarcity-weighted\nlife-cycle water, {a.split()[0]}, dry cooling (%)")
axs[1].set_title("Siting decides its weight", loc="left", fontweight="bold")
fig.tight_layout(rect=(0, 0, 1, 0.86))
ov = fig.add_axes([0, 0, 1, 1], zorder=-1); ov.set_xlim(0, 160); ov.set_ylim(0, 72); ov.set_aspect("equal"); ov.axis("off")
# panel (a): water -> fab -> wafer -> accelerator (manufacturing)
I.drop(ov, 21, 65, 5.5); I.fab(ov, 31, 60.8, 8.5); I.wafer(ov, 43, 65, 7.5, color=PALETTE[1]); I.chip(ov, 56, 65, 8.5)
for x0, x1 in ((24.0, 26.2), (36.0, 38.5), (47.5, 51.0)):
    ov.annotate("", xy=(x1, 65), xytext=(x0, 65), arrowprops=dict(arrowstyle="-|>", color="#566573", lw=1.0))
# panel (b): accelerator -> data centre with cooling tower -> water
I.chip(ov, 105, 65, 8.5); I.datacentre(ov, 119, 60.5, 9); I.cooling_tower(ov, 131, 60.5, 8); I.drop(ov, 140, 65, 5.5)
ov.annotate("", xy=(112.5, 65), xytext=(110.0, 65), arrowprops=dict(arrowstyle="-|>", color="#566573", lw=1.0))
out = ROOT / "SUBMISSION" / "graphical_abstract.png"; out.parent.mkdir(exist_ok=True); fig.savefig(out, dpi=300); fig.savefig(out.with_suffix(".pdf")); print(out)
