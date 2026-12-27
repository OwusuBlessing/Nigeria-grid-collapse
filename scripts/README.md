# Scripts

Each script calls code in `src/grid_collapse` and saves the output. Run them in order.

1. `01_build_dataset.py`: raw reports to `data/processed/events.csv`
2. `02_explore.py`: yearly counts, timeline, gaps and simple randomness tests
3. `03_check_method.py`: test the method on **simulated** collapses with known answers
4. `04_fit_models.py`: fit and compare the four models on the real data
5. `05_robustness.py`: repeat with other periods, event definitions and sources
6. `06_build_paper.py`: typeset `reports/paper/paper.md` as a PDF
