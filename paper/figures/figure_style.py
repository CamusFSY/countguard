"""Drawing coordinates are printer's points at the final paper size."""
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Circle, FancyArrowPatch, Rectangle

INK = '#17232a'
MUTED = '#4c585e'
BLUE = '#00689d'
ORANGE = '#ae4a00'
LINE = '#a7b0b4'
FAINT = '#e2e7e8'
PALE = '#eef5f8'
PAPER = Path(__file__).resolve().parents[1]
plt.rcParams.update({'font.family': 'serif', 'font.serif': ['STIXGeneral', 'Times New Roman', 'Times'],
                     'mathtext.fontset': 'stix', 'svg.fonttype': 'none', 'pdf.fonttype': 42,
                     'svg.hashsalt': 'countguard-icde', 'axes.unicode_minus': False})


class Plate:
    def __init__(self, width, height):
        self.fig = plt.figure(figsize=(width / 72, height / 72), facecolor='white')
        self.ax = self.fig.add_axes([0, 0, 1, 1], xlim=(0, width), ylim=(height, 0))
        self.ax.set_axis_off()

    def text(self, x, y, label, size=8, *, color=INK, bold=False, italic=False, align='left', gid=None):
        t = self.ax.text(x, y, label, ha=align, va='center', fontsize=size, color=color,
                         linespacing=1, weight='bold' if bold else 'normal',
                         style='italic' if italic else 'normal', zorder=5)
        if gid:
            t.set_gid(gid)
        return t

    def line(self, x1, y1, x2, y2, color=LINE, width=.65, style='-', z=1):
        self.ax.add_line(Line2D([x1, x2], [y1, y2], color=color, lw=width, linestyle=style,
                                solid_capstyle='butt', dash_capstyle='butt', zorder=z))

    def rect(self, x, y, w, h, fill='none', edge='none', width=.6):
        self.ax.add_patch(Rectangle((x, y), w, h, facecolor=fill, edgecolor=edge, lw=width, zorder=0))

    def arrow(self, x1, y1, x2, y2, color=MUTED):
        self.ax.add_patch(FancyArrowPatch((x1, y1),(x2, y2), arrowstyle='-|>', mutation_scale=6.2,
                                          lw=.7, color=color, shrinkA=0, shrinkB=0, zorder=2))

    def step(self, n, x, y, title, *, color=INK, size=9.4):
        self.ax.add_patch(Circle((x + 4.2, y), 4.1, lw=.65, ec=color, fc='white', zorder=3))
        self.text(x + 4.2, y + .05, str(n), 6.6, color=color, bold=True, align='center')
        self.text(x + 11, y, title, size, bold=True, color=color)

    def save(self, stem, formats=('svg','pdf')):
        stem = Path(stem)
        stem.parent.mkdir(parents=True, exist_ok=True)
        for ext in formats:
            opts = {'metadata': {'Date': None}} if ext == 'svg' else ({'metadata': {'CreationDate': None, 'ModDate': None}} if ext == 'pdf' else {'dpi': 180})
            output = stem.with_suffix('.' + ext)
            self.fig.savefig(output, format=ext, **opts)
            if ext == 'svg':
                output.write_text('\n'.join(line.rstrip() for line in output.read_text().splitlines()) + '\n')
        plt.close(self.fig)
