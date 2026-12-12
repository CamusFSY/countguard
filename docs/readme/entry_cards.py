"""Compact, independently linked resource badges for the GitHub README."""
from html import escape

from web_style import BLUE, ICE, NAVY, NIGHT_CARD, NIGHT_TEXT, PAPER, ROOT, svg_type

ASSETS = ROOT / "docs/project/assets"
# Natural widths in CSS pixels. A narrow README can wrap between links.
BADGES = (
    ("site", "Project page", "", 98),
    ("paper", "Paper", "PDF", 95),
    ("film", "Demo", "0:12", 108),
    ("demo", "Try a case", "", 81),
    ("run", "Run locally", "", 84),
    ("zh", "中文导览", "", 72),
)
HEIGHT = 26


def badge(key, label, info, width):
    film = key == "film"
    split = width - 43 if info else width
    title = escape(label + (" · " + info if info else ""))
    family = (' style="font-family:PingFang SC,Microsoft YaHei,Noto Sans CJK SC,sans-serif"'
              if key == "zh" else "")
    size, tracking = (12.3, .55) if key == "zh" else (12.7, -.27)
    # Only playback needs a glyph. Short headings describe the rest.
    if key == "site":
        theme = f""".plate {{fill:{BLUE};stroke:{BLUE}}}
        .label {{fill:{PAPER}}} .note {{fill:#e1f3ff}} .cut {{stroke:#63b4e8}}
        @media (prefers-color-scheme:dark) {{
          .plate {{fill:{ICE};stroke:{ICE}}} .label,.note {{fill:{NAVY}}} .cut {{stroke:#5084ad}}
        }}"""
    else:
        theme = f""".plate {{fill:{PAPER};stroke:#bbcadb}}
        .label {{fill:{NAVY}}} .note {{fill:#506581}} .cut {{stroke:#bbcadb}}
        @media (prefers-color-scheme:dark) {{
          .plate {{fill:{NIGHT_CARD};stroke:#4b6380}} .label {{fill:{PAPER}}}
          .note {{fill:{NIGHT_TEXT}}} .cut {{stroke:#4b6380}}
        }}"""
    content = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{HEIGHT}" viewBox="0 0 {width} {HEIGHT}">',
        f'<title>{title}</title>', svg_type(), f'<style>{theme}</style>',
        f'<rect class="plate" x=".5" y=".5" width="{width - 1}" height="{HEIGHT - 1}" rx="4.5"/>',
    ]
    if film:
        content.append('<path class="label" d="M8.5 8.3l7.9 4.7-7.9 4.7Z"/>')
    content.append(f'<text class="label" x="{split / 2 + (6 if film else 0)}" y="17.4" text-anchor="middle" '
                   f'font-size="{size}" letter-spacing="{tracking}" font-weight="600"{family}>{escape(label)}</text>')
    if info:
        content.extend([
            f'<path class="cut" d="M{split + .5} 6v14"/>',
            f'<text class="note" x="{split + 21.5}" y="17.2" text-anchor="middle" font-size="11.6" '
            f'font-weight="600">{escape(info)}</text>',
        ])
    return "\n".join([*content, "</svg>", ""])


if __name__ == "__main__":
    for key, label, info, width in BADGES:
        (ASSETS / f"link-{key}.svg").write_text(badge(key, label, info, width), encoding="utf-8")
