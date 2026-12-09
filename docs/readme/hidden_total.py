"""Draw the homepage example from the two public replies in the console recording."""

from html import escape
import json
from pathlib import Path
import re

from decision_figure import arrow, checked_rows, label, rule
from web_style import AMBER, INK, MUTED, PAPER, RUST, TEAL, svg_type

HERE = Path(__file__).resolve().parent
TITLE = "Why block the women’s total?"


def first_query(x, y, width, earlier, mobile):
    published, withheld = earlier
    threshold = re.fullmatch(r"n<([0-9]+)", withheld["reason"])
    rows = [
        label(0, 8, "First query", 15, color=MUTED, weight=600),
        label(0, 36, "How many women per decade?", 20 if mobile else 23, weight=600),
        label(0, 77, "Born in the 1950s", 18),
        label(width, 79, published["count"], 29, color=TEAL, weight=600, anchor="end"),
        rule(0, 93, width),
        label(0, 123, "Born in the 1960s", 18),
        label(width, 123, "Withheld", 21, color=RUST, weight=600, anchor="end"),
    ]
    if threshold:
        rows.append(label(width, 145, f"Fewer than {threshold[1]} cases", 15, color=MUTED, anchor="end"))
    return f'<g transform="translate({x} {y})">' + "".join(rows) + "</g>"


def second_query(x, y, width, known, mobile):
    rows = [
        label(0, 8, "Second query", 15, color=MUTED, weight=600),
        label(0, 36, "How many across both decades?", 20 if mobile else 23, weight=600),
        f'<rect x="0" y="53" width="{width}" height="108" fill="{AMBER}"/>',
        f'<path d="M1 53v108" stroke="{RUST}" stroke-width="2"/>',
        label(15, 80, "If the total were released", 16, color=MUTED),
        label(15, 112, f"Total − {known} = hidden 1960s count", 20.5 if mobile else 25, weight=600),
        label(15, 143, "CountGuard blocks the total.", 18, color=RUST, weight=600),
    ]
    return f'<g transform="translate({x} {y})">' + "".join(rows) + "</g>"


def draw(record, mobile):
    men, women = checked_rows(record)
    women_by_decade = women[2]
    known = women_by_decade[0]["count"]
    first, second = (row["count"] for row in men[2])
    total = men[3]["count"]
    diagnosis = record["diagnosis"].lower()
    width, height, inset = (384, 531, 18) if mobile else (960, 356, 28)
    right = width - inset
    description = (
        f"The queries count patients with {diagnosis} in the synthetic Eunomia cohort. "
        f"The first reply gives {known} for women born in the 1950s and withholds the 1960s count. "
        f"Subtracting {known} from a combined total would reveal that count, so the second reply blocks the total. "
        f"For men, {first} and {second} were public, so the second reply returns {total}."
    )
    pieces = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
        f'<title id="title">{escape(TITLE)}</title><desc id="desc">{escape(description)}</desc>',
        svg_type(), f'<rect width="{width}" height="{height}" fill="{PAPER}"/>',
        label(inset, 34 if mobile else 43, TITLE, 23 if mobile else 33, weight=600),
    ]
    cohort = f"Patients with {diagnosis}"
    if mobile:
        pieces.extend([
            label(inset, 60, cohort, 16, color=MUTED),
            label(inset, 80, "in the synthetic Eunomia cohort", 16, color=MUTED),
            rule(inset, 96, right, INK),
            first_query(inset, 113, right - inset, women_by_decade, mobile),
            rule(inset, 272, right),
            second_query(inset, 290, right - inset, known, mobile),
            rule(inset, 466, right),
        ])
    else:
        pieces.extend([
            label(inset, 71, cohort + " in the synthetic Eunomia cohort", 17, color=MUTED),
            rule(inset, 91, right, INK),
            first_query(inset, 119, 385, women_by_decade, mobile),
            arrow(434, 146, 33),
            second_query(496, 119, right - 496, known, mobile),
            rule(inset, 299, right),
        ])
    pieces.extend([
        label(inset, 493 if mobile else 335, "For men, both counts were public.", 16 if mobile else 18),
        label(inset if mobile else 496, 519 if mobile else 336,
              f"{first} + {second} = {total}", 23 if mobile else 27, color=TEAL, weight=600),
        label(right, 518 if mobile else 335, "Total released", 16 if mobile else 18,
              color=TEAL, weight=600, anchor="end"),
        "</svg>",
    ])
    suffix = "-mobile" if mobile else ""
    (HERE / f"hidden-total{suffix}.svg").write_text("\n".join(pieces) + "\n", encoding="utf-8")


if __name__ == "__main__":
    recording = json.loads((HERE / "console-record.json").read_text(encoding="utf-8"))
    draw(recording, mobile=False)
    draw(recording, mobile=True)
