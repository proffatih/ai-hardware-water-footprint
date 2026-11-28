#!/usr/bin/env bash
# Re-downloads every public input that is not stored in git (about 300 MB) into raw/ and lit/.
# raw/ is a symlink to a directory outside git (large files).
set -e
R="$(cd "$(dirname "$0")/.." && pwd)"
RAW="$R/raw"; LIT="$RAW/../lit"; mkdir -p "$RAW" "$LIT"; cd "$RAW"
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"
# WRI Aqueduct 4.0 (baseline annual/monthly, future projections, sub-basin polygons)
[ -s aqueduct40.zip ] || curl -sL -o aqueduct40.zip https://files.wri.org/aqueduct/aqueduct-4-0-water-risk-data.zip
[ -d Aqueduct40_waterrisk_download_Y2023M07D05 ] || unzip -q aqueduct40.zip
# AWARE 2.0 (Seitfudem et al. 2025), doi:10.5281/zenodo.15133241
for f in AWARE20_Native_CFs_geospatial.gpkg AWARE20_Native_CFs.xlsx AWARE20_Countries_and_Regions.xlsx; do
  [ -s $f ] || curl -s -A "$UA" -L -o $f "https://zenodo.org/api/records/15133241/files/$f/content"; done
# Company disclosures
for y in 2022 2023 2024; do
  [ -s tsmc_ar${y}_e.pdf ] || curl -s -A "$UA" -L -o tsmc_ar${y}_e.pdf "https://investor.tsmc.com/sites/ir/annual-report/${y}/${y}%20Annual%20Report-E.pdf"
  pdftotext -layout tsmc_ar${y}_e.pdf tsmc_ar${y}.txt; done
[ -s skhynix_sr2024_ko.pdf ] || curl -s -A "$UA" -L -o skhynix_sr2024_ko.pdf "https://kind.krx.co.kr/external/2024/07/23/000345/20240723001065/SK%ED%95%98%EC%9D%B4%EB%8B%89%EC%8A%A4%20%EC%A7%80%EC%86%8D%EA%B0%80%EB%8A%A5%EA%B2%BD%EC%98%81%EB%B3%B4%EA%B3%A0%EC%84%9C%202024.pdf"
pdftotext -layout skhynix_sr2024_ko.pdf skh.txt
[ -s micron_sr2026.pdf ] || curl -s -A "$UA" -L -o micron_sr2026.pdf "https://www.micron.com/content/dam/micron/global/public/programs/sustainability/documents/micron-technology-2026-sustainability-report.pdf"
pdftotext -layout micron_sr2026.pdf micron.txt 2>/dev/null
# Electricity generation mixes 2024
[ -s ember_generation_yearly_global.csv ] || curl -s -o ember_generation_yearly_global.csv https://files.ember-energy.org/public-downloads/generation/outputs/release_generation_yearly_global.csv
[ -s eia_annual_generation_state.xls ] || curl -s -A "$UA" -o eia_annual_generation_state.xls https://www.eia.gov/electricity/data/state/annual_generation_state.xls
[ -s eia_annual_generation_state.csv ] || libreoffice --headless --convert-to csv eia_annual_generation_state.xls >/dev/null
# Literature used for factor tables (provenance checks read the text)
cd "$LIT"
[ -s macknick2012.pdf ] || curl -s -A "$UA" -L -o macknick2012.pdf "https://iopscience.iop.org/article/10.1088/1748-9326/7/4/045802/pdf"
pdftotext -layout macknick2012.pdf mk.txt
[ -s lbnl2024.pdf ] || curl -s -A "$UA" -L -o lbnl2024.pdf "https://eta-publications.lbl.gov/sites/default/files/2024-12/us_data_center_energy_usage_report_lbnl-2001637.pdf"
[ -s li2023.pdf ] || curl -s -L -A "$UA" -o li2023.pdf https://arxiv.org/pdf/2304.03271v5
[ -s thirstyflops.pdf ] || curl -s -L -A "$UA" -o thirstyflops.pdf https://arxiv.org/pdf/2510.00471
echo "inputs ready in $RAW"
