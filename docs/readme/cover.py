"""Compose the repository banner and two sharing cards from the first public reply."""
import argparse
from base64 import b64encode
from functools import cache
from html import escape
from io import BytesIO
import json
from pathlib import Path
import shutil

from web_style import FONT_SOURCE, ROOT, TEAL, svg_type

PROJECT = ROOT / "docs/project"
ASSETS = PROJECT / "assets"
CAPTURE = ASSETS / "first-query.webp"
DETAIL = ASSETS / "first-query-detail.webp"
GEOMETRY = Path(__file__).with_name("cover-record.json")
CJK = "'Noto Sans CJK SC','PingFang SC','Microsoft YaHei',sans-serif"
MARK = ROOT / "demo/web/static/mark.svg"
INK, CREAM, MINT, PEACH = "#103638", "#fcf9ee", "#b6d8c7", "#f5ccaa"
BOARDS = {
    "banner": (ASSETS / "readme-cover.svg", 1440, 500),
    "share": (PROJECT / "social-preview.svg", 1280, 640),
    "square": (PROJECT / "social-preview.zh-CN.svg", 1080, 1080),
    "answer": (PROJECT / "social-answer.zh-CN.svg", 1080, 1080),
}


def capture(url):
    """Capture the real workbench after Q1. The totals must still be unrequested."""
    from PIL import Image
    from playwright.sync_api import sync_playwright

    record = json.loads((ROOT / "docs/readme/console-record.json").read_text())["requests"][0]
    with sync_playwright() as runtime, runtime.chromium.launch(executable_path=shutil.which("chromium")) as browser:
        page = browser.new_page(viewport={"width": 792, "height": 860}, device_scale_factor=2,
                                color_scheme="light", reduced_motion="reduce")
        page.goto(url, wait_until="networkidle")
        if page.request.get(url.rstrip("/") + "/api/checker?include_true=false").json():
            raise ValueError("Capturing Q1 requires a fresh synthetic session.")
        with page.expect_response(lambda r: r.url.endswith("/api/task")) as reply:
            page.get_by_role("button", name="Run breakdown").click()
        actual = reply.value.json()
        if (actual["query"], actual["rows"]) != (record["query"], record["rows"]):
            raise ValueError("The first public reply differs from the recorded example.")
        page.locator("#matrix-table .value.suppressed").wait_for()
        if "has not been requested" not in page.locator("#matrix-guide").inner_text():
            raise ValueError("The capture must precede the totals query.")
        page.mouse.move(0, 0)
        page.evaluate("document.fonts.ready")
        matrix = page.locator(".matrix")
        panel_box = matrix.bounding_box()
        cell = matrix.locator(".value.suppressed").bounding_box()
        scale = page.evaluate("devicePixelRatio")
        left = (cell["x"] - panel_box["x"]) * scale
        top = (cell["y"] - panel_box["y"]) * scale
        crop = (round(left), round(top), round(left + cell["width"] * scale), round(top + cell["height"] * scale))
        with Image.open(BytesIO(matrix.screenshot(animations="disabled"))) as image:
            panel = image.convert("RGB")
            panel.save(CAPTURE, "WEBP", lossless=True, method=6)
            panel.crop(crop).save(DETAIL, "WEBP", lossless=True, method=6)
            GEOMETRY.write_text(json.dumps({"image": panel.size, "cell": crop}, indent=2) + "\n")


def svg_document(w, h, title, desc, layers):
    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc">',
        f'<title id="title">{escape(title)}</title><desc id="desc">{escape(desc)}</desc>',
        *layers, '</svg>', ''
    ])


def workbench_mark(x, y, size, *, reverse=False):
    # Retain the exact stroke geometry and upright gate of the console favicon.
    source = MARK.read_text().strip()
    if reverse:
        source = source.replace("#17232a", CREAM).replace("#185a5a", MINT)
    return source.replace(' viewBox=', f' x="{x}" y="{y}" width="{size}" height="{size}" viewBox=', 1)


def lettering(x, y, value, size, *, family=None, weight=400, color=CREAM, tracking=0):
    face = f' style="font-family:{family}"' if family else ""
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
            f'letter-spacing="{tracking}" fill="{color}"{face}>{escape(value)}</text>')


@cache
def display_fonts():
    from fontTools import subset
    from fontTools.ttLib import TTFont
    from matplotlib import get_data_path

    paper_fonts = Path(get_data_path()) / "fonts/ttf"
    # The italic matches the STIX face used in the paper figures.
    fonts = (("CoverDisplay", FONT_SOURCE / "InterDisplay-SemiBold.otf", "CountGuardCan a total reveal?"),
             ("CoverItalic", paper_fonts / "STIXGeneralItalic.ttf", "a hidden count?"))
    defs = []
    for family, path, glyphs in fonts:
        face = TTFont(path, recalcTimestamp=False)
        opts = subset.Options()
        opts.layout_features = ["kern", "liga"]
        sub = subset.Subsetter(options=opts)
        sub.populate(text=glyphs)
        sub.subset(face)
        face.flavor = "woff"
        buf = BytesIO()
        face.save(buf)
        encoded = b64encode(buf.getvalue()).decode()
        defs.append(f"@font-face{{font-family:{family};src:url(data:font/woff;base64,{encoded}) format('woff')}}")
    license_text = (paper_fonts / "LICENSE_STIX").read_text()
    return svg_type() + "<metadata>" + escape(license_text) + "</metadata><style>" + "".join(defs) + "</style>"


def wordmark(x, y, size=48, *, light_ink=True):
    return (workbench_mark(x, y, size, reverse=light_ink) +
            lettering(x + size * 1.23, y + size * .79, "CountGuard", size * .86,
                      family="CoverDisplay", color=CREAM if light_ink else INK, tracking=-1.6))


def binding(x, y, scale):
    """One broad fold and parallel engraved lines behind the photographed page."""
    # The turns echo a stack of pages. They carry no count or status data.
    paths = [f'<g transform="translate({x} {y}) scale({scale})" aria-hidden="true">',
             '<path d="M650 -370H-28V166C-28 285 -117 326 -117 474V1060H650Z" fill="#1c504e"/>',
             '<path d="M650 -370H41V171C41 293 -48 332 -48 479V1060H650Z" fill="#36756c"/>',
             '<path d="M650 -370H94V172C94 293 5 340 5 484V1060H650Z" fill="#66978a"/>',
             '<path d="M650 -370H141V173C141 299 52 344 52 488V1060H650Z" fill="#a3c3af"/>']
    for offset in range(0, 56, 4):
        paths.append(f'<path d="M{62+offset} -370V172C{62+offset} 295 {-27+offset} 337 {-27+offset} 483V1060" '
                     'fill="none" stroke="#80a99a" stroke-width="1.15"/>')
    paths.append('</g>')
    return "".join(paths)


def sheet(x, y, width, source, caption, *, zh=False):
    from PIL import Image
    with Image.open(source) as img:
        height = round(width * img.height / img.width, 2)
    data = b64encode(source.read_bytes()).decode()
    mime = "image/png" if source.suffix == ".png" else "image/webp"
    pad = 10
    caption_height = 47 if zh else 33
    w, h = width + 2 * pad, height + 2 * pad + caption_height
    return "".join([
        f'<g transform="translate({x} {y})">',
        f'<rect x="8" y="10" width="{w}" height="{h}" fill="#264a42" opacity=".34"/>',
        f'<rect x="3" y="4" width="{w}" height="{h}" fill="#d4d9c8" stroke="#54766b"/>',
        f'<rect width="{w}" height="{h}" fill="#fbfaf3" stroke="#678779"/>',
        f'<image x="{pad}" y="{pad}" width="{width}" height="{height}" href="data:{mime};base64,{data}"/>',
        lettering(pad+3, h-(13 if zh else 10), caption, 25 if zh else 20,
                   family=CJK if zh else None, color="#34504d"),
        '</g>'])


def enlarged_cell(cx, cy, radius, photo_x, photo_y, photo_width):
    """Use a pixel crop of the same first reply for the circular enlargement."""
    geometry = json.loads(GEOMETRY.read_text())
    edge_x, edge_y = geometry["cell"][2:]
    scale = photo_width / geometry["image"][0]
    tx = photo_x + 10 + edge_x * scale
    ty = photo_y + 10 + edge_y * scale
    data = b64encode(DETAIL.read_bytes()).decode()
    from PIL import Image
    with Image.open(DETAIL) as img:
        width = 1.57 * radius
        height = width * img.height / img.width
    return "".join([
        f'<path d="M{tx:.1f} {ty:.1f} H{cx-radius*.88:.1f} L{cx} {cy}" fill="none" stroke="#804f37" stroke-width="1.5"/>',
        f'<circle cx="{cx+2}" cy="{cy+4}" r="{radius}" fill="#163733" opacity=".25"/>',
        f'<circle cx="{cx}" cy="{cy}" r="{radius}" fill="#fcf8ea" stroke="#516e60" stroke-width="1.7"/>',
        f'<circle cx="{cx}" cy="{cy}" r="{radius-5}" fill="white" stroke="#d8dfd4"/>',
        f'<image x="{cx-width/2:.2f}" y="{cy-height/2:.2f}" width="{width:.2f}" height="{height:.2f}" '
        f'href="data:image/webp;base64,{data}"/>'])


def response_card():
    from decision_figure import checked_rows

    record = json.loads((ROOT / "docs/readme/console-record.json").read_text())
    men, women = checked_rows(record)
    left, right = 69, 572
    assert women[3]["status"] == "blocked"
    return [f'<rect width="1080" height="1080" fill="#f7f6ed"/>', wordmark(61,50,57,light_ink=False),
            lettering(813, 91, "第二次查询", 29, family=CJK, color="#3f5a56"),
            lettering(62, 232, "同一条查询，两种答复。", 72, family=CJK, color=INK, weight=650, tracking=-3),
            '<path d="M69 274H1011M69 500H1011" stroke="#8da59b" stroke-width="2"/>',
            '<path d="M536 297V475" stroke="#bdc9bf" stroke-width="2"/>',
            lettering(left, 336, "男性 · 两个小计都已公开", 31, family=CJK, color="#335752"),
            lettering(right, 336, "女性 · 一个小计已隐藏", 31, family=CJK, color="#6f402b"),
            lettering(left, 430, str(men[3]["count"]), 106, color=TEAL, weight=600, tracking=-4),
            lettering(right-3, 426, "拦截", 82, family=CJK, color="#933d1b", weight=650),
            lettering(left, 473, f'{men[2][0]["count"]} + {men[2][1]["count"]} = {men[3]["count"]}', 32, color=INK),
            lettering(right, 473, f'合计减去 {women[2][0]["count"]}，就能算出隐藏的小计。', 26, family=CJK, color=INK),
            sheet(82, 540, 872, ASSETS / "matrix-desktop.png", "工作台原图  /  合成患者数据", zh=True),
            lettering(83, 1053, "github.com/CamusFSY/countguard", 29, color=INK, weight=600)]


def make_board(kind):
    file, width, height = BOARDS[kind]
    zh = kind == "square"
    title = "CountGuard · 公布合计，会暴露隐藏的小计吗？" if zh else "CountGuard · Can a total reveal a hidden count?"
    desc = ("截取首次查询的真实工作台，放大其中的隐藏小计。男性有 24 和 21，女性有 12 和隐藏状态，两组合计均未请求。" if zh else
            "The first public reply and a magnified crop of its suppressed cell. Neither total has been requested.")
    layers = [display_fonts(), f'<rect width="{width}" height="{height}" fill="{INK}"/>']
    if kind == "answer":
        title = "CountGuard · 同一条查询，两种答复"
        desc = "男性两个小计都已公开，合计是 45。女性有一个已隐藏的小计，合计被拦截。下方为原工作台画面。"
        layers.extend(response_card())
    elif zh:
        layers += [binding(956, 96, 1.45), wordmark(61, 50, 57),
                   lettering(63, 227, "公布合计，会暴露", 81, family=CJK, weight=650, tracking=-2),
                   lettering(63, 336, "隐藏的小计吗？", 89, family=CJK, weight=650, color=PEACH, tracking=-3),
                   lettering(67, 420, "CountGuard 会核对历次 SQL 查询已公开的结果。", 31, family=CJK),
                   sheet(65, 490, 744, CAPTURE, "第一次查询  /  合成患者数据", zh=True),
                   enlarged_cell(887, 829, 119, 65, 490, 744)]
    else:
        wide = kind == "banner"
        bx, by, scale = (897, -22, 1.04) if wide else (815, 4, 1.08)
        x, top = (65, 47) if wide else (58, 62)
        first, second = (211, 312) if wide else (289, 390)
        px, py, pw = (766, 46, 524) if wide else (662, 111, 481)
        lens = (1299, 389, 87) if wide else (1154, 440, 92)
        layers += [binding(bx, by, scale), wordmark(x, top),
                   lettering(x, first, "Can a total reveal", 76 if wide else 70, family="CoverDisplay", tracking=-2.8),
                   lettering(x-1, second, "a hidden count?", 102 if wide else 94, family="CoverItalic", color=PEACH, tracking=-1.4),
                   lettering(x+3, 422 if wide else 521, "SQL counts checked against earlier releases.", 26, color=CREAM, tracking=-.4),
                   sheet(px, py, pw, CAPTURE, "First query  /  Synthetic cohort"),
                   enlarged_cell(*lens, px, py, pw)]
    file.write_text(svg_document(width, height, title, desc, layers), encoding="utf-8")


def export_png(kinds):
    from playwright.sync_api import sync_playwright

    with sync_playwright() as runtime, runtime.chromium.launch(executable_path=shutil.which("chromium")) as browser:
        for kind in kinds:
            path, w, h = BOARDS[kind]
            page = browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=1, color_scheme="light")
            page.set_content("<style>body{margin:0}body>svg{display:block}</style>" + path.read_text(encoding="utf-8"))
            page.evaluate("document.fonts.ready")
            page.locator("body > svg").screenshot(path=path.with_suffix(".png"), animations="disabled")
            page.close()


def write_links():
    icons = {
        "demo": ('<path d="M4 6h9v9H4zM7 3h9v9"/>', "Try the demo", "5 cases", 191, 128),
        "film": ('<path d="M5 3.5 15 9 5 14.5z"/>', "Watch", "12 s", 127, 84),
        "paper": ('<path d="M5 2h7l3 3v12H5zM11.5 2v4H15M7.5 10h5M7.5 13h4"/>', "Paper", "4 pages", 148, 82),
    }
    for key, (icon, label, value, width, split) in icons.items():
        contents = [f'<rect x=".5" y=".5" rx="5" width="{width-1}" height="33" fill="#f1f6f2" stroke="#9eb6b1"/>',
                    f'<path d="M{split} 1v32" stroke="#c5d3ce"/>',
                    f'<g transform="translate(9 8)" fill="none" stroke="{TEAL}" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round">{icon}</g>',
                    f'<g fill="#17383a" font-family="Arial, sans-serif" font-size="13.5"><text x="34" y="22" font-weight="bold">{label}</text>'
                    f'<text x="{(width+split)/2}" y="22" text-anchor="middle">{value}</text></g>']
        (ASSETS / f"link-{key}.svg").write_text(svg_document(width, 34, f"{label} · {value}", "", contents))
    (ASSETS / "countguard-mark.svg").write_text(svg_document(64,64,"CountGuard", "The workbench release gate.",
         [f'<rect width="64" height="64" rx="12" fill="{INK}"/>',workbench_mark(8,8,48,reverse=True)]))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--capture-url", help="Running workbench with a fresh synthetic session for Q1")
    args = ap.parse_args()
    if args.capture_url:
        capture(args.capture_url)
    for kind in BOARDS:
        make_board(kind)
    export_png(BOARDS)
    write_links()
