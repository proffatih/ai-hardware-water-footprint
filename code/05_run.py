"""Monte Carlo propagation and Sobol' indices. Seed fixed; every number in the
manuscript is read from the JSON/CSV files written here."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
import model as m
from SALib.sample import sobol as sobol_sample
from SALib.analyze import sobol as sobol_analyze

ROOT = m.ROOT; RES = ROOT / "results"
inv, par, sites, grid, mk, cool = m.load_inputs()
DC = {"US_ASHBURN": "VA", "US_PHOENIX": "AZ", "US_COUNCILBLUFFS": "IA", "IE_DUBLIN": "IRL",
      "SG_SINGAPORE": "SGP", "FI_HAMINA": "FIN", "TW_CHANGHUA": "TWN"}
ACCS = list(dict.fromkeys(inv.accelerator))
TDP = inv.groupby("accelerator").tdp_w.first()
N = 20000
rng = np.random.default_rng(20261128)
P = {k: rng.uniform(r.lo, r.hi, N) for k, r in par.iterrows()}

def q(a): return {"median": float(np.median(a)), "p05": float(np.percentile(a, 5)), "p95": float(np.percentile(a, 95))}

emb, opr, rows = {}, {}, []
for a in ACCS:
    e = m.embodied(a, inv, sites, grid, P); emb[a] = e
    for site, reg in DC.items():
        for arch in cool.index:
            o = m.operational(TDP[a], site, reg, arch, sites, grid, cool, P)
            share_vol = e["total_cons"] / (e["total_cons"] + o["cons"])
            share_sc = e["total_scarcity"] / (e["total_scarcity"] + o["scarcity"])
            months = e["total_cons"] / (o["cons"] / (P["life"] * 12.0))
            rows.append({"accelerator": a, "site": site, "region": reg, "archetype": arch,
                         **{f"op_cons_{k}": v for k, v in q(o["cons"]).items()},
                         **{f"share_vol_{k}": v for k, v in q(share_vol).items()},
                         **{f"share_scarcity_{k}": v for k, v in q(share_sc).items()},
                         **{f"breakeven_months_{k}": v for k, v in q(months).items()}})
pd.DataFrame(rows).to_csv(RES / "embodied_vs_operational.csv", index=False)

# Sensitivity: hydropower reservoir evaporation not allocated to electricity (both life-cycle stages)
rows_h = []
for a in ACCS:
    e = m.embodied(a, inv, sites, grid, P, hydro=False)
    for site, reg in DC.items():
        for arch in cool.index:
            o = m.operational(TDP[a], site, reg, arch, sites, grid, cool, P, hydro=False)
            rows_h.append({"accelerator": a, "site": site, "archetype": arch,
                           **{f"share_vol_{k}": v for k, v in q(e["total_cons"] / (e["total_cons"] + o["cons"])).items()},
                           **{f"share_scarcity_{k}": v for k, v in q(e["total_scarcity"] / (e["total_scarcity"] + o["scarcity"])).items()}})
pd.DataFrame(rows_h).to_csv(RES / "embodied_vs_operational_nohydro.csv", index=False)

summary = {}
for a, e in emb.items():
    s = {k: q(v) for k, v in e.items()}
    hbm_gb = (lambda d: (d["count"] * d.die_gbit / 8).sum())(inv[(inv.accelerator == a) & (inv.component == "hbm_core")])
    logic_area = (lambda d: (d["count"] * (d.area_lo + d.area_hi) / 2).sum())(inv[(inv.accelerator == a) & (inv.component == "logic")])
    s["hbm_capacity_gb_physical"] = float(hbm_gb)
    s["hbm_withdrawal_L_per_GB"] = q(e["hbm_withdrawal"] / hbm_gb)
    s["hbm_cons_L_per_GB"] = q((e["hbm_direct_cons"] + e["hbm_indirect_cons"]) / hbm_gb)
    s["logic_withdrawal_L_per_cm2"] = q(e["logic_withdrawal"] / (logic_area / 100.0))
    s["hbm_share_of_withdrawal"] = q(e["hbm_withdrawal"] / e["total_withdrawal"])
    s["indirect_share_of_cons"] = q(e["total_indirect_cons"] / e["total_cons"])
    s["tdp_w"] = float(TDP[a])
    summary[a] = s
json.dump(summary, open(RES / "embodied_summary.json", "w"), indent=1)

# Sobol' indices (Saltelli/Jansen) for embodied consumption and embodied share (Ashburn, average cooling)
names = list(par.index)
prob = {"num_vars": len(names), "names": names, "bounds": [[par.loc[n, "lo"], par.loc[n, "hi"]] for n in names]}
X = sobol_sample.sample(prob, 2 ** 13, calc_second_order=False, seed=7)
PX = {n: X[:, i] for i, n in enumerate(names)}
sob = {}
for a in [x for x in ("H100 SXM5", "B200") if x in ACCS]:
    e = m.embodied(a, inv, sites, grid, PX)
    o = m.operational(TDP[a], "US_ASHBURN", "VA", "average", sites, grid, cool, PX)
    for lab, Y in (("embodied_cons", e["total_cons"]), ("embodied_share_vol", e["total_cons"] / (e["total_cons"] + o["cons"]))):
        Si = sobol_analyze.analyze(prob, np.asarray(Y, float), calc_second_order=False, seed=7)
        sob[f"{a}|{lab}"] = {n: {"S1": float(Si["S1"][i]), "ST": float(Si["ST"][i]), "ST_conf": float(Si["ST_conf"][i])} for i, n in enumerate(names)}
json.dump(sob, open(RES / "sobol.json", "w"), indent=1)
for a in ACCS:
    s = summary[a]
    print(f"{a:12s} withdrawal {s['total_withdrawal']['median']:8.0f} L [{s['total_withdrawal']['p05']:.0f}-{s['total_withdrawal']['p95']:.0f}]  cons {s['total_cons']['median']:6.0f} L  HBM share {s['hbm_share_of_withdrawal']['median']:.2f}  HBM {s['hbm_withdrawal_L_per_GB']['median']:.1f} L/GB")
