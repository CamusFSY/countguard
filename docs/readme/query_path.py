"""Lay out the editable query-path SVG in a wide and a narrow reading order."""

from pathlib import Path

HERE = Path(__file__).resolve().parent
STYLE = """
text { font-family: -apple-system,BlinkMacSystemFont,'Segoe UI',Arial,sans-serif; fill:#1c3931 }
.title { font-size:22px; font-weight:700; letter-spacing:-.55px }
.body { font-size:16px }
.small { font-size:14px }
.paper { fill:#fffefa; stroke:#aabdb1; stroke-width:1.2 }
.wire { fill:none; stroke:#526f61; stroke-width:2.2; stroke-linecap:round; stroke-linejoin:round }
.glyph { fill:none; stroke:#386450; stroke-width:1.9; stroke-linecap:round; stroke-linejoin:round }
.on-dark { fill:#f7faf4 }
.soft { fill:#cce4d3 }
"""
SYMBOLS = """
<marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="9" markerHeight="9" markerUnits="userSpaceOnUse" orient="auto"><path d="M1 1 8 5 1 9" fill="none" stroke="#526f61" stroke-width="1.8"/></marker>
<g id="request" class="glyph"><path d="M3 2h17l7 7v23H3z M20 2v8h7 M8 16h14 M8 21h9 M8 26h12"/></g>
<g id="ledger" fill="none" stroke="#c0e2c6" stroke-width="1.7" stroke-linejoin="round"><path d="M1 7h27v19H1z M4 4h27v19 M7 1h27v19 M6 13h17 M6 18h17 M12 8v18"/></g>
"""

def card(x, y, width, title, lines, *, input_card=False):
    height = 80 if len(lines) == 1 else 94
    start = 61 if input_card else 17
    icon = '<use href="#request" x="16" y="22"/>' if input_card else ''
    body = ''.join(f'<text class="body" x="{start}" y="{57 + 19*i}">{line}</text>'
                   for i, line in enumerate(lines))
    return f'''<g transform="translate({x} {y})">
<rect class="paper" width="{width}" height="{height}" rx="5"/>
{icon}<text class="title" x="{start}" y="32">{title}</text>{body}
</g>'''

def audit(x, y, width):
    return f'''<g transform="translate({x} {y})">
<rect width="{width}" height="171" rx="6" fill="#183e36"/>
<text class="title on-dark" x="20" y="34">Audit each cell</text>
<text class="body soft" x="20" y="65">Check the public group first.</text>
<text class="body soft" x="20" y="88">Compare with earlier releases.</text>
<path d="M0 104H{width}" stroke="#537465"/>
<use href="#ledger" x="20" y="124"/>
<text x="67" y="132" class="body on-dark" font-weight="650">Shared release ledger</text>
<text x="67" y="153" class="small soft">One per dataset version</text>
</g>'''

def arrow(path):
    return f'<path class="wire" d="{path}" marker-end="url(#arrow)"/>'

def render(mobile):
    if mobile:
        width, height = 390, 445
        elements = [
            arrow("M195 96V121"),
            '<path class="wire" d="M195 297v17M101 314h188"/>',
            arrow("M101 314v19"), arrow("M289 314v19"),
            card(22, 16, 346, "Aggregate SQL", ["A count for each group."], input_card=True),
            audit(22, 126, 346),
            card(15, 338, 173, "Researcher", ["Exact count", "or a status"]),
            card(200, 338, 175, "Trusted checker", ["True count", "and decision"]),
        ]
    else:
        width, height = 960, 242
        elements = [
            arrow("M249 121h48"),
            '<path class="wire" d="M621 121h35M656 66v110"/>',
            arrow("M656 66h38"), arrow("M656 176h38"),
            card(20, 81, 229, "Aggregate SQL", ["One count per group."], input_card=True),
            audit(302, 36, 319),
            card(700, 26, 239, "Researcher", ["Exact count or a status"]),
            card(700, 136, 239, "Trusted checker", ["True count and decision"]),
        ]
    content = '\n'.join(elements)
    font_adjust = '.title {font-size:19px}' if mobile else ''
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-labelledby="title desc">
<title id="title">One release ledger per dataset</title>
<desc id="desc">The gateway checks each aggregate cell against prior releases. A researcher receives an exact count or a status. The trusted checker sees the true count and decision.</desc>
<style>{STYLE}{font_adjust}</style><defs>{SYMBOLS}</defs>
<rect width="{width}" height="{height}" fill="#f6f7f1"/>
{content}
</svg>\n'''
    filename = "query-path-mobile.svg" if mobile else "query-path.svg"
    (HERE / filename).write_text(svg)

if __name__ == "__main__":
    render(False)
    render(True)
