"""Draw a shared-scale forest plot from the archived diagnosis estimates."""

import csv
from io import BytesIO
from pathlib import Path

from matplotlib.figure import Figure
from PIL import Image

HERE = Path(__file__).resolve().parent
DATA = HERE.parents[1] / "data/results/r16_deepseek_agent_summary.csv"
POLICIES = (("D1-primary", "Primary rules"), ("R16-LG-standard", "CG-standard"), ("R16-LG-strict", "CG-strict"))
COHORTS = (("uc", "Colitis", "o"), ("epilepsy", "Epilepsy", "D"))
PAPER, INK, MUTED, RULE, BLUE = "#faf8f1", "#202639", "#505867", "#d4d0c8", "#394d9b"


def render(data, mobile):
    width, height = (384, 490) if mobile else (960, 314)
    inset = 16 if mobile else 24
    fig = Figure(figsize=(width / 96, height / 96), facecolor=PAPER)
    ax = fig.add_axes((0, 0, 1, 1), xlim=(0, width), ylim=(height, 0), facecolor=PAPER)
    ax.set_axis_off()

    def text(x, y, s, size=14, *, align="left", color=INK, serif=False, bold=False):
        ax.text(x, y, s, ha=align, va="center", fontsize=size * .75, color=color,
                fontfamily="STIXGeneral" if serif else "DejaVu Sans",
                fontweight="bold" if bold else "normal")

    sample_sizes = {}
    for code, _, _ in COHORTS:
        sample_sizes[code], = {int(data[key, code]["n"]) for key, _ in POLICIES}
    x0, x1 = (88, 249) if mobile else (315, 660)
    x_mid = (x0 + x1) / 2
    text(inset, 24, "Diagnosis prediction", 26, serif=True)
    text(inset, 48, f'{sample_sizes["uc"]} colitis and {sample_sizes["epilepsy"]} epilepsy sessions per policy',
         13, color=MUTED)
    top, bottom = (94, 445) if mobile else (92, 265)
    ax.hlines(66, inset, width-inset, color=RULE, lw=.7)
    if not mobile:
        text(inset, 83, "Policy", 13, color=MUTED)
        text(157, 83, "Diagnosis", 13, color=MUTED)
        text(width-inset, 83, "Estimate [95% bootstrap CI]", 14, color=MUTED, align="right")
    else:
        text(width-inset, 83, "Estimate [95% CI]", 12, color=MUTED, align="right")
    text(x_mid, 81, "Chance", 12, align="center", color=MUTED)
    ax.vlines(x_mid, top, bottom, color="#7e8490", lw=1, linestyles=(0, (3, 3)))

    for i, (key, name) in enumerate(POLICIES):
        if mobile:
            group_y = 113 + 118*i
            text(inset, group_y, name, 16, bold=True)
            ys = (group_y + 31, group_y + 67)
        else:
            first_y = 112 + i*65
            ys = (first_y, first_y+25)
            text(inset, first_y+12, name, 16)
        if i:
            ax.hlines(ys[0] - (49 if mobile else 21), inset, width-inset, color=RULE, lw=.6)
        for y, (code, disease, shape) in zip(ys, COHORTS):
            row = data[key, code]
            score, low, high = (float(row[c]) for c in ("balanced_accuracy", "ci_lo", "ci_hi"))
            if not 0 <= low <= score <= high <= 1:
                raise ValueError(f"Invalid interval for {key} and {code}")
            text(inset if mobile else 157, y, disease, 14, color=MUTED)
            ax.hlines(y, x0, x1, color="#e0ded7", lw=.6, zorder=0)
            xp, xl, xh = [x0 + a*(x1-x0) for a in (score, low, high)]
            ax.hlines(y, xl, xh, color=BLUE, lw=1.9)
            ax.vlines((xl, xh), y-3.5, y+3.5, color=BLUE, lw=1.1)
            ax.plot(xp, y, marker=shape, ms=5.5, mec=BLUE, mew=1.3,
                    mfc=BLUE if code=="uc" else PAPER, zorder=3)
            if mobile:
                text(width-inset, y-5, f"{score:.3f}", 18, align="right", serif=True, color=BLUE)
                text(width-inset, y+10, f"[{low:.3f}, {high:.3f}]", 12.5, align="right", color=MUTED)
            else:
                text(754, y, f"{score:.3f}", 21, align="right", serif=True, color=BLUE)
                text(width-inset, y, f"[{low:.3f}, {high:.3f}]", 14, align="right")
    ax.hlines(bottom+4, x0, x1, color="#999ca3", lw=.75)
    for v in (0, .5, 1):
        x = x0 + v*(x1-x0)
        ax.vlines(x, bottom+4, bottom+9, color=MUTED, lw=.7)
        text(x, bottom+22, f"{v:g}", 12, align="center", color=MUTED)
    text(x_mid, bottom+38, "Balanced accuracy", 12, align="center", color=MUTED)
    buf = BytesIO()
    fig.savefig(buf, format="png", dpi=170, facecolor=PAPER)
    buf.seek(0)
    filename = "accuracy-mobile.webp" if mobile else "accuracy.webp"
    with Image.open(buf) as im:
        im.convert("RGB").save(HERE / filename, lossless=True, method=6)


if __name__ == "__main__":
    with DATA.open(encoding="utf-8", newline="") as stream:
        records = {(r["gateway"], r["diag"]): r for r in csv.DictReader(stream)}
    for mobile in (False, True):
        render(records, mobile)
