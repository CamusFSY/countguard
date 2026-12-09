"""Make an editable focus-and-context plate from a console capture and two log entries."""

import base64
from html import escape
from pathlib import Path
from textwrap import wrap


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PAPER, COPPER, RULE = "#f5f3ec", "#a14722", "#b8beb8"
STYLE = """
text{font-family:Arial,Helvetica,sans-serif;fill:#202f34}
.serif{font-family:Georgia,'Liberation Serif','Times New Roman',serif}
.mono{font-family:'DejaVu Sans Mono',Consolas,monospace}
.muted{fill:#506064}
.copper{fill:#99401b}
"""

def label(x, y, value, size, css="", weight="400"):
    return (f'<text x="{x}" y="{y}" font-size="{size}" class="{css}" '
            f'font-weight="{weight}">{escape(str(value))}</text>')

def line(path, color, width=1):
    return f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linejoin="round"/>'

def screen(image, x, y, width, height):
    png = base64.b64encode(image.read_bytes()).decode("ascii")
    return (f'<g id="researcher-screen"><image x="{x}" y="{y}" width="{width}" height="{height}" '
            f'preserveAspectRatio="none" xlink:href="data:image/png;base64,{png}"/>'
            f'<rect x="{x}" y="{y}" width="{width}" height="{height}" fill="none" stroke="#acb4b1"/></g>')

def entry(data, x, y, *, active, mobile):
    group = f'Request {data["query"]} · {data["group"]}'
    title_size = (32 if mobile else 42) if active else (22 if mobile else 27)
    rendered = [
        f'<g id="request-{data["query"]}">',
        label(x, y, group, 14 if mobile else 16, "mono muted"),
        label(x, y + title_size + 4, data["decision"].capitalize(), title_size,
              "serif copper" if active else "serif"),
    ]
    reason_y = y + title_size + (25 if mobile else 30)
    for i, part in enumerate(wrap(data["rule"], width=34 if mobile else 30,
                                  break_long_words=False, break_on_hyphens=False)):
        rendered.append(label(x, reason_y + i * (19 if mobile else 22),
                              part, 15 if mobile else 17, "muted"))
    rendered.append('</g>')
    return '\n'.join(rendered)

def make_svg(capture, mobile):
    mode = "mobile" if mobile else "desktop"
    geometry = capture[mode]
    first, second = capture["entries"]
    image = HERE / "client-result-mobile.png" if mobile else ROOT / "demo/assets/routine-task.png"
    if mobile:
        width, sx, sy, sw = 390, 25, 43, 350
    else:
        width, sx, sy, sw = 1100, 22, 23, 725
    sh = round(sw * geometry["height"] / geometry["width"], 2)
    row_y = round(sy + sh * geometry["blocked_midpoint"], 2)
    elements = [screen(image, sx, sy, sw, sh)]
    if mobile:
        elements.append(label(sx, 26, "Routine task · grouped by sex", 15, "mono"))
        top = round(sy + sh + 43)
        elements.append(label(35, top, "Output check", 27, "serif"))
        elements.append(label(204, top-2, "Session log excerpt", 13, "muted"))
        dot, tx = 13, 35
        y1, y2 = top+32, top+124
        a, b = y1+22, y2+34
        left = round(sx + sw * geometry["blocked_left"], 2)
        elements.append(line(f"M{left},{row_y} H{dot} V{b}", COPPER, 1.5))
        height = round(y2+108)
    else:
        dot, tx = 797, 820
        top = 59
        elements.extend([label(dot, top, "Output check", 34, "serif"),
                         label(dot, top+26, "Session log excerpt", 16, "muted")])
        y1, y2 = top+77, top+202
        a, b = y1+25, y2+41
        right = round(sx + sw * geometry["blocked_right"], 2)
        elements.append(line(f"M{right},{row_y} H767 V{b} H{dot}", COPPER, 1.7))
        elements.append(line(f"M{dot},{a} V{b}", RULE, 1.5))
        height = round(max(sy+sh+23, y2+154))
    elements.extend([
        f'<circle cx="{dot}" cy="{a}" r="4.5" fill="{PAPER}" stroke="#687775" stroke-width="1.5"/>',
        f'<circle cx="{dot}" cy="{b}" r="5.5" fill="{COPPER}"/>',
        entry(first, tx, y1, active=False, mobile=mobile),
        entry(second, tx, y2, active=True, mobile=mobile),
    ])
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
           f'width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">\n'
           '<title id="title">One blocked total in the CountGuard console</title>\n'
           '<desc id="desc">An actual researcher screen and two selected entries from the same trusted decision log. '
           'The earlier breakdown suppressed a cell. On the following request the gateway blocked the total.</desc>\n'
           f'<style>{STYLE}</style><rect width="{width}" height="{height}" fill="{PAPER}"/>\n'
           + '\n'.join(elements) + '\n</svg>\n')
    name = "console-views-mobile.svg" if mobile else "console-views.svg"
    (HERE / name).write_text(svg, encoding="utf-8")
    return svg, width, height
