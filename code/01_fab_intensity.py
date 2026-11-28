"""Fab water intensities from company disclosures.
Every value in inputs/fab_disclosures.csv is checked against the text of the source PDF
(converted with pdftotext -layout) before use; the script stops if a value is not found."""
import json, re, sys
from pathlib import Path
import pandas as pd
ROOT = Path(__file__).resolve().parents[1]
RAW, RES = ROOT / "raw", ROOT / "results"
d = pd.read_csv(ROOT / "inputs/fab_disclosures.csv")
missing = []
for _, r in d.iterrows():
    txt = (RAW / r.source_file).read_text(errors="ignore")
    m = str(r.match_text)
    ok = re.search(m[3:], txt) if m.startswith("re:") else (m in txt)
    if not ok:
        missing.append((r.company, r.year, r.metric, r.match_text))
if missing:
    sys.exit(f"provenance check failed: {missing}")

tsmc_ren = d[(d.company == "TSMC") & d.metric.str.startswith("renewable")].set_index("metric").value
tsmc_elec_gwh_2024 = tsmc_ren["renewable_electricity"] / (tsmc_ren["renewable_share"] / 100)
d_main = d[~d.metric.str.startswith("renewable")]
t = d_main[d_main.company == "TSMC"].pivot(index="year", columns="metric", values="value")
t.index = t.index.astype(int)
t["m3_per_wafer"] = t.total_water_usage / (t.wafer_shipments * 1e6)
t["implied_layers"] = t.m3_per_wafer * 1000 / t.unit_water

ratios = []
for c in ["SK hynix", "Micron"]:
    s = d_main[d_main.company == c].pivot(index="year", columns="metric", values="value")
    for y, r in s.iterrows():
        ratios.append({"company": c, "year": str(y), "consumption_over_withdrawal": r.consumption / r.withdrawal})
ratios = pd.DataFrame(ratios)
skh = d_main[d_main.company == "SK hynix"].pivot(index="year", columns="metric", values="value")
skh_kwh_per_m3 = (skh.electricity * 1e6 / (skh.withdrawal * 1e3))
out = {
    "tsmc": {str(y): {k: float(v) for k, v in r.items()} for y, r in t.iterrows()},
    "consumption_ratio": ratios.to_dict("records"),
    "consumption_ratio_min": float(ratios.consumption_over_withdrawal.min()),
    "consumption_ratio_max": float(ratios.consumption_over_withdrawal.max()),
    "tsmc_electricity_gwh_2024": float(tsmc_elec_gwh_2024),
    "tsmc_kwh_per_wafer_2024": float(tsmc_elec_gwh_2024 * 1e6 / (t.loc[2024, "wafer_shipments"] * 1e6)),
    "tsmc_kwh_per_m3_2024": float(tsmc_elec_gwh_2024 * 1e6 / t.loc[2024, "total_water_usage"]),
    "skhynix_kwh_per_m3": {str(k): float(v) for k, v in skh_kwh_per_m3.items()},
    "tsmc_m3_per_wafer_2024": float(t.loc[2024, "m3_per_wafer"]),
    "tsmc_m3_per_wafer_min": float(t.m3_per_wafer.min()),
    "tsmc_m3_per_wafer_max": float(t.m3_per_wafer.max()),
}
RES.mkdir(exist_ok=True)
json.dump(out, open(RES / "fab_intensity.json", "w"), indent=2)
print(t.round(3).to_string()); print(ratios.round(3).to_string())
print({k: (round(v, 1) if isinstance(v, float) else v) for k, v in out.items() if "kwh" in k or "electricity" in k})
