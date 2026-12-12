"""Draw the homepage example from the two public replies in the console recording."""

from html import escape
import json
from pathlib import Path
import re

from decision_figure import arrow, checked_rows, label, rule
from web_style import WASH, INK, MUTED, PAPER, RELEASE, BLUE, svg_type

HERE = Path(__file__).resolve().parent


def first_query(x, y, width, known, threshold, mobile):
    rows = [
        label(0, 8, "First query", 15, color=MUTED, weight=600),
        label(0, 36, "How many women per decade?", 20 if mobile else 23, weight=600),
        label(0, 77, "Born in the 1950s", 18),
        label(width, 79, known, 29, color=INK, weight=600, anchor="end"),
        rule(0, 93, width),
        label(0, 123, "Born in the 1960s", 18),
        label(width, 123, "Suppressed", 21, color=MUTED, weight=600, anchor="end"),
        label(width, 145, f"Fewer than {threshold} cases", 15, color=MUTED, anchor="end"),
    ]
    return f'<g transform="translate({x} {y})">' + "".join(rows) + "</g>"


def second_query(x, y, width, known, mobile):
    rows = [
        label(0, 8, "Second query", 15, color=MUTED, weight=600),
        label(0, 36, "How many across both decades?", 20 if mobile else 23, weight=600),
        f'<rect x="0" y="53" width="{width}" height="108" fill="{WASH}"/>',
        f'<path d="M1 53v108" stroke="{BLUE}" stroke-width="2"/>',
        label(15, 80, f"If this total (at least {known}) were released", 16, color=MUTED),
        label(15, 112, f"Total − {known} = hidden 1960s count", 20.5 if mobile else 25, weight=600),
        label(15, 143, "CountGuard blocks the total.", 18, color=BLUE, weight=600),
    ]
    return f'<g transform="translate({x} {y})">' + "".join(rows) + "</g>"


def draw(record, mobile):
    men, women = checked_rows(record)
    women_by_decade = women[2]
    known = women_by_decade[0]["count"]
    reason = re.fullmatch(r"n<([0-9]+)", women_by_decade[1]["reason"])
    if reason is None:
        raise ValueError("This example requires a recorded small-count suppression.")
    threshold = int(reason[1])
    title = f"Why block a total above {threshold}?" if known > threshold else "Why block the combined total?"
    first, second = (row["count"] for row in men[2])
    total = men[3]["count"]
    diagnosis = record["diagnosis"].lower()
    width, height, inset = (384, 581, 18) if mobile else (960, 389, 28)
    right = width - inset
    description = (
        f"The queries count patients with {diagnosis} in the synthetic Eunomia cohort. "
        f"The demo protects exact diagnosis counts below {threshold}. The first reply gives {known} for women "
        f"born in the 1950s and marks the 1960s count Suppressed because it is below {threshold}. "
        f"Subtracting {known} from a combined total would reveal that count, so the second reply blocks the total. "
        f"For men, {first} and {second} were public, so the second reply returns {total}."
    )
    pieces = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
        f'<title id="title">{escape(title)}</title><desc id="desc">{escape(description)}</desc>',
        svg_type(), f'<rect width="{width}" height="{height}" fill="{PAPER}"/>',
        label(inset, 34 if mobile else 43, title, 23 if mobile else 33, weight=600),
    ]
    cohort = f"Patients with {diagnosis}"
    if mobile:
        pieces.extend([
            label(inset, 60, cohort, 16, color=MUTED),
            label(inset, 80, "in the synthetic Eunomia cohort", 16, color=MUTED),
            label(inset, 110, f"If fewer than {threshold} people in a group have", 16, weight=600),
            label(inset, 130, "the diagnosis, their exact count is hidden.", 16, weight=600),
            rule(inset, 146, right, INK),
            first_query(inset, 163, right - inset, known, threshold, mobile),
            rule(inset, 322, right),
            second_query(inset, 340, right - inset, known, mobile),
            rule(inset, 516, right),
        ])
    else:
        pieces.extend([
            label(inset, 71, cohort + " in the synthetic Eunomia cohort", 17, color=MUTED),
            label(inset, 103, f"If fewer than {threshold} people in a group have the diagnosis, their exact count is hidden.", 18, weight=600),
            rule(inset, 124, right, INK),
            first_query(inset, 152, 385, known, threshold, mobile),
            arrow(434, 179, 33),
            second_query(496, 152, right - 496, known, mobile),
            rule(inset, 332, right),
        ])
    pieces.extend([
        label(inset, 543 if mobile else 368, "For men, both counts were public.", 16 if mobile else 18),
        label(inset if mobile else 496, 569 if mobile else 369,
              f"{first} + {second} = {total}", 23 if mobile else 27, color=INK, weight=600),
        label(right, 568 if mobile else 368, "Total released", 16 if mobile else 18,
              color=RELEASE, weight=600, anchor="end"),
        "</svg>",
    ])
    suffix = "-mobile" if mobile else ""
    (HERE / f"hidden-total{suffix}.svg").write_text("\n".join(pieces) + "\n", encoding="utf-8")


if __name__ == "__main__":
    recording = json.loads((HERE / "console-record.json").read_text(encoding="utf-8"))
    draw(recording, mobile=False)
    draw(recording, mobile=True)
