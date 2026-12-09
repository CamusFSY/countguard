"""Draw exact-return shares from Table I and the three confirmation orders."""

import csv
from io import StringIO
from pathlib import Path

import matplotlib as mpl
from matplotlib import font_manager
from matplotlib.figure import Figure
from matplotlib.lines import Line2D

from web_style import FAMILY, FONT_SOURCE, INK, MUTED, PAPER, RULE, TEAL, WASH, svg_type

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
POLICIES = (
    ("CG-public", "D4-LG-public"),
    ("CG-standard", "D4SD2-LG-standard+both"),
    ("CG-strict", "D4FSDRT-LG-strict+range+totals"),
)

def read_rows(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))

def source_values():
    table = {r["configuration"]: r for r in read_rows(ROOT / "paper/icde/selected/table1-data.csv")}
    policies = [(name, 100 * float(table[key]["exact_share"])) for name, key in POLICIES]
    trials = {}
    for row in read_rows(ROOT / "data/results/r33/strata_confirm_summary.csv"):
        if row["workload"] == "crowd":
            assert int(row["sessions"]) == 1194
            trials[int(row["seed"]), row["partition"]] = 100 * float(row["exact_utility_tableI"])
    orders = [(seed, trials[seed, "none"], trials[seed, "sex_20y"]) for seed in (4, 5, 6)]
    return policies, orders

def axis(figure, bounds):
    ax = figure.add_axes(bounds, facecolor=PAPER)
    ax.set_xlim(0, 100)
    ax.set_ylim(-0.6, 2.65)
    ax.set_yticks([])
    ax.set_xticks([0, 50, 100], ["0", "50", "100%"])
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color(RULE)
    ax.tick_params(axis="x", length=3, pad=4, labelsize=9, labelcolor=MUTED, color=RULE)
    return ax

def row_label(ax, y, text):
    ax.text(-0.07, y, text, transform=ax.get_yaxis_transform(), ha="right", va="center",
            color=INK, fontsize=10.5, clip_on=False)

def heading(figure, x, y, title, subtitle, mobile):
    figure.text(x, y, title, fontsize=16, fontweight="semibold", color=INK)
    figure.text(x, y-(0.052 if mobile else 0.102), subtitle, fontsize=10.7, color=MUTED)

def draw(policies, orders, mobile):
    size = (4.65, 5.05) if mobile else (10.7, 2.65)
    fig = Figure(figsize=size, facecolor=PAPER)
    if mobile:
        heading(fig, 0.045, 0.928, "Routine workload", "50 sessions on one ledger", True)
        heading(fig, 0.045, 0.467, "Mixed workload", "1,194 sessions in three orders", True)
        a, b = axis(fig, (0.31, 0.62, 0.54, 0.207)), axis(fig, (0.235, 0.157, 0.425, 0.207))
        legend_x, legend_y = 0.047, 0.032
    else:
        heading(fig, 0.027, 0.864, "Routine workload", "50 sessions on one ledger", False)
        heading(fig, 0.535, 0.864, "Mixed workload", "1,194 sessions in three orders", False)
        a, b = axis(fig, (0.155, 0.268, 0.272, 0.41)), axis(fig, (0.639, 0.268, 0.211, 0.41))
        fig.add_artist(Line2D([0.496, 0.496], [0.09, 0.91], transform=fig.transFigure,
                              color=RULE, linewidth=0.8))
        legend_x, legend_y = 0.54, 0.065
    for y, (name, value) in zip((2, 1, 0), policies):
        row_label(a, y, name)
        a.barh(y, 100, height=0.44, color=WASH, zorder=1)
        a.barh(y, value, height=0.44, color=TEAL, zorder=2)
        a.text(1.035, y, f"{value:.1f}%", transform=a.get_yaxis_transform(),
               va="center", color=INK, fontsize=10.3)
    for y, (seed, before, after) in zip((2, 1, 0), orders):
        row_label(b, y, f"Order {seed}")
        b.hlines(y, 0, 100, color=RULE, linewidth=0.7, zorder=0)
        b.hlines(y, before, after, color=INK, linewidth=2.5, zorder=1)
        b.plot(before, y, marker="o", markersize=7, markeredgewidth=1.7,
               markerfacecolor=PAPER, markeredgecolor=MUTED, zorder=2)
        b.plot(after, y, marker="D", markersize=5.8, color=TEAL, zorder=3)
        b.text(1.075, y, f"{before:.1f} → {after:.1f}%", transform=b.get_yaxis_transform(),
               va="center", color=INK, fontsize=10.3)
    handles = [
        Line2D([], [], color=MUTED, marker="o", markerfacecolor=PAPER, markeredgewidth=1.7, ls=""),
        Line2D([], [], color=TEAL, marker="D", markersize=5.8, ls=""),
    ]
    fig.legend(handles, ["Totals only", "With public strata"], loc="lower left",
               bbox_to_anchor=(legend_x, legend_y), ncol=2, frameon=False,
               labelcolor=INK, fontsize=10.4, handletextpad=0.3, borderaxespad=0,
               borderpad=0, columnspacing=1.1)
    name = "utility-mobile.svg" if mobile else "utility.svg"
    output = StringIO()
    fig.savefig(output, format="svg", facecolor=PAPER,
                metadata={"Date": None, "Creator": "CountGuard", "Title": "Exact returns on two workloads",
                          "Description": "Routine exact-count shares from Table I and three paired confirmation orders."})
    # Matplotlib measures with the original OTFs. Embed their web subsets for offline viewing.
    svg = output.getvalue().replace("'Inter'", f"'{FAMILY}'").replace("<defs>", svg_type() + "<defs>", 1)
    (HERE / name).write_text("\n".join(line.rstrip() for line in svg.splitlines()) + "\n")

if __name__ == "__main__":
    for style in ("Regular", "SemiBold"):
        font_manager.fontManager.addfont(FONT_SOURCE / f"Inter-{style}.otf")
    settings = {"svg.fonttype":"none", "svg.hashsalt":"CountGuard-utility",
                "font.family":"Inter"}
    with mpl.rc_context(settings):
        policies, orders = source_values()
        draw(policies, orders, False)
        draw(policies, orders, True)
