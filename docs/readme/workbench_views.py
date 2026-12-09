"""Capture three real workbench panels and lay them out for the repository homepage."""

import argparse
from io import BytesIO
import json
from pathlib import Path
import shutil

from PIL import Image, ImageDraw, ImageFont

from web_style import FONT_SOURCE, PAPER, RULE, TEAL

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ASSETS = ROOT / "docs/project/assets"
FONT = FONT_SOURCE / "Inter-SemiBold.otf"
PANELS = ("matrix", "cell", "audit")


def capture(url):
    from playwright.sync_api import sync_playwright

    recorded = json.loads((HERE / "console-record.json").read_text())["requests"]
    with sync_playwright() as driver, driver.chromium.launch(executable_path=shutil.which("chromium")) as browser:
        page = browser.new_page(viewport={"width": 414, "height": 900}, device_scale_factor=2, reduced_motion="reduce")
        if page.request.get(url + "/api/checker?include_true=false").json():
            raise RuntimeError("Start the demo with a fresh synthetic ledger before capturing.")
        page.goto(url, wait_until="networkidle")
        for button, expected in zip(("Run breakdown", "Run totals"), recorded, strict=True):
            with page.expect_response(lambda response: response.url.endswith("/api/task")) as response:
                page.get_by_role("button", name=button).click()
            actual = response.value.json()
            if (actual["query"], actual["rows"]) != (expected["query"], expected["rows"]):
                raise ValueError(f"The current public reply differs from request {expected['query']} in the recording.")

        def save_panel(name, selector):
            page.mouse.move(0, 0)
            page.evaluate("document.fonts.ready")
            data = page.locator(selector).screenshot(animations="disabled")
            with Image.open(BytesIO(data)) as panel:
                panel.convert("RGB").save(ASSETS / f"view-{name}.webp", lossless=True, method=6)

        page.get_by_role("button", name="Women · 1950–69, Blocked, request 2").click()
        page.get_by_text("Releasing this total would reveal", exact=False).wait_for()
        save_panel("matrix", ".matrix")
        save_panel("cell", "section.detail")
        page.get_by_role("link", name="Inspect request").click()
        page.locator("#decisions tbody tr").nth(1).wait_for()
        if page.locator("#show-true").is_checked() or page.get_by_role("columnheader", name="True count").count():
            raise ValueError("The gallery requires the masked checker view.")
        if page.locator("#audit-request").input_value() != str(recorded[-1]["query"]):
            raise ValueError("The checker view is showing a different request.")
        save_panel("audit", "#decisions")


def fit(panel, width):
    height = round(panel.height * width / panel.width)
    return panel.resize((width, height), Image.Resampling.LANCZOS)


def compose(panels, mobile):
    # Lay out at two pixels per CSS pixel. The panel pixels come from Chromium.
    margin = 24 if mobile else 32
    left = 766 if mobile else 816
    right = left if mobile else 760
    matrix = fit(panels["matrix"], left - 2 * margin)
    cell = fit(panels["cell"], right - 2 * margin)
    audit = fit(panels["audit"], right - 2 * margin)
    title = ImageFont.truetype(str(FONT), 34)
    section_heading = 66
    inside_gap = 32
    right_height = 2 * margin + 2 * section_heading + inside_gap + cell.height + audit.height
    left_height = 2 * margin + section_heading + matrix.height
    width = left if mobile else left + right
    height = left_height + right_height if mobile else max(left_height, right_height)
    art = Image.new("RGB", (width, height), PAPER)
    pen = ImageDraw.Draw(art)
    panel_height = left_height if mobile else height
    if mobile:
        pen.line((margin, left_height, width - margin, left_height), fill=RULE, width=2)
    else:
        pen.line((left, margin, left, height - margin), fill=RULE, width=2)
    pen.text((margin, margin), "Researcher view", font=title, fill=TEAL, anchor="lt")
    # Vertically center the matrix within its own panel below the heading.
    y_matrix = margin + section_heading + (panel_height - left_height) // 2
    art.paste(matrix, (margin, y_matrix))
    pen.rectangle((margin - 1, y_matrix - 1, margin + matrix.width, y_matrix + matrix.height), outline=RULE, width=1)
    x = margin if mobile else left + margin
    y = left_height + margin if mobile else margin + (height - right_height) // 2
    for label, panel in (("Selected cell", cell), ("Checker log", audit)):
        pen.text((x, y), label, font=title, fill=TEAL, anchor="lt")
        y += section_heading
        art.paste(panel, (x, y))
        pen.rectangle((x - 1, y - 1, x + panel.width, y + panel.height), outline=RULE, width=1)
        y += panel.height + inside_gap
    name = "workbench-views-mobile.webp" if mobile else "workbench-views.webp"
    art.save(HERE / name, lossless=True, method=6)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--capture", metavar="URL", help="capture the panels from a fresh running console first")
    args = parser.parse_args()
    if args.capture:
        capture(args.capture.rstrip("/"))
    panels = {name: Image.open(ASSETS / f"view-{name}.webp").convert("RGB") for name in PANELS}
    for mobile in (False, True):
        compose(panels, mobile)
