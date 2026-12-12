"""Compare exact releases and recoveries in two replays of the same queries."""

import csv

from web_style import ROOT, INK, SURFACE, TEAL, RULE, RUST, svg_type

ASSETS = ROOT / "docs/project/assets"
STUDY = ROOT / "data/results/r32/pooling_r16_deepseek.csv"


def plate(row):
    """The two measures share a linear scale and start at zero."""
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1440" height="295" viewBox="0 0 1440 295">',
        '<title>Same queries, two release histories</title>', svg_type(), f'<style>text{{fill:{INK}}}</style>',
        f'<rect width="1440" height="295" fill="{SURFACE}"/>',
        f'<path d="M720 40V257" stroke="{RULE}" stroke-width="1.5"/>'
    ]
    columns = [
        ("Withheld counts recovered", "withheld_derivable_value_matched"),
        ("Counts released exactly", "released"),
    ]
    settings = [
        ("Separate", "per_session_pooled", RUST),
        ("Shared", "one_ledger", TEAL),
    ]
    maximum = max(int(row[f"{key}_{measure}"]) for _, key, _ in settings for _, measure in columns)
    for i, (title, measure) in enumerate(columns):
        parts.append(f'<g transform="translate({720*i+48},0)">')
        parts.append(f'<text y="68" font-size="38" font-weight="600" letter-spacing="-1.4">{title}</text>')
        for j, (name, key, color) in enumerate(settings):
            value = int(row[f"{key}_{measure}"])
            y = 143 + j * 77
            length = 360 * value / maximum
            parts.extend([
                f'<text y="{y+9}" font-size="30" letter-spacing="-.7">{name}</text>',
                f'<path d="M157 {y}h360" stroke="{RULE}" stroke-width="3"/>',
                f'<path d="M157 {y}h{length:.3f}" stroke="{color}" stroke-width="24"/>',
                f'<path d="M157 {y-18}v36" stroke="{color}" stroke-width="3"/>',
                f'<text x="624" y="{y+15}" font-size="45" letter-spacing="-1.6" font-weight="600" text-anchor="end">{value}</text>',
            ])
        parts.append('</g>')
    return "\n".join(parts + ["</svg>"]) + "\n"


if __name__ == "__main__":
    with STUDY.open() as data:
        study, = csv.DictReader(data)
    (ASSETS / "ledger-comparison.svg").write_text(plate(study), encoding="utf-8")
