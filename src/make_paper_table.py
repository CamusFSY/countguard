"""Typeset Table I from the paper's archived, aggregate result CSVs."""

import argparse
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COLUMNS = (
    "person_swap_ba", "bounded_swap_ba", "rare_hom_ba", "common_hom_ba",
    "weighted_hom_ba", "reconstruction_accuracy", "exact_share",
    "derivable_withheld_cells", "pinned_pairs",
)
STRICT = "D4FSDRT-LG-strict+range+totals"
LAPLACE = "D5-DP(eps_q=0.1)"
# The last field identifies the published per-project pin audit, if any.
ROWS = [
    ("D1-primary", "Primary rules (ACRO)", "primary"),
    (LAPLACE, r"Laplace ($\varepsilon_q{=}0.1$)", None),
    ("D3-LG-actual", "Actual-lineage audit", "actual"),
    ("D4-LG-public", "CG-public (comb. test)", "public"),
    ("D4S-LG-public+supp", "+ suppression guard", "supp"),
    ("D4SD-LG-standard+derived", "+ count check (cases)", "cases"),
    ("D4SD2-LG-standard+both", r"+ non-cases (\textbf{CG-standard})", "standard"),
    ("D4FSD-LG-strict+derived", "+ atom floor", "strict"),
    (STRICT, r"+ range check (\textbf{CG-strict})", None),
]
# Relative to R6/R9 etc., or to the published R15 directory for seeded strict.
TESTS = [
    ("r6_swap_summary.csv", "Ulcerative colitis", "ba"),
    ("r11_person_summary.csv", "Epilepsy", "ba"),
    ("r6_hom_summary.csv", "Epilepsy", "ba"),
    ("r9_hom_common_summary.csv", "Acute bronchitis", "ba"),
    ("r12_weighted_summary.csv", "Epilepsy", "ba"),
    ("r6_lp_summary.csv", None, "accuracy"),
]


def record(path, **selectors):
    with path.open(newline="") as handle:
        rows = [row for row in csv.DictReader(handle)
                if all(row[field] == value for field, value in selectors.items())]
    if len(rows) != 1:
        raise ValueError(f"Expected one row in {path.name} for {selectors}, found {len(rows)}")
    return rows[0]


def measures(root, key, audit):
    directory = root / "r15" if key == STRICT else root
    values = []
    for file, condition, column in TESTS:
        path = directory / file
        if file == "r12_weighted_summary.csv" and key != STRICT:
            path = root / "r12" / file
        criteria = {"defense": key}
        if condition:
            criteria["cond"] = condition
        values.append(record(path, **criteria)[column])
    if key == LAPLACE:
        # No noisy release is exact. The deterministic audits are unreported.
        return [*values, "0", "", ""]
    filename = "r9_exact_global_summary.csv" if key == STRICT else "r9_table_summary.csv"
    project = record(directory / filename, defense=key)
    leaks = int(project["new_project"]) + int(project["late_project"])
    if key == STRICT:
        pins = int(record(directory / "r15_pins.csv", integer="False", defense=key)["beyond_totals"])
    else:
        pinned = record(root / f"r11_lp_project_{audit}.csv")
        pins = int(pinned["pairs_neg"]) + int(pinned["pairs_pos"])
    return [*values, project["exact_project"], str(leaks), str(pins)]


def typeset(values, key):
    cells = [f"{float(value):.2f}" for value in values[:6]]
    exact = f"{100 * float(values[6]):.0f}"
    if key == LAPLACE:
        exact += r"\rlap{$^{\dagger}$}"
    outcomes = [exact]
    for count in values[7:]:
        outcomes.append(f"{int(count):,}".replace(",", r"\,") if count else "--")
    if key in {"D4SD2-LG-standard+both", STRICT}:
        cells[4] = r"\textbf{" + cells[4] + "}"
        outcomes = [r"\cgoutcome{" + value + "}" for value in outcomes]
    return [*cells, *outcomes]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=ROOT / "data/results")
    parser.add_argument("--out", type=Path, default=ROOT / "paper/icde/selected")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    table = []
    records = []
    for index, (key, label, audit) in enumerate(ROWS):
        values = measures(args.data, key, audit)
        section = "Baselines" if index < 3 else "CountGuard"
        if index == 3:
            table += [r"\addlinespace[1.8pt]",
                      r"\multicolumn{10}{@{}l@{}}{\makebox[\columnwidth][l]{\cgsection{CountGuard}\enspace\textit{cumulative additions}\hfill\textit{Bold compares standard and strict.}}} \\"]
        table.append(" & ".join([label, *typeset(values, key)]) + r" \\")
        records.append([section, key, *values])
    source = (ROOT / "paper/figures/table1-template.tex").read_text()
    if source.count("% GENERATED ROWS") != 1:
        raise ValueError("Missing table body marker")
    (args.out / "table1.tex").write_text(source.replace("% GENERATED ROWS", "\n".join(table)))
    with (args.out / "table1-data.csv").open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["section", "configuration", *COLUMNS])
        writer.writerows(records)


if __name__ == "__main__":
    main()
