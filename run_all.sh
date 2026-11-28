#!/usr/bin/env bash
# Reproduces every result and figure. First run: bash code/00_fetch_data.sh ; pip install -r requirements.txt
set -e
cd "$(dirname "$0")"
PY=${PY:-python3}
mkdir -p results figures
$PY code/01_fab_intensity.py
$PY code/02_basin_stress.py
$PY code/03_grid_water.py
$PY code/05_run.py
$PY code/06_figures.py
$PY code/16_fig1_schematic.py
