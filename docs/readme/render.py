"""Capture the running CountGuard console and record its brief walkthrough."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
from time import monotonic

from PIL import Image
from playwright.sync_api import sync_playwright


ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "demo/assets"
DESKTOP = {"width": 1184, "height": 752}
MOBILE = {"width": 390, "height": 844}
SEQUENCE = [
    ("Run breakdown", [(8507, 1950, "released", 24), (8507, 1960, "released", 21),
                       (8532, 1950, "released", 12), (8532, 1960, "suppressed", None)]),
    ("Run totals", [(8507, "released", 45), (8532, "blocked", None)]),
]


def capture(page, filename, *, matrix=False):
    """Save a full viewport, exactly as drawn by the browser."""
    page.mouse.move(0, 0)
    page.evaluate("document.fonts.ready")
    page.evaluate("() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)))")
    png = page.screenshot(path=ASSETS / filename, animations="disabled")
    scale = page.evaluate("window.devicePixelRatio")
    info = {"viewport": page.viewport_size, "device_scale_factor": scale,
            "sha256": hashlib.sha256(png).hexdigest()}
    if matrix:
        info["matrix"] = page.locator(".matrix").evaluate("""panel => {
          const box = element => {
            const r = element.getBoundingClientRect();
            return [r.left, r.top, r.right, r.bottom].map(n => Math.round(n * devicePixelRatio));
          };
          const totals = {};
          for (const row of panel.querySelectorAll("tbody tr")) {
            totals[row.querySelector("th").textContent.trim().toLowerCase()] = box(row.querySelector(".sum-cell"));
          }
          return {crop: box(panel), totals};
        }""")
    return info


def record(browser, url, temporary):
    context = browser.new_context(viewport=DESKTOP, device_scale_factor=2,
                                  record_video_dir=temporary, record_video_size=DESKTOP)
    page = context.new_page()
    started = monotonic()
    page.goto(url, wait_until="networkidle")
    if page.request.get(url + "/api/checker?include_true=false").json():
        raise RuntimeError("Start the synthetic demo with a fresh state directory before recording.")
    page.get_by_role("button", name="Run breakdown").wait_for()
    page.evaluate("document.fonts.ready")
    beginning = monotonic() - started
    page.wait_for_timeout(1200)
    requests = []
    for number, (button, expected) in enumerate(SEQUENCE, start=1):
        with page.expect_response(lambda response: response.url.endswith("/api/task")) as reply:
            page.get_by_role("button", name=button).click()
        data = reply.value.json()
        rows = data["rows"]
        actual = [(*r["group"], r["status"], r.get("count")) for r in rows]
        if data["query"] != number or actual != expected:
            raise RuntimeError(f"Unexpected public decision for routine request {number}.")
        if any("true" in r or ("count" in r and r["status"] != "released") for r in rows):
            raise RuntimeError("A withheld value appeared in a researcher response.")
        requests.append({"query": number, "rows": rows})
        page.locator("#matrix-table .value." + expected[-1][-2]).wait_for()
        page.mouse.move(0, 0)
        page.wait_for_timeout(2000)
    screens = {"routine-task.png": capture(page, "routine-task.png", matrix=True)}
    page.get_by_role("button", name="Men · 1950–69, released 45, request 2").click()
    page.get_by_text("24 + 21 = 45.", exact=False).wait_for()
    page.wait_for_timeout(1450)
    page.get_by_role("button", name="Women · 1950–69, Blocked, request 2").click()
    page.get_by_text("Releasing this total would reveal", exact=False).wait_for()
    page.wait_for_timeout(1100)
    page.get_by_role("link", name="Inspect request").click()
    page.locator("#decisions tbody tr").nth(1).wait_for()
    public_log = page.request.get(url + "/api/checker?include_true=false").json()
    if any("true" in c or "public_size" in c for q in public_log for c in q["cells"]):
        raise RuntimeError("The masked checker response includes a trusted field.")
    if page.get_by_role("columnheader", name="True count").count():
        raise RuntimeError("The public walkthrough must keep underlying counts hidden.")
    page.get_by_text("Executed SQL", exact=True).click()
    screens["output-check.png"] = capture(page, "output-check.png")
    page.wait_for_timeout(2400)
    ending = monotonic() - started

    page.get_by_role("link", name="Routine task").click()
    page.set_viewport_size(MOBILE)
    page.evaluate("window.scrollTo(0,0)")
    screens["routine-task-mobile.png"] = capture(page, "routine-task-mobile.png", matrix=True)
    video = page.video
    context.close()
    # Trim initialization and subsequent resizing. All frames come from the live browser.
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
                    "-ss", f"{beginning:.3f}", "-i", str(video.path()), "-t", f"{ending-beginning:.3f}",
                    "-an", "-c:v", "libx264", "-crf", "19", "-pix_fmt", "yuv420p",
                    "-movflags", "+faststart", str(ASSETS / "console-walkthrough.mp4")], check=True)
    return {"diagnosis": "Coronary arteriosclerosis", "policy": "CG-strict",
            "screenshots": screens, "requests": requests}


def refresh_project_media(manifest):
    """Crop the live matrix and position its two links using the same DOM measurements."""
    dest = ROOT / "docs/project/assets"
    css = ["/* Generated from the recorded workbench by docs/readme/render.py. */"]
    for filename, output, mobile in (("routine-task.png", "matrix-desktop.png", False),
                                     ("routine-task-mobile.png", "matrix-detail.png", True)):
        geometry = manifest["screenshots"][filename]["matrix"]
        x, y, right, bottom = geometry["crop"]
        width, height = right - x, bottom - y
        with Image.open(ASSETS / filename) as screen:
            if not (0 <= x < right <= screen.width and 0 <= y < bottom <= screen.height):
                raise ValueError(f"Matrix outside the recorded viewport in {filename}.")
            screen.crop((x, y, right, bottom)).save(dest / output)
        rules = [f".poster {{ aspect-ratio: {width} / {height}; }}"]
        for group in ("men", "women"):
            x0, y0, x1, y1 = geometry["totals"][group]
            if not (x <= x0 < x1 <= right and y <= y0 < y1 <= bottom):
                raise ValueError(f"Total cell outside the recorded matrix in {filename}.")
            rules.append(f".poster .cell-link.{group} {{ left:{100*(x0-x)/width:.4f}%; "
                         f"top:{100*(y0-y)/height:.4f}%; width:{100*(x1-x0)/width:.4f}%; "
                         f"height:{100*(y1-y0)/height:.4f}%; }}")
        css.extend(["@media (max-width:600px) {", *("  " + r for r in rules), "}"] if mobile else rules)
    (dest / "matrix-geometry.css").write_text("\n".join(css) + "\n", encoding="utf-8")
    with Image.open(ASSETS / "routine-task.png") as screen:
        poster = screen.convert("RGB").resize((DESKTOP["width"], DESKTOP["height"]), Image.Resampling.LANCZOS)
        poster.save(dest / "workbench-poster.jpg", quality=90, optimize=True)
    gif_filter = ("[0:v]fps=8,scale=960:-1:flags=lanczos,split[a][b];"
                  "[a]palettegen=stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4")
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
                    "-i", str(ASSETS / "console-walkthrough.mp4"), "-filter_complex", gif_filter,
                    "-loop", "0", str(dest / "walkthrough.gif")], check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default="http://127.0.0.1:8600", help="URL of the local synthetic console")
    parser.add_argument("--record-console", action="store_true", help=argparse.SUPPRESS)
    with sync_playwright() as automation, tempfile.TemporaryDirectory() as temporary:
        with automation.chromium.launch(executable_path=shutil.which("chromium")) as browser:
            manifest = record(browser, parser.parse_args().url.rstrip("/"), temporary)
    refresh_project_media(manifest)
    Path(__file__).with_name("console-record.json").write_text(json.dumps(manifest, indent=2) + "\n")
