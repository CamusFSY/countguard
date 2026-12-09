"""Export the README artwork and, optionally, record the local synthetic console."""

import argparse
import base64
from io import BytesIO
import json
import mimetypes
from pathlib import Path
import re
import shutil

from PIL import Image
from playwright.sync_api import sync_playwright

from console_figure import make_svg


HERE = Path(__file__).resolve().parent


def artwork_markup(filename):
    """Inline the cover fonts and mark for offline export."""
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


def capture_researcher(page, *, mobile):
    """Save the native screen and locate the blocked row in that exact image."""
    page.set_viewport_size({"width": 390 if mobile else 760, "height": 1000})
    page.evaluate("window.scrollTo(0, 0)")
    clip = page.evaluate("""mobile => {
      const box = document.querySelector("#result-panel").getBoundingClientRect();
      const end = document.querySelector("#mode").getBoundingClientRect().bottom;
      return mobile
        ? {x: Math.floor(box.x), y: Math.floor(box.y), width: Math.ceil(box.width), height: Math.ceil(box.bottom)-Math.floor(box.y)}
        : {x: 0, y: 0, width: innerWidth, height: Math.ceil(end)+16};
    }""", mobile)
    row = page.locator("#result td.blocked").evaluate("""e => {
      const r = e.closest("tr").getBoundingClientRect();
      return {left: r.left, right: r.right, middle: r.y + r.height/2};
    }""")
    file = HERE / "client-result-mobile.png" if mobile else HERE.parents[1] / "demo/assets/routine-task.png"
    page.screenshot(path=file, clip=clip, animations="disabled")
    return {"width": clip["width"], "height": clip["height"],
            "blocked_midpoint": round((row["middle"] - clip["y"]) / clip["height"], 6),
            "blocked_left": round((row["left"] - clip["x"]) / clip["width"], 6),
            "blocked_right": round((row["right"] - clip["x"]) / clip["width"], 6)}


def capture_decisions(page):
    page.get_by_role("link", name="Output check").click()
    log = page.locator("#decisions table")
    log.locator("tbody tr").nth(5).wait_for()
    if log.locator("th").all_text_contents() != ["Query", "Group", "True count", "Decision", "Rule"]:
        raise RuntimeError("The checker log columns have changed.")
    # Extract only identifiers, public statuses and rules used in the illustration.
    entries = log.locator("tbody tr").evaluate_all("""rows => rows
      .filter(tr => tr.cells[3].classList.contains('suppressed') || tr.cells[3].classList.contains('blocked'))
      .map(tr => ({query: Number(tr.cells[0].textContent), group: tr.cells[1].textContent,
                   decision: tr.cells[3].textContent, rule: tr.cells[4].textContent}))""")
    observed = [(r["query"], r["group"], r["decision"]) for r in entries]
    if observed != [(1, "Women, 1960s", "suppressed"), (2, "Women", "blocked")]:
        raise RuntimeError(f"The expected two log entries have changed: {observed!r}")
    return entries


def export_console_plate(browser):
    capture = json.loads((HERE / "console-record.json").read_text())
    for mobile in (False, True):
        svg, width, height = make_svg(capture, mobile)
        page = browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=2)
        page.set_content('<style>body{margin:0}svg{display:block}</style>' + svg)
        page.evaluate("document.fonts.ready")
        png = page.locator("svg").screenshot(animations="disabled")
        name = "console-views-mobile.webp" if mobile else "console-views.webp"
        bitmap(png).save(HERE / name, lossless=True, method=6)
        page.close()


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
    capture = {"desktop": capture_researcher(page, mobile=False),
               "mobile": capture_researcher(page, mobile=True)}
    capture["entries"] = capture_decisions(page)
    (HERE / "console-record.json").write_text(json.dumps(capture, indent=2) + "\n")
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
        export_console_plate(browser)
        browser.close()
