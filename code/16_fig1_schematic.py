"""Figure 1: system boundary drawn with vector silhouettes (code/icons.py)."""
import sys
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
sys.path.insert(0, str(Path(__file__).parent))
from pro_style import apply
import icons as I
apply(); plt.rcParams.update({"pdf.fonttype": 42, "ps.fonttype": 42, "font.size": 7.5, "axes.grid": False})
ROOT = Path(__file__).resolve().parents[1]
fig = plt.figure(figsize=(7.0, 3.15)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 100); ax.set_ylim(0, 45); ax.axis("off")
ax.set_aspect("equal")
def box(x0, y0, w, h, lab, ls):
    ax.add_patch(FancyBboxPatch((x0, y0), w, h, boxstyle="round,pad=0,rounding_size=1.2", fc="none", ec="#566573", lw=0.9, ls=ls))
    ax.text(x0 + 1.2, y0 + h - 1.6, lab, fontsize=8, fontweight="bold", va="top", color="#1B2631")
def arrow(x0, y0, x1, y1, c="#566573"):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>", mutation_scale=9, lw=1.0, color=c, shrinkA=0, shrinkB=0))
box(1, 1, 58, 43, "Manufacturing (cradle-to-gate silicon)", "--")
box(62, 1, 37, 43, "Use stage (4.4–5.7 years)", ":")
rows = [(33.5, "#2E5A87", "Logic dies", "TSMC, Tainan / Taichung"), (21.5, "#C44E52", "HBM DRAM dies", "SK hynix, Samsung, Micron"), (9.5, "#7F8C8D", "Silicon interposer", "TSMC CoWoS, Zhunan")]
for y, col, t1, t2 in rows:
    I.fab(ax, 15, y - 3.6, 7.2, color="#34495E")
    I.wafer(ax, 24.5, y, 6.2, color=col)
    I.drop(ax, 5.5, y + 0.2, 4.0)
    ax.text(29, y + 1.2, t1, fontsize=7.8, fontweight="bold", va="center")
    ax.text(29, y - 1.6, t2, fontsize=7, va="center", color="#424949")
    arrow(47.6, y + (0 if y == 21.5 else (1.6 if y > 21.5 else -1.6)), 49.4, 21.5 + (y - 21.5) * 0.25)
    arrow(8.0, y + 0.2, 10.8, y + 0.2, c="#2E86C1")
I.bolt(ax, 21.0, 39.3, 3.0)
ax.text(23.2, 39.3, "fab electricity → grid water", fontsize=6.8, va="center", color="#7D6608")
I.chip(ax, 53.0, 21.5, 7.0)
ax.text(53.0, 15.6, "Accelerator\npackage\n(functional\nunit)", fontsize=7, ha="center", va="top")
arrow(57.2, 21.5, 66.0, 21.5)
I.datacentre(ax, 72.5, 15.0, 11)
ax.text(72.5, 12.8, "Data centre\nduty factor, PUE", fontsize=7, ha="center", va="top")
I.cooling_tower(ax, 88.5, 26.5, 8.5)
I.drop(ax, 95.5, 31.5, 3.6)
ax.text(88.5, 24.8, "On-site water\n(site WUE)", fontsize=7, ha="center", va="top")
I.pylon(ax, 88.5, 7.8, 7.5)
I.drop(ax, 95.5, 11.5, 3.6)
ax.text(88.5, 6.6, "Grid water\n(EWIF)", fontsize=7, ha="center", va="top")
arrow(79.5, 22.5, 84.0, 27.5); arrow(79.5, 18.0, 84.0, 12.5)
ax.text(30, 3.6, "Fab withdrawal → consumption (ratio c)\nScarcity weighting: AWARE 2.0 at each basin", fontsize=6.8, ha="center", va="center", color="#424949", style="italic")
out = ROOT / "figures" / "Fig1.pdf"; fig.savefig(out); fig.savefig(out.with_suffix(".png"), dpi=300); print(out)
