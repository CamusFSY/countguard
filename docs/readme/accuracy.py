"""Draw the README's agent-accuracy intervals from the deposited result rows."""

import csv
from io import BytesIO
from pathlib import Path

from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from matplotlib.font_manager import FontProperties
from PIL import Image


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FONTS = ROOT / "video/public/fonts"
DATA = ROOT / "data/results/r16_deepseek_agent_summary.csv"
POLICIES = [
    ("D1-primary", "Primary rules", "#83533b", "o"),
    ("R16-LG-standard", "CG-standard", "#3b796c", "D"),
    ("R16-LG-strict", "CG-strict", "#21574c", "s"),
]
PAPER, INK, MUTED, RULE = "#f7f8f2", "#1d3830", "#4d6559", "#ccdad0"


def font(file, size):
    return FontProperties(fname=str(FONTS / file), size=size)


def render(records, mobile):
    size = (4.6, 4.1) if mobile else (10.5, 2.55)
    fig = Figure(figsize=size, facecolor=PAPER)
    FigureCanvasAgg(fig)
    label = font("Inter-Medium.otf", 11.2 if mobile else 12)
    heading = font("InterDisplay-Bold.otf", 15 if mobile else 17)
    ticks = font("JetBrainsMono-Regular.ttf", 9 if mobile else 10)
    scores = font("JetBrainsMono-Medium.ttf", 10 if mobile else 12)
    if mobile:
        bounds = [(0.30, 0.60, 0.49, 0.235), (0.30, 0.13, 0.49, 0.235)]
    else:
        bounds = [(0.19, 0.23, 0.275, 0.51), (0.62, 0.23, 0.275, 0.51)]

    for index, (diagnosis, name) in enumerate([("uc", "Ulcerative colitis"), ("epilepsy", "Epilepsy")]):
        ax = fig.add_axes(bounds[index], facecolor=PAPER)
        ax.set_xlim(-0.016, 1.016)
        ax.set_ylim(-0.5, 2.5)
        ax.set_xticks([0, 0.5, 1], ["0", "0.50", "1.0"], fontproperties=ticks)
        ax.set_yticks([])
        ax.spines[["left", "right", "top"]].set_visible(False)
        ax.spines["bottom"].set_color(RULE)
        ax.tick_params(axis="x", length=3, color=RULE, labelcolor=MUTED, pad=4)
        ax.axvline(0.5, color="#809489", linestyle=(0, (2, 3)), linewidth=1.1)
        n = int(records[POLICIES[0][0], diagnosis]["n"])
        ax.text(0, 1.18, f"{name}  ·  {n} sessions", transform=ax.transAxes,
                fontproperties=heading, color=INK, va="bottom")

        for y, (key, legend, color, mark) in zip((2, 1, 0), POLICIES):
            row = records[key, diagnosis]
            estimate, low, high = (float(row[col]) for col in ("balanced_accuracy", "ci_lo", "ci_hi"))
            assert 0 <= low <= estimate <= high <= 1 and int(row["n"]) == n
            ax.hlines(y, 0, 1, color=RULE, linewidth=0.55, zorder=0)
            ax.errorbar(estimate, y, xerr=[[estimate - low], [high - estimate]], fmt=mark,
                        color=color, markersize=6.6, capsize=4, elinewidth=2, markeredgewidth=1.5,
                        markerfacecolor=PAPER if key == "R16-LG-standard" else color)
            if mobile or index == 0:
                ax.text(-0.05, y, legend, transform=ax.get_yaxis_transform(), ha="right",
                        va="center", color=INK, fontproperties=label)
            ax.text(1.06, y, f"{estimate:.3f}", transform=ax.get_yaxis_transform(),
                    va="center", color=INK, fontproperties=scores)

    buffer = BytesIO()
    fig.savefig(buffer, format="png", dpi=160, facecolor=PAPER)
    buffer.seek(0)
    filename = "accuracy-mobile.webp" if mobile else "accuracy.webp"
    with Image.open(buffer) as image:
        image.convert("RGB").save(HERE / filename, lossless=True, method=6)


if __name__ == "__main__":
    with DATA.open(newline="") as stream:
        records = {(row["gateway"], row["diag"]): row for row in csv.DictReader(stream)}
    render(records, mobile=False)
    render(records, mobile=True)
