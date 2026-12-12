"""Build the offline reader with both recordings, the manuscript and source data."""

from io import BytesIO
from pathlib import Path
from tempfile import NamedTemporaryFile
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from film_index import sync_chapters


PROJECT = Path(__file__).resolve().parent
PAGES = ("index.html", "tour.html", "tour.zh-CN.html", "watch.html", "evidence.html")
LINKED_FILES = {
    "../../data/results/r32/pooling_r16_deepseek.csv": "assets/ledger-replay.csv",
    "../../paper/video/countguard_demo.mp4": "assets/countguard-film.mp4",
    "../../data/results/r16_deepseek_agent_summary.csv": "assets/agent-sessions.csv",
    "../../paper/icde/selected/table1-data.csv": "assets/table1-data.csv",
    "../../paper/figures/fig_results_source.csv": "assets/figure3-data.csv",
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
    *(f"assets/cases/s{i}-en.svg" for i in range(1, 6)),
    "reader-share.png",
    "assets/reader-banner.png",
    "assets/reader.css",
    "assets/ledger-reader.js",
    "assets/ledger-comparison.svg",
    "assets/cohort-checker.svg",
    "assets/cohort-agent.svg",
    "assets/countguard-mark.svg", "social-preview.zh-CN.png", "social-answer.zh-CN.png",
    "assets/publication.css", "assets/film-player.js", "assets/film-poster.webp",
    "social-preview.png", "assets/scenario-reader.css", "assets/decision-room.css", "assets/scenario-reader.js",
    "assets/matrix-geometry.css", "assets/matrix-detail.png", "assets/matrix-desktop.png",
    "assets/workbench-poster.jpg", "assets/view-cell.webp", "assets/view-audit.webp", "assets/view-matrix.webp",
    "assets/scenario-comparison.webp", "assets/scenario-replay.webp", "assets/scenario-guess.webp",
    "assets/type/countguard-400.woff", "assets/type/countguard-600.woff",
)


def package_site():
    sync_chapters(check=True)
    pages = {name: (PROJECT / name).read_text(encoding="utf-8") for name in PAGES}
    files = {name: (PROJECT / name).read_bytes() for name in VISUALS}
    files["assets/type/LICENSE-Inter.txt"] = (PROJECT.parents[1] / "video/public/fonts/LICENSE-Inter.txt").read_bytes()
    for source, destination in LINKED_FILES.items():
        if not any(source in html for html in pages.values()):
            raise ValueError(f"No project page references {source}")
        for name, html in pages.items():
            pages[name] = html.replace(source, destination)
        files[destination] = (PROJECT / source).read_bytes()
    files.update({name: html.encode("utf-8") for name, html in pages.items()})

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
