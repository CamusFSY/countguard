"""Export the README cover and, optionally, record the local synthetic console."""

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


def cover_markup():
    """Inline the project's fonts and mark so export needs no network."""
    def inline_asset(match):
        path = HERE / match.group(1)
        media_type = mimetypes.guess_type(path.name)[0]
        encoded = base64.b64encode(path.read_bytes()).decode("ascii")
        return f'url("data:{media_type};base64,{encoded}")'

    return re.sub(r'url\("([^"]+)"\)', inline_asset, (HERE / "cover.html").read_text())


def bitmap(png):
    with Image.open(BytesIO(png)) as image:
        return image.convert("RGB")


def export_covers(browser):
    markup = cover_markup()
    for width, scale, name in [(1080, 1.5, "cover-desktop.webp"), (390, 2, "cover-mobile.webp")]:
        page = browser.new_page(viewport={"width": width, "height": 620}, device_scale_factor=scale)
        page.set_content(markup)
        page.evaluate("document.fonts.ready")
        art = page.locator(".cover").screenshot(animations="disabled")
        bitmap(art).save(HERE / name, lossless=True, method=6)
        page.close()


def record_console(browser):
    page = browser.new_page(viewport={"width": 880, "height": 620}, device_scale_factor=1.25)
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

    frames[0].save(HERE / "routine-replay.webp", save_all=True, append_images=frames[1:],
                   duration=[900, 3400, 3700], loop=0, lossless=True, method=6)
    page.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record-console", action="store_true",
                        help="Also capture the routine task from a fresh local console on port 8600.")
    args = parser.parse_args()
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=shutil.which("chromium"))
        export_covers(browser)
        if args.record_console:
            record_console(browser)
        browser.close()
