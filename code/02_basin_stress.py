"""Baseline and projected water stress at each site from WRI Aqueduct 4.0.
Points are joined to the Aqueduct sub-basin polygons (baseline_annual layer);
baseline BWS (raw ratio, 0-5 score, category label) and projected water stress
(2030/2050/2080 under optimistic/business-as-usual/pessimistic) are attached."""
import json
from pathlib import Path
import geopandas as gpd, pandas as pd
ROOT = Path(__file__).resolve().parents[1]
AQ = ROOT / "raw/Aqueduct40_waterrisk_download_Y2023M07D05"
s = pd.read_csv(ROOT / "inputs/sites.csv")
pts = gpd.GeoDataFrame(s, geometry=gpd.points_from_xy(s.lon, s.lat), crs="EPSG:4326")
poly = gpd.read_file(AQ / "GDB/Aq40_Y2023D07M05.gdb", layer="baseline_annual",
                     columns=["string_id", "pfaf_id"], engine="pyogrio")
j = gpd.sjoin(pts, poly.to_crs("EPSG:4326"), how="left", predicate="within")
# points on a coastline can fall just outside a polygon: snap to nearest
miss = j.string_id.isna()
if miss.any():
    near = gpd.sjoin_nearest(pts[miss.values].to_crs(3857), poly.to_crs(3857), how="left", distance_col="snap_m")
    for c in ["string_id", "pfaf_id", "snap_m"]:
        j.loc[miss, c] = near[c].values
base = pd.read_csv(AQ / "CVS/Aqueduct40_baseline_annual_y2023m07d05.csv",
                   usecols=["string_id", "bws_raw", "bws_score", "bws_label"])
fut_cols = [f"{sc}{yr}_ws_x_{k}" for sc in ("opt", "bau", "pes") for yr in ("30", "50", "80") for k in ("r", "s")]
fut = pd.read_csv(AQ / "CVS/Aqueduct40_future_annual_y2023m07d05.csv", usecols=["pfaf_id"] + fut_cols)
out = j.drop(columns="geometry").merge(base, on="string_id", how="left")
out["pfaf_id"] = out.pfaf_id.astype("int64")
out = out.merge(fut.drop_duplicates("pfaf_id"), on="pfaf_id", how="left")
# Aqueduct monthly baseline BWS (seasonality)
mon_cols = [f"bws_{m:02d}_raw" for m in range(1, 13)]
mon = pd.read_csv(AQ / "CVS/Aqueduct40_baseline_monthly_y2023m07d05.csv", usecols=["pfaf_id"] + mon_cols)
mon = mon.drop_duplicates("pfaf_id")
mon["bws_month_max"] = mon[mon_cols].max(axis=1)
mon["bws_month_min"] = mon[mon_cols].min(axis=1)
mon["months_bws_ge_0p4"] = (mon[mon_cols] >= 0.4).sum(axis=1)
out = out.merge(mon[["pfaf_id", "bws_month_max", "bws_month_min", "months_bws_ge_0p4"]], on="pfaf_id", how="left")
# AWARE 2.0 native basin characterisation factors (m3 world-eq per m3 consumed)
aw = gpd.read_file(ROOT / "raw/AWARE20_Native_CFs_geospatial.gpkg", engine="pyogrio").to_crs("EPSG:4326")
aw_cols = [c for c in aw.columns if c.startswith("CF_")]
ja = gpd.sjoin(pts, aw, how="left", predicate="within")
m2 = ja.CF_annual_nonagri.isna()
if m2.any():
    na = gpd.sjoin_nearest(pts[m2.values].to_crs(3857), aw.to_crs(3857), how="left", distance_col="aware_snap_m")
    for c in aw_cols + ["aware_snap_m"]:
        ja.loc[m2, c] = na[c].values
ja = ja.drop_duplicates("site_id")
mcols = [c for c in aw_cols if c not in ("CF_annual_unspecified", "CF_annual_agri", "CF_annual_nonagri")]
ja["aware_month_max"] = ja[mcols].max(axis=1); ja["aware_month_min"] = ja[mcols].min(axis=1)
out = out.merge(ja[["site_id", "CF_annual_nonagri", "CF_annual_unspecified", "aware_month_min", "aware_month_max"] + (["aware_snap_m"] if "aware_snap_m" in ja else [])], on="site_id", how="left")
keep = ["site_id", "role", "operator", "name", "country_iso", "pfaf_id", "bws_raw", "bws_score", "bws_label", "bws_month_min", "bws_month_max", "months_bws_ge_0p4",
        "CF_annual_nonagri", "CF_annual_unspecified", "aware_month_min", "aware_month_max"] + fut_cols
keep += [c for c in ("snap_m", "aware_snap_m") if c in out]
out[keep].to_csv(ROOT / "results/site_stress.csv", index=False)
print(out[["site_id", "bws_raw", "bws_month_max", "months_bws_ge_0p4", "CF_annual_nonagri", "aware_month_max", "bau30_ws_x_s", "bau50_ws_x_s"] + [c for c in ("snap_m", "aware_snap_m") if c in out]].round(3).to_string())
