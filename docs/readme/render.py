"""Export the README artwork and, optionally, record the local synthetic console."""

import argparse
import base64
from io import BytesIO
import mimetypes
from pathlib import Path
import re
import shutil

from PIL import Image
from playwright.sync_api import sync_playwright


HERE = Path(__file__).resolve().parent


def artwork_markup(filename):
    """Inline the local fonts, mark, and screenshot excerpts for offline export."""
    def inline_asset(match):
        path = HERE / match["path"]
        media_type = mimetypes.guess_type(path.name)[0]
        encoded = base64.b64encode(path.read_bytes()).decode("ascii")
        return f'{match["prefix"]}data:{media_type};base64,{encoded}"'

    return re.sub(r'(?P<prefix>url\("|src="|srcset=")(?P<path>[^"]+)"', inline_asset, (HERE / filename).read_text())


def bitmap(png):
    with Image.open(BytesIO(png)) as image:
        return image.convert("RGB")


def export_artboard(browser, template, selector, desktop, mobile):
    markup = artwork_markup(template)
    for width, scale, name in [(1080, 1.5, desktop), (390, 2, mobile)]:
        page = browser.new_page(viewport={"width": width, "height": 620}, device_scale_factor=scale)
        page.set_content(markup)
        page.evaluate("document.fonts.ready")
        art = page.locator(selector).screenshot(animations="disabled")
        bitmap(art).save(HERE / name, lossless=True, method=6)
        page.close()


def save_table_excerpt(table, first_column, last_column, name):
    """Crop the real column headers and the last request's two rows from a live table."""
    bounds = table.evaluate("""(table, columns) => {
      const header = table.rows[0];
      const last = table.rows.length - 1;
      return {
        left: header.cells[columns[0]].getBoundingClientRect().left,
        right: header.cells[columns[1]].getBoundingClientRect().right,
        head: header.getBoundingClientRect().top,
        headEnd: header.getBoundingClientRect().bottom,
        rows: table.rows[last - 1].getBoundingClientRect().top,
        rowsEnd: table.rows[last].getBoundingClientRect().bottom
      };
    }""", [first_column, last_column])
    page = table.page
    shot = bitmap(page.screenshot(animations="disabled"))
    scale = shot.width / page.evaluate("window.innerWidth")
    left, right, head, head_end, rows_top, rows_end = (
        round(scale * bounds[k]) for k in ("left", "right", "head", "headEnd", "rows", "rowsEnd")
    )
    assert 0 <= left < right <= shot.width and 0 <= head < head_end <= rows_top + 1 < rows_end <= shot.height
    labels = shot.crop((left, head, right, head_end))
    rows = shot.crop((left, rows_top, right, rows_end))
    excerpt = Image.new("RGB", (labels.width, labels.height + rows.height), "white")
    excerpt.paste(labels, (0, 0))
    excerpt.paste(rows, (0, labels.height))
    excerpt.save(HERE / name, lossless=True, method=6)


def record_console(browser):
    page = browser.new_page(viewport={"width": 880, "height": 620}, device_scale_factor=2)
    page.goto("http://127.0.0.1:8600", wait_until="networkidle")
    if page.request.get("http://127.0.0.1:8600/api/checker").json():
        raise RuntimeError("Start the synthetic console with a fresh ledger before recording.")
    if page.locator("#diagnosis option:checked").inner_text() != "Coronary arteriosclerosis":
        raise RuntimeError("The recording expects the paper's routine diagnosis.")

    run = page.get_by_role("button", name="Run count")
    frames = [bitmap(page.screenshot(animations="disabled"))]
    for grouping, expected in [
        ("decade", [("released", 24), ("released", 21), ("released", 12), ("suppressed", None)]),
        ("sex", [("released", 45), ("blocked", None)]),
    ]:
        page.locator("#group").select_option(grouping)
        with page.expect_response(lambda response: response.url.endswith("/api/task")) as reply:
            run.click()
        rows = reply.value.json()["rows"]
        if [(row["status"], row.get("count")) for row in rows] != expected:
            raise RuntimeError(f"Unexpected public results for the {grouping!r} view.")
        page.locator(f'#result td.{expected[-1][0]}').wait_for()
        frames.append(bitmap(page.screenshot(animations="disabled")))

    frames = [frame.resize((1100, 775), Image.Resampling.LANCZOS) for frame in frames]
    frames[0].save(HERE / "routine-replay.webp", save_all=True, append_images=frames[1:],
                   duration=[900, 3400, 3700], loop=0, lossless=True, method=6)
    page.set_viewport_size({"width":780, "height":1100})
    page.evaluate("window.scrollTo(0, 0)")
    result = page.locator("#result table")
    if result.locator("th").all_text_contents() != ["Group", "Count returned", "Decision", "Rule"]:
        raise RuntimeError("The researcher table columns have changed.")
    save_table_excerpt(result, 0, 2, "researcher-excerpt.webp")
    page.get_by_role("link", name="Output check").click()
    decisions = page.locator("#decisions table")
    decisions.locator("tbody tr").nth(5).wait_for()
    if decisions.locator("th").all_text_contents() != ["Query", "Group", "True count", "Decision", "Rule"]:
        raise RuntimeError("The checker table columns have changed.")
    if decisions.locator("tbody tr:last-child td").nth(3).inner_text() != "blocked":
        raise RuntimeError("The checker log does not contain the expected second request.")
    save_table_excerpt(decisions, 3, 4, "checker-excerpt.webp")
    page.set_viewport_size({"width": 510, "height": 1100})
    page.evaluate("window.scrollTo(0, 0)")
    save_table_excerpt(decisions, 3, 4, "checker-excerpt-mobile.webp")
    page.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record-console", action="store_true",
                        help="Also capture the routine task from a fresh local console on port 8600.")
    args = parser.parse_args()
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=shutil.which("chromium"))
        if args.record_console:
            record_console(browser)
        export_artboard(browser, "cover.html", ".cover", "cover-desktop.webp", "cover-mobile.webp")
        export_artboard(browser, "console-views.html", ".plate", "console-views.webp", "console-views-mobile.webp")
        browser.close()
