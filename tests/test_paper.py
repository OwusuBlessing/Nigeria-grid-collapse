"""The paper's tables must match the saved results."""

import json
import re
from pathlib import Path

REPORTS = Path(__file__).resolve().parents[1] / "reports"
PAPER = (REPORTS / "paper" / "paper.md").read_text()


def results(name: str) -> dict:
    return json.loads((REPORTS / "results" / f"{name}.json").read_text())


def row(label: str) -> list[str]:
    for line in PAPER.splitlines():
        cells = [cell.strip(" *") for cell in line.strip("|").split("|")]
        if line.startswith("|") and cells[0] == label:
            return cells[1:]
    raise AssertionError(f"No table row: {label}")


def test_method_check_table():
    scenarios = results("simulated_method_check")["scenarios"]
    labels = {
        "No triggering": "no_triggering",
        "Weak triggering": "weak_triggering",
        "Moderate triggering": "medium_triggering",
        "Strong triggering": "strong_triggering",
        "Risk varies by year, no triggering": "bad_years_only",
        "Risk varies in 60-day spells, no triggering": "bad_spells_only",
    }
    for label, name in labels.items():
        saved = scenarios[name]
        constant, yearly = saved["constant_baseline"], saved["varying_baseline"]
        assert row(label) == [
            f"{saved['true_alpha']:.1f}",
            f"{constant['detected_at_5_percent']:.0%}",
            f"{yearly['detected_at_5_percent']:.0%}",
            f"{constant['alpha_median']:.2f}",
        ]


def test_model_table():
    models = results("models")["models"]
    labels = {
        "Constant Poisson": "constant_poisson",
        "Hawkes, constant baseline": "constant_hawkes",
        "Poisson, yearly baseline": "varying_poisson",
        "Hawkes, yearly baseline": "varying_hawkes",
    }
    for label, name in labels.items():
        saved = models[name]
        assert row(label) == [
            str(saved["parameters"]),
            f"{saved['log_likelihood']:.1f}".replace("-", "−"),
            f"{saved['aic']:.1f}",
            f"{saved['aic_above_best']:.1f}",
            f"{saved['alpha']:.2f}" if "alpha" in saved else "–",
        ]


def test_event_definition_table():
    definitions = results("robustness")["event_definitions"]
    best = {
        "constant_poisson": "Constant Poisson",
        "constant_hawkes": "Hawkes, constant baseline",
    }
    labels = {
        "NERC, total collapses only": "nerc_total_only",
        "NERC (main analysis)": "nerc",
        "NERC and disputed events": "nerc_plus_disputed",
        "NERC and failed restarts": "nerc_plus_failed_restarts",
        "All reported events": "all_reported",
    }
    for label, name in labels.items():
        saved = definitions[name]
        p_value = saved["triggering_p_value"]
        assert row(label) == [
            str(saved["events"]),
            best[saved["best"]],
            f"{saved['alpha']:.2f}",
            f"{p_value:.3f}" if p_value < 0.01 else f"{p_value:.2f}",
        ]


def test_every_citation_has_a_reference():
    bibliography = (REPORTS / "paper" / "references.bib").read_text()
    cited = set(re.findall(r"@([a-z]+\d{4}\w*)", PAPER))
    assert cited == set(re.findall(r"@\w+\{(\w+),", bibliography))
