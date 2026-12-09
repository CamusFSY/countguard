"""Capture the running CountGuard console and record its brief walkthrough."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
from time import monotonic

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


def capture(page, filename):
    """Save a full viewport, exactly as drawn by the browser."""
    page.mouse.move(0, 0)
    page.evaluate("document.fonts.ready")
    page.evaluate("() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)))")
    png = page.screenshot(path=ASSETS / filename, animations="disabled")
    return {"viewport": page.viewport_size, "device_scale_factor": 2,
            "sha256": hashlib.sha256(png).hexdigest()}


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
    screens = {"routine-task.png": capture(page, "routine-task.png")}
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
    screens["routine-task-mobile.png"] = capture(page, "routine-task-mobile.png")
    video = page.video
    context.close()
    # Trim initialization and subsequent resizing. All frames come from the live browser.
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
                    "-ss", f"{beginning:.3f}", "-i", str(video.path()), "-t", f"{ending-beginning:.3f}",
                    "-an", "-c:v", "libx264", "-crf", "19", "-pix_fmt", "yuv420p",
                    "-movflags", "+faststart", str(ASSETS / "console-walkthrough.mp4")], check=True)
    return {"diagnosis": "Coronary arteriosclerosis", "policy": "CG-strict",
            "screenshots": screens, "requests": requests}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default="http://127.0.0.1:8600", help="URL of the local synthetic console")
    parser.add_argument("--record-console", action="store_true", help=argparse.SUPPRESS)
    with sync_playwright() as automation, tempfile.TemporaryDirectory() as temporary:
        with automation.chromium.launch(executable_path=shutil.which("chromium")) as browser:
            manifest = record(browser, parser.parse_args().url.rstrip("/"), temporary)
    Path(__file__).with_name("console-record.json").write_text(json.dumps(manifest, indent=2) + "\n")
