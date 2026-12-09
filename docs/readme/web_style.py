"""The paper's color palette and the Inter lettering shared by the web figures."""

from base64 import b64encode
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FONT_SOURCE = ROOT / "video/public/fonts"
WEB_FONTS = ROOT / "docs/project/assets/type"
FAMILY = "CountGuard Sans"
# See paper/figures/figure_style.py for the print originals.
PAPER, INK, MUTED = "#ffffff", "#17232a", "#4c585e"
TEAL, DOT, SAGE = "#185a5a", "#367878", "#6eaaa3"
WASH, RULE = "#e8f2ef", "#9eb6b1"
RUST, AMBER = "#933d1b", "#faebdc"
WEIGHTS = ((400, "Regular"), (600, "SemiBold"))


def make_web_fonts():
    """Subset the two existing OpenType faces for small, self-contained SVGs."""
    from fontTools import subset
    from fontTools.ttLib import TTFont

    WEB_FONTS.mkdir(parents=True, exist_ok=True)
    for weight, style in WEIGHTS:
        font = TTFont(FONT_SOURCE / f"Inter-{style}.otf", recalcTimestamp=False)
        options = subset.Options()
        options.layout_features = ["kern", "liga", "tnum"]
        options.name_IDs = ["*"]
        glyphs = subset.Subsetter(options)
        glyphs.populate(unicodes=[*range(32, 127), *map(ord, " ·×±–—‘’“”→−≥≤…")])
        glyphs.subset(font)
        ps_name = f"CountGuardSans-{style}"
        names = {1: FAMILY, 2: style, 3: ps_name, 4: f"{FAMILY} {style}",
                 6: ps_name, 16: FAMILY, 17: style}
        for item in font["name"].names:
            if item.nameID in names:
                item.string = names[item.nameID].encode(item.getEncoding())
        cff = font["CFF "].cff
        cff.fontNames[0] = ps_name
        cff.topDictIndex[0].FamilyName = FAMILY
        cff.topDictIndex[0].FullName = names[4]
        font.flavor = "woff"
        font.save(WEB_FONTS / f"countguard-{weight}.woff")


def svg_type():
    license_text = (FONT_SOURCE / "LICENSE-Inter.txt").read_text(encoding="utf-8")
    faces = []
    for weight, _ in WEIGHTS:
        data = b64encode((WEB_FONTS / f"countguard-{weight}.woff").read_bytes()).decode("ascii")
        faces.append(f"@font-face{{font-family:'{FAMILY}';font-weight:{weight};"
                     f"src:url(data:font/woff;base64,{data}) format('woff')}}")
    return (f"<metadata>{escape(license_text)}</metadata><style>" + "".join(faces)
            + f"text{{font-family:'{FAMILY}',Arial,sans-serif;font-variant-numeric:tabular-nums}}</style>")


def plot_font(size, *, emphasis=False):
    from matplotlib.font_manager import FontProperties

    style = "SemiBold" if emphasis else "Regular"
    return FontProperties(fname=FONT_SOURCE / f"Inter-{style}.otf", size=size)


if __name__ == "__main__":
    make_web_fonts()
