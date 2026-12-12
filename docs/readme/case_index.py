"""Clickable case illustrations for GitHub and the offline reader."""
from html import escape
import json
from pathlib import Path

from decision_room import READING_ORDER
from web_style import INK, BLUE, WASH, RUST, AMBER, SURFACE, PAPER, STEEL, svg_type

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / 'docs/project/assets'
LABELS = {
    "s3": ("Totals", "合计请求"),
    "s5": ("Audit log", "核对日志"),
    "s1": ("Overlap", "两张报表"),
    "s2": ("AI replay", "智能体重放"),
    "s4": ("Your query", "自己提问"),
}


def draw(key, lang, alt):
    """Use the public states. No marker is sized from an underlying withheld count."""
    name = LABELS[key][lang == "zh"]
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="272" height="234" viewBox="0 0 272 234">',
        f'<title>{escape(name)}</title><desc>{escape(alt)}</desc>', svg_type(),
        f'<rect width="272" height="234" fill="{SURFACE}"/>',
        f'<text x="20" y="36" fill="{BLUE}" font-weight="600" font-size="24">{key.upper()}</text>',
        f'<path d="M236 22h15v15m-1-14-17 17" fill="none" stroke="{BLUE}" stroke-width="3" stroke-linejoin="round"/>',
        f'<g fill="none" stroke="{BLUE}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round">',
    ]
    if key == "s3":
        parts += [f'<circle cx="{62+17*x}" cy="{87+18*y}" r="6.6" fill="{BLUE}" stroke="none"/>'
                  for y in range(3) for x in range(4)]
        parts += ['<path d="M131 105h23m-11.5-11.5v23"/>',
                  f'<rect x="174" y="75" width="51" height="59" rx="8" stroke="{RUST}" fill="{AMBER}" stroke-width="3"/>',
                  f'<path d="M191 96q0-9 9-9c11 0 12 12 5 16q-6 3-6 8m0 10v.2" stroke="{RUST}" stroke-width="5"/>']
    elif key == "s5":
        parts += [f'<rect x="82" y="55" width="108" height="104" rx="7" fill="{PAPER}"/>',
                  f'<path d="M103 78h60M103 95h40M103 112h24M103 129h19" stroke="{STEEL}"/>',
                  f'<circle cx="166" cy="122" r="30" fill="{WASH}"/>',
                  '<path d="M188 144l23 23" stroke-width="8"/>',
                  f'<text x="166" y="130" text-anchor="middle" stroke="none" font-size="24" font-weight="600" fill="{BLUE}">363</text>']
    elif key == "s1":
        parts += [f'<circle cx="110" cy="106" r="52" fill="{WASH}"/>',
                  f'<clipPath id="disk"><circle cx="162" cy="106" r="52"/></clipPath>',
                  f'<g clip-path="url(#disk)" stroke="{RUST}" stroke-width="2.8">' +
                  ''.join(f'<path d="M{x} 167l84-120"/>' for x in range(30,228,13)) + '</g>',
                  f'<circle cx="162" cy="106" r="52" stroke="{RUST}"/>']
    elif key == "s2":
        parts += [f'<path d="M65 105h26c42 0 25-38 62-38h47M91 105c42 0 25 38 62 38h47"/>',
                  '<path d="M180 49l20 18-20 18"/>',
                  f'<path d="M180 125l20 18-20 18" stroke="{RUST}"/>',
                  f'<circle cx="65" cy="105" r="12" fill="{WASH}"/>',
                  f'<circle cx="152" cy="67" r="8" fill="{BLUE}"/>',
                  f'<circle cx="152" cy="143" r="8" fill="{AMBER}" stroke="{RUST}"/>']
    else:
        parts += [f'<rect x="64" y="55" width="144" height="103" rx="11" fill="{PAPER}"/>',
                  f'<path d="M64 80h144" stroke="{BLUE}"/>',
                  f'<path d="M80 68h1m11 0h1m11 0h1" stroke="{STEEL}" stroke-width="5"/>',
                  '<path d="M91 100l20 18-20 18" stroke-width="6"/>',
                  f'<path d="M127 136h42" stroke="{RUST}" stroke-width="6"/>']
    faces = ' style="font-family:PingFang SC,Microsoft YaHei,Noto Sans CJK SC,sans-serif"' if lang == 'zh' else ''
    parts += ['</g>',f'<text x="136" y="209"{faces} font-size="30" font-weight="600" fill="{INK}" '
              f'letter-spacing="-.7" text-anchor="middle">{escape(name)}</text>', '</svg>']
    return '\n'.join(parts) + '\n'


def case_links(scenes, lang, prefix=""):
    """Five independent links. GitHub does not need an image map or JavaScript."""
    previews = []
    for scene in scenes:
        sid = scene["id"]
        slug = sid + "-" + scene["name"].lower().replace(" ", "-")
        href = ('scenarios.md' if lang == 'en' else 'scenarios.zh-CN.md') if prefix else ''
        title = escape(scene["decision"][lang]["title"], quote=True)
        previews.append(f'<a href="{prefix}{href}#{slug}"><img src="{prefix}assets/cases/{sid}-{lang}.svg" '
                        f'width="19%" alt="{sid.upper()} · {title}"></a>')
    return '<p align="center">\n  ' + '\n  '.join(previews) + '\n</p>'


if __name__ == "__main__":
    dest = ASSETS / "cases"
    dest.mkdir(exist_ok=True)
    decisions = json.loads((ASSETS.parent / "tour-decisions.json").read_text())
    for key in READING_ORDER:
        for lang in ("en", "zh"):
            (dest / f"{key}-{lang}.svg").write_text(draw(key, lang, decisions[key][lang]["alt"]), encoding="utf-8")
