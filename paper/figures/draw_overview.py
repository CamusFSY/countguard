"""Draw Figure 1 at its published size."""
import argparse
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.transforms import Bbox
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch

from figure_style import AMBER, DOT, LINE, MUTED, PALE, PAPER, Plate, RUST, TEAL, WHITE


def number(p, n, x, y, label, size=9.3):
    p.ax.add_patch(
        Circle(
            (x + 4, y),
            4.05,
            facecolor=WHITE,
            edgecolor=TEAL,
            lw=0.7,
            zorder=3,
            gid=f"step-{n}",
        )
    )
    p.text(x + 4, y + 0.12, str(n), 6.65, bold=True, color=TEAL, align="center")
    p.text(x + 11, y, label, size, bold=True)


def rounded(p, x, y, w, h, r, fill, edge, lw, gid):
    p.ax.add_patch(
        FancyBboxPatch(
            (x, y),
            w,
            h,
            boxstyle=f"round,pad=0,rounding_size={r}",
            facecolor=fill,
            edgecolor=edge,
            lw=lw,
            zorder=1,
            gid=gid,
        )
    )


def people(p, xs, ys, color, gid):
    # One glyph per public person. The ring at the exclusion is an annotation.
    p.ax.add_line(
        Line2D(
            xs,
            ys,
            linestyle="none",
            marker="o",
            markersize=1.67,
            markerfacecolor=color,
            markeredgewidth=0,
            zorder=4,
            gid=gid,
        )
    )


def overview():
    p = Plate(516, 136)
    p.rect(100, 0.9, 415, 134.1, WHITE, LINE, 0.75)
    p.rect(100.5, 1.4, 414, 14.8, PALE)
    p.text(2, 9.8, "MCP client", 10.5, bold=True)
    p.text(106, 9.8, "CountGuard", 11.0, color=TEAL, bold=True)
    p.text(175, 9.8, "One ledger per dataset version", 8.0, color=TEAL)
    p.text(510, 9.8, "Trusted research environment", 8.15, align="right")
    p.line(2, 17, 93, 17, LINE)
    for n, x, label in (
        (1, 2, "Query"),
        (2, 106, "SQL rewrite"),
        (3, 195, "Shared ledger"),
        (4, 396, "Public audit"),
    ):
        number(p, n, x, 28, label)
    p.arrow(66, 28, 102, 28, TEAL)
    p.arrow(172, 28, 192, 28, TEAL)
    p.text(2, 40, "run_aggregate_sql", 7.4, color=MUTED, italic=True)
    p.text(106, 40, "sqlglot  /  DuckDB", 7.65, color=MUTED)
    p.text(195, 40, "Seeded with public totals", 7.7, color=MUTED)
    p.text(396, 40, "CG-strict", 7.8, color=MUTED, italic=True)
    for y, q, first, second, k, l in (
        (66, "Q1", "Men born 1933–49", "Count colitis", 239, 48),
        (91, "Q2", "Same cohort", "Exclude one man", 238, 47),
    ):
        p.rect(2, y - 6, 15.5, 12.2, PALE)
        p.text(9.7, y + 0.2, q, 7.7, bold=True, color=TEAL, align="center")
        p.text(21, y - 3.6, first, 7.85)
        p.text(21, y + 5.7, second, 7.85)
        p.text(106, y, q, 7.75, color=MUTED)
        p.text(140, y, str(k), 10.5, bold=True, align="center", gid=q + "-public")
        p.text(175, y, str(l), 10.15, align="center", gid=q + "-counted")
    p.text(140, 51.8, "Public |K|", 7.45, bold=True, align="center")
    p.text(175, 51.8, "Cases |L|", 7.45, bold=True, align="center")
    p.line(106, 58.2, 190, 58.2, LINE, 0.55)

    rounded(p, 195, 46.5, 192, 60.1, 5.4, WHITE, TEAL, 0.9, "set-Q1")
    p.text(202, 55.5, "Q1", 8.55, bold=True, color=TEAL)
    p.text(221, 55.5, "239", 12.5, bold=True, color=TEAL)
    p.text(243.2, 56, "public members", 8.15)
    p.text(381, 55.8, "1 dot = 1 person", 7.45, color=MUTED, italic=True, align="right")
    rounded(p, 202, 64, 126, 36.5, 4.2, PALE, LINE, 0.7, "set-Q2")
    xs = [207.5 + 2.17 * col for row in range(14) for col in range(17)]
    ys = [67.7 + 2.17 * row for row in range(14) for col in range(17)]
    people(p, xs, ys, DOT, "public-retained")
    p.text(250, 73.6, "Q2", 8.35, bold=True, color=TEAL)
    p.text(249.6, 87.9, "238", 15.1, bold=True, color=TEAL)
    p.text(275.4, 88.6, "retained", 8.4, color=TEAL)
    xp, yp = 354, 76.5
    p.ax.add_patch(
        Circle(
            (xp, yp), 4.25, fc=AMBER, ec=RUST, lw=0.85, zorder=2, gid="singleton-ring"
        )
    )
    people(p, [xp], [yp], RUST, "public-excluded")
    p.text(xp, 92.5, "1 excluded", 8.55, bold=True, color=RUST, align="center")
    p.arrow(xp + 5.4, yp, 396, yp, RUST)
    p.text(396, 55.5, "Q1 passes the checks.", 8.25)
    p.rect(397, 64, 112, 37.1, AMBER)
    p.rect(397, 64, 1.45, 37.1, RUST)
    p.text(403, 75, "1 person", 12.65, bold=True, color=RUST)
    p.text(451.5, 75.8, "< 10 required", 8.15, color=RUST)
    p.text(403, 92, "Atom floor blocks Q2", 9.15, bold=True, color=RUST)

    # The public reply and the trusted record have separate paths from the audit.
    p.line(407, 101, 407, 111, TEAL, 0.7)
    p.line(46, 111, 407, 111, TEAL, 0.7)
    p.arrow(46, 111, 46, 116, TEAL)
    p.arrow(473, 101, 473, 116, TEAL)
    p.rect(1, 116, 93, 18.7, PALE, LINE, 0.52)
    number(p, 5, 4, 121.2, "Agent reply", 8.3)
    p.text(
        4,
        129.9,
        "Q1   48     Q2   Blocked",
        7.95,
        color=TEAL,
        bold=True,
        gid="client-reply",
    )
    p.text(106, 121.2, "After public checks pass", 7.6, italic=True, color=MUTED)
    p.text(106, 130.6, "Small-cell, count and range checks follow.", 7.8)
    p.rect(312, 116, 197, 18.7, PALE, LINE, 0.52)
    number(p, 6, 315.5, 121.1, "Checker log", 8.3)
    p.text(315.8, 130.6, "Q2    ·    Atom floor    ·", 7.75, color=TEAL)
    p.text(393, 130.6, "True count 47", 8.15, color=TEAL, bold=True, gid="checker-true")
    return p


def save_cohort_detail(path):
    """Export the ledger inset for a narrow README viewport."""
    plate = overview()
    for patch in plate.ax.patches:
        if isinstance(patch, FancyArrowPatch):
            patch.set_visible(False)
    # Figure coordinates are points from the top left. savefig uses inches from the bottom.
    left, top, right, bottom = 191, 44.5, 391, 109
    height = plate.fig.get_figheight()
    crop = Bbox.from_extents(left / 72, height - bottom / 72, right / 72, height - top / 72)
    path.parent.mkdir(parents=True, exist_ok=True)
    plate.fig.savefig(path, dpi=288, bbox_inches=crop, pad_inches=0, facecolor="white")
    plt.close(plate.fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=PAPER / "icde/selected")
    parser.add_argument("--readme-preview", type=Path, help="Also write the mobile ledger detail as a PNG.")
    args = parser.parse_args()
    overview().save(args.out / "fig1")
    if args.readme_preview:
        save_cohort_detail(args.readme_preview)
