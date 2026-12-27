# Are Nigeria's national grid collapses random?

A point-process analysis of national grid collapses, 2013–2026.

**Status:** project set up. Data collection has not started, so there are no results yet.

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
