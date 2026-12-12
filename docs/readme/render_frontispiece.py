"""Export the editable cover at the widths used by GitHub and link previews."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
import shutil
import sys

from PIL import Image, ImageFilter

from playwright.sync_api import sync_playwright

DOCS = Path(__file__).resolve().parents[1]
PROJECT = DOCS / 'project'


def encode_tray(png):
    """Reduce noise from the transparent shadow catcher, keeping the model intact."""
    with Image.open(png) as source:
        rgba = source.convert("RGBA")
    alpha = rgba.getchannel("A")
    soft = alpha.filter(ImageFilter.GaussianBlur(rgba.width / 280))
    shadow = soft.point(lambda a: max(0, int((a - 6) * .83)))
    # Keep object edges crisp. Only smooth the semi-transparent floor.
    floor = Image.new("RGBA", rgba.size, (42, 34, 24))
    floor.putalpha(shadow)
    mask = alpha.point(lambda a: min(255, max(0, (a - 216) * 8)))
    Image.composite(rgba, floor, mask).save(PROJECT / "assets/counting-tray.webp", quality=94, method=5)


def export():
    handler = partial(SimpleHTTPRequestHandler, directory=DOCS)
    with ThreadingHTTPServer(('127.0.0.1', 0), handler) as server:
        Thread(target=server.serve_forever, daemon=True).start()
        try:
            with sync_playwright() as engine, engine.chromium.launch(executable_path=shutil.which('chromium')) as browser:
                for height, dest in [(520, 'assets/reader-banner.png'), (720, 'reader-share.png')]:
                    page = browser.new_page(viewport={'width': 1440, 'height': height})
                    page.goto(f'http://127.0.0.1:{server.server_port}/readme/frontispiece.html')
                    page.evaluate('document.fonts.ready')
                    page.locator('img').evaluate_all('images => Promise.all(images.map(img => img.decode()))')
                    page.locator('main').screenshot(path=PROJECT / dest)
                    page.close()
        finally:
            server.shutdown()


if __name__ == '__main__':
    if len(sys.argv) == 2:
        encode_tray(sys.argv[1])
    export()
