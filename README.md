# Water footprint of AI hardware

Code and data for the manuscript *"Water footprint of AI hardware: memory dominates accelerator manufacturing, and siting decides its weight"* (F. Gül, under review).

The analysis builds a cradle-to-gate inventory of the fabrication water of five data-centre AI accelerators (NVIDIA A100, H100, H200, B200; AMD MI300X): logic dies, high-bandwidth memory (HBM) stacks and silicon interposers. It compares this manufacturing water with the water used over the accelerators' service life at seven data-centre sites under three cooling archetypes, and weights both by basin water scarcity (AWARE 2.0).

## Reproduce

```bash
pip install -r requirements.txt
bash code/00_fetch_data.sh     # downloads the public inputs (~300 MB) into raw/ and lit/
bash run_all.sh                # writes results/ and figures/ (about 40 s)
```

The Monte Carlo seed is fixed, so a fresh run reproduces the files in `results/` exactly.

## What each step does

| Script | Output | Content |
|---|---|---|
| `code/01_fab_intensity.py` | `results/fab_intensity.json` | Fab water and electricity intensities from TSMC, SK hynix and Micron reports. Every value in `inputs/fab_disclosures.csv` is searched for in the text of its source document; the script stops if one is not found. |
| `code/02_basin_stress.py` | `results/site_stress.csv` | WRI Aqueduct 4.0 baseline, monthly and projected water stress, and AWARE 2.0 native-basin factors, for fab and data-centre sites. |
| `code/03_grid_water.py` | `results/grid_water.csv` | Consumptive water intensity of grid electricity (Ember and EIA 2024 generation; Macknick et al. 2012 factors, also checked against the paper text). |
| `code/05_run.py` (with `model.py`) | `results/embodied_summary.json`, `embodied_vs_operational*.csv`, `sobol.json` | Die allocation (dies per wafer, Murphy yield), Monte Carlo (20,000 draws) and Sobol' indices (SALib). |
| `code/06_figures.py` | `figures/Fig2–Fig5` | Data figures of the manuscript. |
| `code/16_fig1_schematic.py`, `code/icons.py` | `figures/Fig1` | System-boundary schematic with vector silhouettes drawn in code (no external artwork). |
| `code/14_graphical_abstract.py` | `SUBMISSION/graphical_abstract.png` | Graphical abstract. |

## Inputs

| File | Content |
|---|---|
| `inputs/fab_disclosures.csv` | Company-disclosed values with the exact text that must appear in the source |
| `inputs/accelerators.csv` | Silicon inventory per accelerator (die counts and areas, HBM configuration, interposer, power, fab site); ranges where a quantity is not disclosed |
| `inputs/inventory_sources.csv` | Sources of the inventory (vendor documents, peer-reviewed papers, secondary analyst sources) |
| `inputs/params.csv` | Monte Carlo parameter ranges and their basis |
| `inputs/sites.csv`, `grid_regions.csv`, `cooling_archetypes.csv`, `macknick2012_consumption.csv` | Sites, grid regions with freshwater-cooling assumptions, cooling archetypes, technology factors |

## Data sources (downloaded by `00_fetch_data.sh`, not redistributed here)

WRI Aqueduct 4.0 (doi:10.46830/writn.23.00061) · AWARE 2.0 (doi:10.5281/zenodo.15133241) · TSMC Annual Reports 2022–2024 · SK hynix Sustainability Report 2024 · Micron Sustainability Report 2026 · Ember yearly electricity data · U.S. EIA state generation tables · Macknick et al. 2012 (doi:10.1088/1748-9326/7/4/045802) · LBNL 2024 U.S. Data Center Energy Usage Report (doi:10.71468/P1WC7Q).

## License

Code and derived tables: MIT (see `LICENSE`). Third-party source documents and datasets remain under their own terms.
