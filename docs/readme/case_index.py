"""A compact chapter index for the GitHub guides and the offline reader."""
from html import escape
import json

from decision_room import READING_ORDER
from web_style import BLUE, ICE, INK, MUTED, NIGHT_RULE, NIGHT_TEXT, PAPER, ROOT, RULE, svg_type

ASSETS = ROOT / "docs/project/assets"
WIDTH, HEIGHT = 320, 116


def draw(scene, lang, question):
    """The start time points into the research film. Each link opens a case."""
    code = scene["id"].upper()
    label = scene[lang]["short"]
    time = scene["time"].split("–")[0]
    family = (' style="font-family:PingFang SC,Microsoft YaHei,Noto Sans CJK SC,sans-serif"'
              if lang == "zh" else "")
    title = escape(f"{code} · {label} · {time}")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}">
<title>{title}</title><desc>{escape(question)}</desc>
{svg_type()}
<style>
.rule {{stroke:{RULE}}} .code {{fill:{BLUE}}} .time {{fill:{MUTED}}} .chapter {{fill:{INK}}}
@media (prefers-color-scheme:dark) {{
  .rule {{stroke:{NIGHT_RULE}}} .code {{fill:{ICE}}} .time {{fill:{NIGHT_TEXT}}} .chapter {{fill:{PAPER}}}
}}
</style>
<path class="rule" d="M0 2h296" stroke-width="2"/>
<text class="code" x="0" y="46" font-size="27" font-weight="600">{code}</text>
<text class="time" x="52" y="46" font-size="25">·&#160;&#160;{time}</text>
<text class="chapter" x="0" y="94" font-size="31" font-weight="600" letter-spacing="-.85"{family}>{escape(label)}</text>
</svg>
'''


def case_links(scenes, lang, prefix=""):
    """Link to the case in the right language, including from a guide itself."""
    previews = []
    for scene in scenes:
        sid = scene["id"]
        slug = sid + "-" + scene["name"].lower().replace(" ", "-")
        href = ('scenarios.md' if lang == 'en' else 'scenarios.zh-CN.md') if prefix else ''
        title = escape(scene["decision"][lang]["title"], quote=True)
        time = scene["time"].split("–")[0]
        previews.append(f'<a href="{prefix}{href}#{slug}"><img src="{prefix}assets/cases/{sid}-{lang}.svg" '
                        f'width="19%" alt="{sid.upper()} · {title} ({time})"></a>')
    return '<p align="center">\n  ' + '\n  '.join(previews) + '\n</p>'


if __name__ == "__main__":
    dest = ASSETS / "cases"
    dest.mkdir(exist_ok=True)
    decisions = json.loads((ASSETS.parent / "tour-decisions.json").read_text(encoding="utf-8"))
    stories = json.loads((ASSETS.parent / "tour-stories.json").read_text(encoding="utf-8"))
    track = (ROOT / "paper/video/chapters.vtt").read_text(encoding="utf-8")
    for scene in stories:
        key = scene["id"]
        stamp = scene["time"].split("–")[0]
        if key not in READING_ORDER or f"\n{key}\n00:{stamp.zfill(5)}.000 -->" not in track:
            raise ValueError(f"Check {key} against the film chapter track")
        for lang in ("en", "zh"):
            svg = draw(scene, lang, decisions[key][lang]["title"])
            (dest / f"{key}-{lang}.svg").write_text(svg, encoding="utf-8")
