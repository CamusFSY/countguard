"""Render the two chapter lists from the research film's WebVTT track."""

from html import escape
from pathlib import Path


PROJECT = Path(__file__).resolve().parent
FILM = PROJECT.parents[1] / "paper/video"
CASES = {
    "s1": "s1-attacks",
    "s2": "s2-agent",
    "s3": "s3-routine-task",
    "s4": "s4-beat-the-guard",
    "s5": "s5-output-check",
}


def chapters():
    blocks = (FILM / "chapters.vtt").read_text(encoding="utf-8").strip().split("\n\n")
    assert blocks[0] == "WEBVTT"
    for block in blocks[1:]:
        key, times, title = block.splitlines()
        hour, minute, seconds = times.split(" --> ")[0].split(":")
        start = int(hour) * 3600 + int(minute) * 60 + int(float(seconds))
        stamp = f"{start // 60}:{start % 60:02d}"
        yield key, start, stamp, title


def sync_chapters(check=False):
    links, rows = [], ["| Time | Chapter |", "| --- | --- |"]
    for key, start, stamp, title in chapters():
        links.append(f'    <li><a data-chapter="{key}" data-start="{start}" '
                     f'href="../../paper/video/countguard_demo.mp4#t={start}">'
                     f'<time datetime="PT{start}S">{stamp}</time><span>{escape(title)}</span></a></li>')
        label = f"[{title}](../../docs/project/scenarios.md#{CASES[key]})" if key in CASES else title
        rows.append(f'| <a name="{key}"></a>{stamp} | {label} |')
    for path, lines in [(PROJECT / "watch.html", links), (FILM / "README.md", rows)]:
        text = path.read_text(encoding="utf-8")
        start, rest = text.split("<!-- film-chapters -->")
        _, end = rest.split("<!-- /film-chapters -->")
        rendered = start + "<!-- film-chapters -->\n\n" + "\n".join(lines) + "\n\n<!-- /film-chapters -->" + end
        if check and text != rendered:
            raise ValueError(f"Run docs/project/film_index.py to update {path.name}")
        if not check:
            path.write_text(rendered, encoding="utf-8")


if __name__ == "__main__":
    sync_chapters()
