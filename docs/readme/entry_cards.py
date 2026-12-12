"""Five linked illustrations for the GitHub README and the project reader."""
from html import escape

from web_style import ROOT, ICE, BLUE, INK, NIGHT_RULE, NAVY, RULE, SURFACE, PAPER, svg_type

ASSETS = ROOT / "docs/project/assets"

# A 24-unit drawing grid keeps all five silhouettes at the same visual weight.
CARDS = (
    ("paper", "Paper",
     '<path d="M5 2.5h9l5 5v14H5zM14 3v5h5M8.5 12h7M8.5 16h5"/>'),
    ("film", "12-second demo",
     '<rect x="1.8" y="4" width="20.4" height="15.8" rx="3"/>'
     '<path d="m10 8 6.5 4-6.5 4z" fill="currentColor" stroke="none"/>'),
    ("demo", "Try one decision",
     '<path d="M6.5 12H9c4 0 2-6.5 6-6.5h6M9 12c4 0 2 6.5 6 6.5h6M18 2.4l3.2 3.1-3.2 3.1M18 15.4l3.2 3.1-3.2 3.1"/>'
     '<circle cx="4.1" cy="12" r="2.3"/>'),
    ("run", "Run locally",
     '<rect x="1.8" y="4" width="20.4" height="15.8" rx="2.5"/>'
     '<path d="m6 9 3 3-3 3M12 15h5"/>'),
    ("zh", "中文导览",
     '<path d="M2 6.5h12M8 3v3.5M5 10a19 19 0 0 0 6 6M11.5 6.5c-1 4.4-4.3 8.2-9 10.5M12 21l5-12 5 12M14 17.5h6"/>'),
)


def card(key, label, icon, index):
    # The links themselves meet edge to edge. Each internal gutter is divided
    # between two illustrations so the first and last cards align with the cover.
    x = 1 if index == 0 else 9
    end = 331 if index == len(CARDS) - 1 else 323
    family = ('style="font-family:PingFang SC,Microsoft YaHei,Noto Sans CJK SC,sans-serif"'
              if key == "zh" else '')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="332" height="164" viewBox="0 -6 332 164">
<title>{escape(label)}</title>
{svg_type()}
<style>
.sheet {{ fill:{SURFACE}; stroke:{RULE}; }}
.symbol {{ color:{BLUE}; }}
text {{ fill:{INK}; }}
@media (prefers-color-scheme: dark) {{
 .sheet {{ fill:{NAVY}; stroke:{NIGHT_RULE}; }}
 .symbol {{ color:{ICE}; }}
 text {{ fill:{PAPER}; }}
}}
</style>
<rect class="sheet" x="{x}" y="1" width="{end-x}" height="156" rx="12" stroke-width="2"/>
<g class="symbol" stroke="currentColor" fill="none" stroke-linecap="round" stroke-linejoin="round">
  <g transform="translate({x+26} 23) scale(2.12)" stroke-width="1.65">{icon}</g>
  <path d="M{end-48} 51l19-19m-18 0h18v18" stroke-width="3.1"/>
</g>
<text x="{x+27}" y="126" font-size="30" font-weight="600" letter-spacing="-.85" {family}>{escape(label)}</text>
</svg>
'''


if __name__ == "__main__":
    for index, (key, title, icon) in enumerate(CARDS):
        (ASSETS / f"link-{key}.svg").write_text(card(key, title, icon, index), encoding="utf-8")
