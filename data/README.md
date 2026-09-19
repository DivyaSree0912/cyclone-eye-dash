# Data Directory
#
# This directory holds all datasets used by the MoES Cyclone AI Predictor.
# **These files are gitignored and must be downloaded/generated locally.**
#
# ## Directory Structure
#
# ```
# data/
# ├── raw/                  # Unmodified source data (downloaded)
# │   ├── ibtracs/          # IBTrACS CSVs from NCEI
# │   ├── era5/             # ERA5 NetCDF from Copernicus CDS API
# │   └── insat3d/          # INSAT-3D from MOSDAC
# ├── processed/            # Preprocessed, aligned data (generated)
# │   ├── tracks/           # Normalized track sequences (.npy / .pt)
# │   ├── environmental/    # Aligned ERA5 grids (.npy / .pt)
# │   └── satellite/        # Cropped satellite patches (.npy / .pt)
# └── splits/               # Train/val/test split index files (.json)
# ```
#
# ## How to Populate
#
# 1. **IBTrACS**: `python scripts/download_ibtracs.py`
#    - Downloads from NCEI: https://www.ncei.noaa.gov/products/international-best-track-archive
#    - Output: `data/raw/ibtracs/`
#
# 2. **ERA5**: `python scripts/download_era5.py`
#    - Requires CDS API key: https://cds.climate.copernicus.eu/
#    - Set `CDS_API_KEY` in `.env`
#    - Output: `data/raw/era5/`
#
# 3. **INSAT-3D**: `python scripts/download_insat3d.py`
#    - Requires MOSDAC account: https://mosdac.gov.in/
#    - Set `MOSDAC_USERNAME` and `MOSDAC_PASSWORD` in `.env`
#    - Output: `data/raw/insat3d/`
#
# 4. **Preprocessing**: `python scripts/preprocess.py`
#    - Processes raw data into training-ready format
#    - Output: `data/processed/`, `data/splits/`
