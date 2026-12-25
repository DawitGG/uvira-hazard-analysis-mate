# Uvira Hazard Analysis Mate

Environmental Programming, Assignment 6, Vrije Universiteit Brussel (2026-2027).

Team members: Dawit, Andre, Lander, and Brian.

## 1. Project overview
This project analyses the landslide and flash flood event in Uvira (DR Congo)
on 17-04-2020 using remote sensing data. It:

- loads a natural hazard (NH) likelihood map, a slope map and a stream network map,
- creates and exports a binary affected-area map,
- separates landslide and flash flood areas and exports both maps,
- plots daily spatially averaged rainfall,
- calculates X-day rainfall statistics before or after a chosen date,
- exports the 1-, 2-, and 3-day prior/post statistics to a CSV.

## 2. Repository structure
```
├── data/                            # input rasters
├── outputs/                         # generated maps and CSV
├── src/
│   ├── io_utilis.py                 # raster loading helpers
│   ├── hazard_mapping.py            # tasks 3-5
│   ├── rainfall_processing.py       # tasks 6-9
│   ├── plotting.py                  # plotting helpers
│   ├── gui.py                       # optional GUI
│   └── natural_hazard_analysis.ipynb
└── README.md
```

## 3. Installation

```bash
git clone https://github.com/DawitGG/uvira-hazard-analysis-mate.git
cd uvira-hazard-analysis-mate
conda create --name uvira-env --channel conda-forge python=3.14 numpy pandas matplotlib rasterio scipy jupyter
conda activate uvira-env
```

## 4. Data

Place the supplied data in a `data/` folder with this layout:

- `Natural_hazard_image/`: NH likelihood map (0-1, 30 m)
- `Rainfall_images/`: daily rainfall .tif files
- `Land_surface_data/`: slope and stream network maps (30 m)
