"""Draw the three reported medians from the Cost paragraph of the manuscript."""

from math import ceil
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
MANUSCRIPT = HERE.parents[1] / "paper/icde/main.tex"
NAMES = ("CG-public", "CG-standard", "CG-strict")
COLORS = ("#b2b9ff", "#f0c6a5", "#dadcf8")


def reported_medians():
    prose = " ".join(MANUSCRIPT.read_text(encoding="utf-8").replace(r"\,", " ").split())
    match = re.search(
        r"CG-public, CG-standard and CG-strict add a median of "
        r"(\d+), (\d+) and (\d+) ms over the 281 of 300 queries in the grammar", prose
    )
    if not match:
        raise ValueError("Check the timing figure against the current benchmark in the Cost paragraph.")
    return tuple(map(int, match.groups()))


def draw(values, mobile):
    width, height = (366, 204) if mobile else (840, 198)
    margin = 22 if mobile else 40
    y = 91
    limit = max(100, 100 * ceil(max(values) / 100))

    def position(value):
        return margin + (width - 2 * margin) * value / limit

    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
        '<title id="title">Median extra time per query</title>',
        '<desc id="desc">' + ", ".join(f"{name} {value} milliseconds" for name, value in zip(NAMES, values)) + '. One million synthetic people, 281 supported queries out of 300.</desc>',
        '<style>text{font-family:Inter,Arial,sans-serif;fill:#f0f5f6}.value{font-family:Georgia,Liberation Serif,serif;font-size:31px}.policy{font-size:15px}.tick{font-size:12px;fill:#c1d0d6}</style>',
        '<rect width="100%" height="100%" fill="#242941"/>',
        f'<path d="M{margin} {y}H{width-margin}" stroke="#c3c6d3" stroke-width="1.4"/>',
    ]
    for i in range(21):
        x = position(limit * i / 20)
        length = 9 if i % 5 == 0 else 4
        svg.append(f'<path d="M{x:g} {y+2}v{length}" stroke="#9da3b7"/>')
        if i % 5 == 0:
            label = f"{limit * i / 20:g}" + (" ms" if i == 20 else "")
            svg.append(f'<text class="tick" text-anchor="middle" x="{x:g}" y="{y+27}">{label}</text>')

    for i, (name, value, color) in enumerate(zip(NAMES, values, COLORS, strict=True)):
        x = position(value)
        # Opposite sides of one shared ruler keep the two nearby medians distinct.
        below = i == 1
        label_x = x - (31 if mobile else 52) if i == 0 else x + (16 if below else -7)
        elbow = 141 if below else 66
        value_y, policy_y = (171, 190) if below else (34, 54)
        route = f"M{x:g} {y}V{elbow}H{label_x:g}"
        svg.append(f'<path d="{route}" fill="none" stroke="{color}" stroke-width="1.5"/>')
        if i == 0:
            mark = f'<circle cx="{x:g}" cy="{y}" r="5.8"'
        elif i == 1:
            mark = f'<path d="M{x:g} {y-7}l7 7-7 7-7-7Z"'
        else:
            mark = f'<rect x="{x-5.7:g}" y="{y-5.7}" width="11.4" height="11.4"'
        svg.append(mark + f' fill="{color}" stroke="#242941" stroke-width="1.5"/>')
        svg.append(f'<text class="value" text-anchor="middle" x="{label_x:g}" y="{value_y}">{value} ms</text>')
        svg.append(f'<text class="policy" text-anchor="middle" x="{label_x:g}" y="{policy_y}">{name}</text>')
    svg.append("</svg>")
    filename = "overhead-mobile.svg" if mobile else "overhead.svg"
    (HERE / filename).write_text("\n".join(svg) + "\n", encoding="utf-8")


if __name__ == "__main__":
    medians = reported_medians()
    for mobile in (False, True):
        draw(medians, mobile)
