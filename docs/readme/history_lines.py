"""Draw the two session schematics used by the replay reader."""

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "docs/project/assets"
STUDY = ROOT / "data/results/r32/pooling_r16_deepseek.csv"


def paths(count, shared):
    """One strand per session. Curve positions are illustrative, never sample identifiers."""
    for index in range(count):
        phase = (index / (count - 1) - .5) * 2
        x0 = -45
        y0 = 337 + phase * 270
        y1 = 350 + phase * 250
        y2 = 300 - phase * 210
        y3 = 300 + phase * 218
        if shared:
            curve = (f"M{x0},{y0:.2f} C205,{y1-222:.2f} 197,{y2+208:.2f} 377,{y2:.2f} "
                     f"S530,{316+55*phase:.2f} 683,{307+phase*63:.2f} "
                     f"C859,{307+phase*67:.2f} 840,{379+phase*14:.2f} 1120,{300+phase*34:.2f}")
        else:
            curve = (f"M{x0},{y0:.2f} C218,{y1+183:.2f} 210,{y2-193:.2f} 396,{y2-13:.2f} "
                     f"S589,{468+phase*232:.2f} 724,{306+phase*194:.2f} "
                     f"C915,{124+phase*197:.2f} 888,{y3+293:.2f} 1100,{y3-30:.2f}")
        alpha = .35 + .56 * abs(phase) ** .68
        yield f'  <path opacity="{alpha:.3f}" d="{curve}"/>'


def render(shared, count):
    title = "One shared release history" if shared else "Separate release histories"
    colors = (["#33867a", "#c2fdec", "#5bbaac", "#e5ffd4", "#88cfc1"] if shared else
              ["#704138", "#f69a6b", "#f8d9ca", "#ec724d", "#ffbb7b"])
    stops = "".join(f'<stop offset="{p}%" stop-color="{c}"/>' for p, c in zip((0,28,49,77,100),colors))
    lines = "\n".join(paths(count, shared))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="620" viewBox="0 0 1080 620" role="img">
<title>{title}</title>
<desc>{count} lines stand for {count} sessions. The shape depicts the choice of ledger, not a timeline.</desc>
<defs>
  <linearGradient id="ink" gradientUnits="userSpaceOnUse" x2="1080">{stops}</linearGradient>
  <linearGradient id="fade"><stop stop-color="white" stop-opacity="0"/><stop offset=".28" stop-color="white"/><stop offset=".93" stop-color="white"/><stop offset="1" stop-color="white" stop-opacity="0"/></linearGradient>
  <mask id="edge"><rect width="1080" height="620" fill="url(#fade)"/></mask>
</defs>
<g fill="none" stroke-width="1.3" stroke="url(#ink)" mask="url(#edge)">
{lines}
</g></svg>
'''



def plate(row):
    """The two measures share a linear scale and start at zero."""
    import base64
    faces = []
    for weight in (400, 600):
        font = (ASSETS / f"type/countguard-{weight}.woff").read_bytes()
        data = base64.b64encode(font).decode("ascii")
        faces.append(f"@font-face{{font-family:Inter;font-weight:{weight};src:url(data:font/woff;base64,{data})}}")
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1440" height="295" viewBox="0 0 1440 295">',
        '<title>Same queries, two release histories</title>',
        '<style>' + ''.join(faces) + 'text{font-family:Inter,Arial,sans-serif;fill:#122f30}</style>',
        '<rect width="1440" height="295" fill="#f6f7f1"/>',
        '<path d="M720 40V257" stroke="#bdcbc4" stroke-width="2"/>'
    ]
    columns = [
        ("Withheld counts recovered", "withheld_derivable_value_matched"),
        ("Counts released exactly", "released"),
    ]
    settings = [
        ("Separate", "per_session_pooled", "#b5552a"),
        ("Shared", "one_ledger", "#147a70"),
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
                f'<path d="M157 {y}h360" stroke="#dce3dc" stroke-width="3"/>',
                f'<path d="M157 {y}h{length:.3f}" stroke="{color}" stroke-width="24"/>',
                f'<path d="M157 {y-18}v36" stroke="{color}" stroke-width="3"/>',
                f'<text x="624" y="{y+15}" font-size="45" letter-spacing="-1.6" font-weight="600" text-anchor="end">{value}</text>',
            ])
        parts.append('</g>')
    return "\n".join(parts + ["</svg>"]) + "\n"


if __name__ == "__main__":
    with STUDY.open() as data:
        study, = csv.DictReader(data)
    for name in ("separate", "shared"):
        graphic = render(name == "shared", int(study["sessions"]))
        (ASSETS / f"history-{name}.svg").write_text(graphic, encoding="utf-8")
    (ASSETS / "ledger-comparison.svg").write_text(plate(study), encoding="utf-8")
