"""Validated aggregate observations for the CountGuard search and agent panels."""

import csv
from collections import defaultdict
from decimal import Decimal
from figure_style import PAPER

SEARCH = (
    ("Primary rules, no ledger", "Primary rules, no ledger"),
    ("Ledger per target", "Per target"),
    ("+ seeded totals", "Per target + totals"),
    ("One ledger per dataset", "Shared + totals"),
    ("Public attributes only", "Public only (first search)"),
    ("Stronger search, one ledger", "Stronger, shared"),
)
AGENT = (
    ("Primary rules", "D1-primary"),
    ("CG-standard", "R16-LG-standard"),
    ("CG-strict", "R16-LG-strict"),
)
DIAGNOSES = ("uc", "epilepsy")


def read_records(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def source_data():
    records = read_records(PAPER / "figures" / "fig_results_source.csv")
    # The source CSV also records two follow-up experiments. Those have different session
    # designs and denominators and are reported in the adjacent agent paragraph.
    followups = {"CG-public", "CG-strict, one ledger"}
    records = [row for row in records if not (row["panel"] == "b" and row["row"] in followups)]
    expected = {
        (panel, name, disease)
        for panel, rows in [("a", SEARCH), ("b", AGENT)]
        for name, _ in rows
        for disease in DIAGNOSES
    }
    observations = {}
    for row in records:
        key = row["panel"], row["row"], row["diagnosis"]
        low, value, high = (Decimal(row[k]) for k in ("ci_lo", "value", "ci_hi"))
        if not Decimal(0) <= low <= value <= high <= Decimal(1):
            raise ValueError(f"Invalid accuracy interval for {key}")
        observations[key] = low, value, high
    if set(observations) != expected or len(records) != len(expected):
        raise ValueError(
            "Results must have one observation per experiment and diagnosis."
        )

    sessions = read_records(
        PAPER.parent / "data/results/r16_deepseek_agent_summary.csv"
    )
    grouped = defaultdict(list)
    for row in sessions:
        grouped[row["gateway"]].append(row)
    leaks = {}
    for mode, gateway in AGENT:
        group = grouped[gateway]
        if sorted(r["diag"] for r in group) != ["epilepsy", "uc"]:
            raise ValueError(
                f"Missing or repeated diagnosis in agent summary for {mode}"
            )
        for r in group:
            interval = tuple(
                Decimal(r[k]) for k in ("ci_lo", "balanced_accuracy", "ci_hi")
            )
            if interval != observations["b", mode, r["diag"]]:
                raise ValueError(
                    f"Agent estimate or interval disagrees for {mode}/{r['diag']}"
                )
        leaks[mode] = (
            sum(int(r["sessions_supp_new"]) for r in group),
            sum(int(r["n"]) for r in group),
        )
    return observations, leaks


def estimate_label(value):
    # Keep the third decimal when the recorded estimate needs it.
    text = f"{value:.3f}"
    return text[:-1] if text.endswith("0") else text
