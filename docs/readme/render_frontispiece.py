"""Export the editable cover at the widths used by GitHub and link previews."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
import shutil

from playwright.sync_api import sync_playwright

DOCS = Path(__file__).resolve().parents[1]
PROJECT = DOCS / 'project'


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
    export()
