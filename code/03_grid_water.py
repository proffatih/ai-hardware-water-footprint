"""Consumptive water intensity of grid electricity (L per kWh) for each region.
2024 generation shares: Ember (countries) and EIA state tables (US).
Technology factors: Macknick et al. (2012), Tables 1-2, checked against the paper text.
Thermal factors are scaled by the share of thermal generation using freshwater
evaporative cooling (region-specific range, an explicit assumption)."""
import json, re, sys
from pathlib import Path
import pandas as pd
ROOT = Path(__file__).resolve().parents[1]
RAW, RES = ROOT / "raw", ROOT / "results"
GAL = 3.785411784 / 1000  # gal/MWh -> L/kWh
mk = pd.read_csv(ROOT / "inputs/macknick2012_consumption.csv")
txt = (ROOT / "raw/../lit/mk.txt").read_text(errors="ignore")
bad = [r.source_category for _, r in mk.iterrows() if not re.search(r.match_text[3:], txt)]
if bad: sys.exit(f"Macknick provenance check failed: {bad}")
for c in ("median", "min", "max"):
    mk[c] = mk[f"{c}_gal_per_MWh"] * GAL
mk = mk.set_index("source_category")

em = pd.read_csv(RAW / "ember_generation_yearly_global.csv", low_memory=False)
em = em[(em.Year == 2024) & (em["Is aggregated source"] == False)]
eia = pd.read_csv(RAW / "eia_annual_generation_state.csv", skiprows=1)
eia.columns = ["year", "state", "producer", "source", "mwh"]
eia["mwh"] = pd.to_numeric(eia.mwh.astype(str).str.replace(",", ""), errors="coerce")
eia["year"] = pd.to_numeric(eia.year, errors="coerce")
eia = eia[(eia.year == 2024) & (eia.producer == "Total Electric Power Industry")]
EIA_MAP = {"Coal": "Coal", "Natural Gas": "Gas", "Nuclear": "Nuclear", "Hydroelectric Conventional": "Hydro",
           "Solar Thermal and Photovoltaic": "Solar", "Wind": "Wind", "Other Biomass": "Bioenergy",
           "Wood and Wood Derived Fuels": "Bioenergy", "Petroleum": "Other fossil", "Geothermal": "Other renewables",
           "Other Gases": "Other fossil"}
reg = pd.read_csv(ROOT / "inputs/grid_regions.csv")
rows = []
for _, r in reg.iterrows():
    if r.source == "ember":
        x = em[em["ISO 3 code"] == r.code].groupby("Electricity source")["Generation (TWh)"].sum()
        x = x[x.index.isin(mk.index)]
    else:
        y = eia[eia.state == r.code].copy(); y["cat"] = y.source.map(EIA_MAP)
        x = y.dropna(subset=["cat"]).groupby("cat").mwh.sum()
    x = x.clip(lower=0); share = x / x.sum()
    rec = {"region": r.region, "fw_min": r.freshwater_cooling_share_min, "fw_max": r.freshwater_cooling_share_max}
    for k, v in share.items(): rec[f"share_{k}"] = float(v)
    for c in ("median", "min", "max"):
        th = sum(share.get(k, 0) * mk.loc[k, c] for k in mk.index if mk.loc[k, "thermal"] == 1)
        nt = sum(share.get(k, 0) * mk.loc[k, c] for k in mk.index if mk.loc[k, "thermal"] == 0 and k != "Hydro")
        rec[f"thermal_tower_{c}"] = th; rec[f"nonthermal_{c}"] = nt
        rec[f"hydro_{c}"] = share.get("Hydro", 0) * mk.loc["Hydro", c]
    fw_mid = (r.freshwater_cooling_share_min + r.freshwater_cooling_share_max) / 2
    rec["ewif_central_excl_hydro"] = fw_mid * rec["thermal_tower_median"] + rec["nonthermal_median"]
    rec["ewif_central_incl_hydro"] = rec["ewif_central_excl_hydro"] + rec["hydro_median"]
    rows.append(rec)
out = pd.DataFrame(rows).fillna(0)
# AWARE 2.0 country/state characterisation factors (non-agricultural, annual) for off-site (electricity) water
aw = pd.read_excel(RAW / "AWARE20_Countries_and_Regions.xlsx", sheet_name="CFs_nonagri")
AW_CODE = {"TWN": "TW", "KOR": "KR", "JPN": "JP", "IRL": "IE", "SGP": "SG", "FIN": "FI", "VA": "US-VA", "AZ": "US-AZ", "IA": "US-IA"}
awm = aw.drop_duplicates("ecoinvent_shortname").set_index("ecoinvent_shortname").Annual
out["aware_region_nonagri"] = out.region.map(lambda r: float(awm[AW_CODE[r]]))
out.to_csv(RES / "grid_water.csv", index=False)
print(out[["region", "share_Coal", "share_Gas", "share_Nuclear", "share_Hydro", "ewif_central_excl_hydro", "ewif_central_incl_hydro", "aware_region_nonagri"]].round(3).to_string())
