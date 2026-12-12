"""Build both covers and the light/dark mastheads from the shared art."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from io import BytesIO
import shutil

from PIL import Image
from playwright.sync_api import sync_playwright

from web_style import INK, PAPER, svg_type

ROOT = Path(__file__).resolve().parents[2]
PROJECT = ROOT / 'docs/project'


def wordmark():
    assets = PROJECT / "assets"
    mark = (assets / "countguard-mark.svg").read_text().replace(' viewBox=', ' x="4" y="6" width="68" height="68" viewBox=', 1)
    for theme, color in (("light", INK), ("dark", PAPER)):
        lockup = f'''<svg xmlns="http://www.w3.org/2000/svg" width="428" height="80" viewBox="0 0 428 80">
<title>CountGuard</title>
{svg_type()}
{mark}
<text x="87" y="60" fill="{color}" font-size="60" font-weight="600" letter-spacing="-3.2">CountGuard</text>
</svg>
'''
        (assets / f"countguard-{theme}.svg").write_text(lockup)


def export():
    wordmark()
    handler = partial(SimpleHTTPRequestHandler, directory=ROOT)
    with ThreadingHTTPServer(('127.0.0.1', 0), handler) as server:
        Thread(target=server.serve_forever, daemon=True).start()
        try:
            with sync_playwright() as engine, engine.chromium.launch(executable_path=shutil.which('chromium')) as browser:
                for height, dest in [(600, 'assets/reader-banner.png'), (800, 'reader-share.png')]:
                    page = browser.new_page(viewport={'width': 1600, 'height': height}, device_scale_factor=2)
                    page.goto(f'http://127.0.0.1:{server.server_port}/docs/readme/frontispiece.html')
                    page.evaluate('document.fonts.ready')
                    page.locator('img').evaluate_all('images => Promise.all(images.map(img => img.decode()))')
                    # Keep small labels legible at repository width.
                    frame = page.locator('main').screenshot()
                    with Image.open(BytesIO(frame)) as source:
                        source.convert('RGB').resize((1600, height), Image.Resampling.LANCZOS).save(PROJECT / dest)
                    page.close()
        finally:
            server.shutdown()


if __name__ == '__main__':
    export()
