# Scripts

Each script calls code in `src/grid_collapse` and saves the output. They are added as
each stage is built, and run in this order:

1. `01_build_dataset.py`: raw reports to `data/processed/events.csv`
2. `02_explore.py`: timeline, yearly counts and gaps between collapses
3. `03_fit_models.py`: fit and compare the four models
4. `04_robustness.py`: repeat with other event rules and sources
5. `05_make_figures.py`: figures for the paper
