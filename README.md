# Are Nigeria's national grid collapses random?

A point-process analysis of national grid collapses, 2013–2026.

**Status:** the four models are fitted to the collapses with exact dates (2021 to June
2026) and checked against other event rules, sources and periods.

**Paper:** [PDF](reports/paper/paper.pdf) · [Markdown](reports/paper/paper.md) ·
[references](reports/paper/references.bib) (BibTeX, can be imported into Zotero).
This is a working paper and has not been peer reviewed.

## Result so far

For the 26 dated collapses, the simplest model has the lowest AIC:

| Model | AIC above best | Triggered collapses per collapse (alpha) |
|---|---|---|
| Constant Poisson | 0.0 | none |
| Hawkes, constant baseline | 2.6 | 0.09 |
| Time-varying Poisson | 3.8 | none |
| Hawkes, time-varying baseline | 7.0 | 0.07 |

Adding triggering does not improve the fit by more than chance would (p = 0.19). With
26 events this does not rule out weak triggering: in simulations, alpha = 0.2 was
missed about a third of the time.

### The answer depends on what counts as a collapse

| Events included | Number | Best model by AIC | p-value for triggering |
|---|---|---|---|
| NERC, total collapses only | 16 | Constant Poisson | 0.27 |
| **NERC (main analysis)** | 26 | Constant Poisson | 0.19 |
| NERC plus five disputed media events | 31 | Constant Poisson | 0.21 |
| NERC plus three failed restarts | 29 | Hawkes, by 4.7 | 0.002 |
| All reported events | 34 | Hawkes, by 4.7 | 0.002 |

Media reports add eight events that NERC does not count. The five disputed ones, which
the operator called line faults, make no difference. The three failed restarts do:
8 April 2022, 14 September 2023 and 15 October 2024. Each came while the grid was still
being restored from a collapse.

This is partly true by definition, since a failed restart always follows closely on a
collapse. It shows that the grid is fragile during restoration, not that a collapse
raises the risk once the grid has recovered.

### Earlier years were bunched

Monthly counts for 2013–2020 are more bunched than chance, even with a separate rate
for each year (index 1.53, p = 0.001). Those for 2021–2025 are not (0.97, p = 0.52).
This may only reflect fewer events: thinned to the recent rate, the earlier bunching
would be detected just 28% of the time.

## First look

NERC recorded 151 collapses from 2013 to 2025. Exact dates are available for the 26
collapses from 2021 to June 2026.

![Collapses per year](reports/figures/yearly_counts.png)

- Monthly counts are far more bunched than a constant-rate random process would give
  (dispersion index 1.98, where about 1 is random).
- Some bunching remains after allowing each year its own rate (index 1.31, p = 0.006).
  This does not show that one collapse triggers another: risk can also change within
  a year.

## Question

Do grid collapses happen at random, or does one collapse raise the risk of another?
Collapses can also bunch together because some periods were simply worse than others,
so we compare four models:

| Model | What it says |
|---|---|
| Constant Poisson | Random, with the same risk throughout |
| Time-varying Poisson | Random, but the risk changes over time |
| Hawkes, constant baseline | Each collapse raises short-term risk |
| Hawkes, time-varying baseline | Both effects |

We also check whether the conclusion depends on the source, because official (NERC)
and media counts disagree.

## Layout

| Folder | Job |
|---|---|
| `data/` | Raw reports and the event table built from them ([details](data/README.md)) |
| `src/grid_collapse/data/` | Load, validate and merge reports |
| `src/grid_collapse/models/` | Model definitions and likelihood |
| `src/grid_collapse/analysis/` | Fitting, simulation, comparison and checks |
| `scripts/` | Numbered steps that run the analysis in order |
| `tests/` | Tests, mirroring `src/` |
| `reports/` | Paper, generated results and figures |

Data code knows nothing about models, models never read files, and plots never
calculate results.

## Setup

Requires [uv](https://docs.astral.sh/uv/).

```bash
uv sync
uv run pytest
uv run ruff check .
```

Then run the numbered scripts in order:

```bash
uv run python scripts/01_build_dataset.py
uv run python scripts/02_explore.py
uv run python scripts/03_check_method.py  # simulated data only
uv run python scripts/04_fit_models.py
uv run python scripts/05_robustness.py
uv run --group paper python scripts/06_build_paper.py
```

## Licence

- **Code:** [MIT](LICENSE)
- **Paper, figures and compiled data:** [CC BY 4.0](LICENSE-CC-BY-4.0.txt). The linked
  NERC reports and news articles belong to their publishers.
- **Citation style** (`reports/paper/apa.csl`): from the Citation Style Language
  project, CC BY-SA 3.0
