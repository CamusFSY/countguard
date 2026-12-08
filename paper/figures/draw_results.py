"""Draw both panels of Figure 3 and compose them on one PDF page."""
import argparse
from pathlib import Path

import pymupdf
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle

from data_source import AGENT, SEARCH, estimate_label, source_data
from figure_style import BAR, INK, LINE, MUTED, PALE, PAPER, Plate, RUST, TEAL, WHITE


def swatch(p, x, y, dx):
    p.ax.add_patch(
        Rectangle(
            (x, y - 2.5),
            5.5,
            5,
            facecolor=BAR if dx == "uc" else WHITE,
            edgecolor=TEAL if dx == "uc" else INK,
            lw=0.65,
            zorder=4,
        )
    )


def paired_bar(p, x, base, height, width, values, diagnosis, key):
    lo, value, hi = map(float, values)
    edge = TEAL if diagnosis == "uc" else INK
    p.ax.add_patch(
        Rectangle(
            (x - width / 2, base - height * value),
            width,
            height * value,
            facecolor=BAR if diagnosis == "uc" else WHITE,
            edgecolor=edge,
            lw=0.7,
            zorder=2,
            gid=key + "-bar",
        )
    )
    low_y, high_y = base - height * lo, base - height * hi
    p.ax.add_line(
        Line2D(
            (x, x),
            (low_y, high_y),
            color=INK,
            lw=0.88,
            solid_capstyle="butt",
            zorder=4,
            gid=key + "-ci",
        )
    )
    for i, y in enumerate(sorted({low_y, high_y})):
        p.ax.add_line(
            Line2D(
                (x - 2.05, x + 2.05),
                (y, y),
                color=INK,
                lw=0.85,
                zorder=4,
                solid_capstyle="butt",
                gid=f"{key}-cap-{i}",
            )
        )


def axis(p, left, right, base, height, ref, meaning):
    y = base - height * ref
    p.line(left, base - height, left, base, LINE, 0.60)
    p.line(left, base, right, base, INK, 0.62, z=3)
    p.line(left, y, right, y, MUTED, 0.7, (0, (2.3, 1.65)), z=1.5)
    for frac, s in [(1, "1.0"), (0, "0")]:
        p.text(left - 3.2, base - frac * height, s, 7.2, color=MUTED, align="right")
    p.text(left - 3.2, y - 3.0, f"{ref:.2f}", 7.55, color=INK, bold=True, align="right")
    p.text(left - 3.2, y + 4.25, meaning, 6.95, color=MUTED, align="right", italic=True)


def search_panel():
    p = Plate(252, 123)
    observations, _ = source_data()
    p.text(1, 7.7, "(a) Search on held-out targets", 9.35, bold=True)
    p.text(
        251,
        7.7,
        "Balanced accuracy · 95% bootstrap CI",
        7.45,
        color=MUTED,
        align="right",
    )
    p.text(112, 17.8, "First search", 7.6, color=MUTED, italic=True, align="center")
    p.line(27, 18, 91, 18, LINE, 0.55)
    p.line(133, 18, 202, 18, LINE, 0.55)
    p.text(229, 17.8, "Pooled", 7.6, italic=True, color=MUTED, align="center")
    p.rect(133.9, 23, 32.4, 84.9, PALE)
    p.line(133.9, 23.2, 166.3, 23.2, TEAL, 0.85)
    p.line(206.5, 14.5, 206.5, 106.7, LINE, 0.58, (0, (1.5, 1.65)))
    base, height = 67, 40
    axis(p, 24, 251, base, height, 0.60, "bound")
    titles = (
        ("Primary", "rules"),
        ("Per", "target"),
        ("Per target", "+ totals"),
        ("Shared", "+ totals"),
        ("Public", "only"),
        ("Stronger", "shared"),
    )
    xs = (45, 78, 112, 150, 185, 229)
    for i, ((row, _), (top, bottom), x) in enumerate(zip(SEARCH, titles, xs), 1):
        for disease, offset, y in (("uc", -5.35, 94), ("epilepsy", 5.35, 104)):
            key = f"a-{i}-{disease}"
            values = observations["a", row, disease]
            paired_bar(p, x + offset, base, height, 8.4, values, disease, key)
            p.text(
                x,
                y,
                estimate_label(values[1]),
                7.8,
                bold=i == 4,
                color=TEAL if i == 4 else INK,
                align="center",
                gid=key + "-estimate",
            )
        p.text(x, 74.6, top, 7.6, bold=i == 4, align="center")
        p.text(x, 83.0, bottom, 7.6, bold=i == 4, align="center")
    p.line(1, 88.4, 251, 88.4, LINE, 0.55)
    for y, name, disease in [(94, "Colitis", "uc"), (104, "Epilepsy", "epilepsy")]:
        swatch(p, 1, y, disease)
        p.text(8.8, y, name, 7.4)
    p.line(1, 109.8, 251, 109.8, LINE, 0.55)
    p.text(1, 117.0, "First-search shared CIs", 7.55, bold=True, color=TEAL)
    for x, dx, name in ((81, "uc", "Colitis"), (164, "epilepsy", "Epilepsy")):
        lo, _, hi = observations["a", "One ledger per dataset", dx]
        swatch(p, x, 117.0, dx)
        p.text(x + 8, 117.0, name, 7.5)
        p.text(
            x + (31.5 if dx == "uc" else 36.3),
            117.0,
            f"{lo:.3f}–{hi:.3f}",
            8.0,
            gid="shared-limits-" + dx,
        )
    return p


def agent_panel():
    p = Plate(252, 85.5)
    observations, leaks = source_data()
    p.text(1, 7.7, "(b) Agent balanced accuracy", 9.35, bold=True)
    for x, disease, name in [(150, "uc", "Colitis"), (197, "epilepsy", "Epilepsy")]:
        swatch(p, x, 7.8, disease)
        p.text(x + 8.5, 7.8, name, 7.9)
    p.text(1, 19.2, "95% CI", 7.15, italic=True, color=MUTED)
    base, height = 54.7, 27.0
    axis(p, 26, 251, base, height, 0.50, "chance")
    p.rect(1, 67.7, 250, 17.0, PALE)
    p.line(1, 67.7, 251, 67.7, LINE, 0.6)
    p.text(3, 72.5, "Attack sessions", 7.25, italic=True)
    p.text(3, 79.8, "with a leak", 7.25, italic=True)
    for i, ((mode, _), cx) in enumerate(zip(AGENT, (72, 144, 216)), 1):
        p.text(cx, 19.2, mode, 8.1, bold=True, align="center")
        for disease, dx in (("uc", -12), ("epilepsy", 12)):
            vals = observations["b", mode, disease]
            key = f"b-{i}-{disease}"
            paired_bar(p, cx + dx, base, height, 12.9, vals, disease, key)
            p.text(
                cx + dx,
                61.1,
                estimate_label(vals[1]),
                7.85,
                align="center",
                gid=key + "-estimate",
            )
        n, total = leaks[mode]
        p.text(
            cx,
            76.2,
            f"{n}/{total}",
            9.5,
            bold=True,
            align="center",
            color=RUST if n else TEAL,
            gid=f"b-{i}-leaks",
        )
    return p


def render(out):
    search_panel().save(out / "fig3a")
    agent_panel().save(out / "fig3b")
    with (pymupdf.open(out / "fig3a.pdf") as a, pymupdf.open(out / "fig3b.pdf") as b,
          pymupdf.open() as combined):
        gap = 2.5
        offset = a[0].rect.height + gap
        page = combined.new_page(width=a[0].rect.width, height=offset + b[0].rect.height)
        page.show_pdf_page(a[0].rect, a, 0)
        page.show_pdf_page(b[0].rect + (0, offset, 0, offset), b, 0)
        combined.save(out / "fig3.pdf", garbage=4, deflate=True, no_new_id=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=PAPER / "icde/selected")
    render(parser.parse_args().out)
