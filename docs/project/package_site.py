"""Pack the project page with the paper and recording from this checkout."""

from io import BytesIO
from pathlib import Path
from tempfile import NamedTemporaryFile
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


PROJECT = Path(__file__).resolve().parent
LINKED_FILES = {
    "../../demo/web/static/palette.css": "assets/palette.css",
    "../../demo/assets/console-walkthrough.mp4": "assets/console-walkthrough.mp4",
    "../../paper/icde/main.pdf": "assets/countguard-paper.pdf",
    "../readme/decision-decades.svg": "assets/decision-decades.svg",
    "../readme/decision-decades-mobile.svg": "assets/decision-decades-mobile.svg",
    "../readme/decision-totals.svg": "assets/decision-totals.svg",
    "../readme/decision-totals-mobile.svg": "assets/decision-totals-mobile.svg",
    "../readme/console-record.json": "assets/console-record.json",
    "../readme/query-path.svg": "assets/query-path.svg",
    "../readme/query-path-mobile.svg": "assets/query-path-mobile.svg",
    "../readme/policy-results.png": "assets/policy-results.png",
    "../readme/policy-results-mobile.png": "assets/policy-results-mobile.png",
    "../readme/accuracy.webp": "assets/accuracy.webp",
    "../readme/accuracy-mobile.webp": "assets/accuracy-mobile.webp",
    "../readme/overhead.svg": "assets/overhead.svg",
    "../readme/overhead-mobile.svg": "assets/overhead-mobile.svg",
}
VISUALS = (
    "assets/readme-cover.png", "assets/countguard-mark.svg", "social-preview.zh-CN.png", "social-answer.zh-CN.png",
    "social-preview.png", "tour.html", "tour.zh-CN.html", "assets/scenario-reader.css", "assets/decision-room.css", "assets/scenario-reader.js",
    "assets/matrix-geometry.css", "assets/matrix-detail.png", "assets/matrix-desktop.png",
    "assets/workbench-poster.jpg", "assets/view-cell.webp", "assets/view-audit.webp", "assets/view-matrix.webp",
    "assets/scenario-comparison.webp", "assets/scenario-replay.webp", "assets/scenario-guess.webp",
    "assets/type/countguard-400.woff", "assets/type/countguard-600.woff",
)


def package_site():
    page = (PROJECT / "index.html").read_text(encoding="utf-8")
    files = {name: (PROJECT / name).read_bytes() for name in VISUALS}
    files["assets/type/LICENSE-Inter.txt"] = (PROJECT.parents[1] / "video/public/fonts/LICENSE-Inter.txt").read_bytes()
    for source, destination in LINKED_FILES.items():
        if source not in page:
            raise ValueError(f"Expected a link to {source} in index.html")
        page = page.replace(source, destination)
        files[destination] = (PROJECT / source).read_bytes()
    files["index.html"] = page.encode("utf-8")

    buffer = BytesIO()
    with ZipFile(buffer, "w") as archive:
        for name, data in files.items():
            # Fixed timestamps keep identical materials byte-for-byte reproducible.
            entry = ZipInfo(name)
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, data, compress_type=ZIP_DEFLATED)

    with NamedTemporaryFile(dir=PROJECT, delete=False) as temp:
        temp.write(buffer.getvalue())
    Path(temp.name).replace(PROJECT / "countguard-site.zip")


if __name__ == "__main__":
    package_site()
