"""Embodied (manufacturing) and operational water of one AI accelerator."""
from pathlib import Path
import json
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[1]
WAFER_D = 300.0  # mm

def dies_per_wafer(area_mm2, d=WAFER_D):
    """Gross dies per wafer (de Vries 2005, eq. with edge loss term)."""
    return np.pi * (d / 2) ** 2 / area_mm2 - np.pi * d / np.sqrt(2 * area_mm2)

def murphy_yield(area_mm2, d0_cm2):
    ad = area_mm2 / 100.0 * d0_cm2
    return ((1 - np.exp(-ad)) / ad) ** 2

def load_inputs():
    inv = pd.read_csv(ROOT / "inputs/accelerators.csv")
    par = pd.read_csv(ROOT / "inputs/params.csv").set_index("name")
    sites = pd.read_csv(ROOT / "results/site_stress.csv").set_index("site_id")
    grid = pd.read_csv(ROOT / "results/grid_water.csv").set_index("region")
    mk = pd.read_csv(ROOT / "inputs/macknick2012_consumption.csv")
    cool = pd.read_csv(ROOT / "inputs/cooling_archetypes.csv").set_index("archetype")
    return inv, par, sites, grid, mk, cool

def q_interp(q, lo, med, hi):
    """Piecewise-linear map of q in [0,1] onto lo-med-hi (q=0.5 gives the median)."""
    q = np.asarray(q)
    return np.where(q < 0.5, lo + (med - lo) * q / 0.5, med + (hi - med) * (q - 0.5) / 0.5)

def ewif(region, grid, p, hydro=True):
    """Consumptive water intensity of electricity in a grid region (L/kWh) for parameter draw p."""
    g = grid.loc[region]
    fw = g.fw_min + (g.fw_max - g.fw_min) * p["fw_q"]
    th = q_interp(p["grid_q"], g.thermal_tower_min, g.thermal_tower_median, g.thermal_tower_max)
    nt = q_interp(p["grid_q"], g.nonthermal_min, g.nonthermal_median, g.nonthermal_max)
    hy = q_interp(p["grid_q"], g.hydro_min, g.hydro_median, g.hydro_max) if hydro else 0.0
    return fw * th + nt + hy

def embodied(acc, inv, sites, grid, p, hydro=True):
    """Return dict of component volumes (L) for accelerator `acc` under parameter draw p (arrays allowed)."""
    rows = inv[inv.accelerator == acc]
    out = {}
    for comp in ("logic", "hbm", "interposer"):
        out[f"{comp}_withdrawal"] = 0.0; out[f"{comp}_direct_cons"] = 0.0
        out[f"{comp}_indirect_cons"] = 0.0; out[f"{comp}_scarcity"] = 0.0
    for _, r in rows.iterrows():
        qa = p["int_q"] if r.component == "interposer" else p["area_q"]
        area = r.area_lo + (r.area_hi - r.area_lo) * qa
        dpw = dies_per_wafer(area)
        if r.component == "logic":
            w_wafer = p["w_tsmc"] * p["m_logic"] * 1000.0  # L
            y = murphy_yield(area, p["d0"]); kwh_m3 = p["kwh_m3_logic"]
        elif r.component == "interposer":
            w_wafer = p["w_tsmc"] * p["m_int"] * 1000.0
            y = p["y_int"]; kwh_m3 = p["kwh_m3_logic"]
        else:  # hbm core or base die
            w_wafer = p["w_tsmc"] * p["k_dram"] * 1000.0
            y = p["y_dram"] * p["y_stack"]; kwh_m3 = p["kwh_m3_dram"]
        n = r["count"]
        withdrawal = n * w_wafer / (dpw * y)
        direct = withdrawal * p["c_cons"]
        indirect = (withdrawal / 1000.0) * kwh_m3 * ewif(r.grid_region, grid, p, hydro)  # L
        cf_site = sites.loc[r.fab_site, "CF_annual_nonagri"]
        cf_grid = grid.loc[r.grid_region, "aware_region_nonagri"]
        comp = "hbm" if r.component.startswith("hbm") else r.component
        out[f"{comp}_withdrawal"] = out[f"{comp}_withdrawal"] + withdrawal
        out[f"{comp}_direct_cons"] = out[f"{comp}_direct_cons"] + direct
        out[f"{comp}_indirect_cons"] = out[f"{comp}_indirect_cons"] + indirect
        out[f"{comp}_scarcity"] = out[f"{comp}_scarcity"] + direct * cf_site + indirect * cf_grid
    for k in ("withdrawal", "direct_cons", "indirect_cons", "scarcity"):
        out[f"total_{k}"] = sum(out[f"{c}_{k}"] for c in ("logic", "hbm", "interposer"))
    out["total_cons"] = out["total_direct_cons"] + out["total_indirect_cons"]
    return out

def operational(tdp_w, dc_site, region, archetype, sites, grid, cool, p, hydro=True):
    """Lifetime operational consumption (L) and scarcity-weighted volume (m3 world-eq expressed in L)."""
    e_it = tdp_w / 1000.0 * p["duty"] * 8760.0 * p["life"]  # kWh at the accelerator
    wue = cool.loc[archetype, "wue_lo"] + (cool.loc[archetype, "wue_hi"] - cool.loc[archetype, "wue_lo"]) * p["wue_q"]
    onsite = e_it * wue
    offsite = e_it * p["pue"] * ewif(region, grid, p, hydro)
    cf_site = sites.loc[dc_site, "CF_annual_nonagri"]; cf_grid = grid.loc[region, "aware_region_nonagri"]
    return {"e_it_kwh": e_it, "onsite": onsite, "offsite": offsite, "cons": onsite + offsite,
            "scarcity": onsite * cf_site + offsite * cf_grid}
