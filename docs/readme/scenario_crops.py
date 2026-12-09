"""Crop the research-console captures used in the film for the five-scenario guide."""

import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
CAPTURES = ROOT / "video/public/ui4"
ASSETS = ROOT / "docs/project/assets"


def crop(image, coords, scale):
    return image.crop(tuple(round(edge * scale) for edge in coords))


def comparison(boxes, scale):
    # Retain each original heading and its final score. Omit the query history
    # between them so all three policies remain legible on a phone.
    column_width, gap = 133 * scale, 7 * scale
    sheet = Image.new("RGB", (3 * column_width + 2 * gap, 85 * scale), "white")
    with Image.open(CAPTURES / "a1.jpg") as source:
        for i, policy in enumerate(("primary", "lg-public", "lg-strict")):
            header, total = boxes["col-" + policy], boxes["tot-" + policy]
            right = header["x"] + header["w"] + 3
            left = right - 133
            heading = crop(source, (left, header["y"]-4, right, header["y"]+header["h"]), scale)
            score = crop(source, (left, total["y"]+11, right, total["y"]+total["h"]), scale)
            x = i * (column_width + gap)
            sheet.paste(heading, (x, 0))
            sheet.paste(score, (x, 41 * scale))
    sheet.save(ASSETS / "scenario-comparison.webp", lossless=True)


def focus(source_name, output_name, boxes, first, last, scale, *, last_height=None):
    start, end = boxes[first], boxes[last]
    bottom = end["y"] + (last_height if last_height is not None else end["h"])
    coords = (start["x"]-10, start["y"]-8, start["x"]+start["w"]+10, bottom+8)
    with Image.open(CAPTURES / source_name) as source:
        crop(source, coords, scale).save(ASSETS / output_name, lossless=True)


if __name__ == "__main__":
    capture = json.loads((CAPTURES / "states.json").read_text(encoding="utf-8"))
    states, scale = capture["states"], capture["dpr"]
    comparison(states["a1"]["boxes"], scale)
    focus("scf.jpg", "scenario-replay.webp", states["scf"]["boxes"], "s2cf", "s2-verdict", scale)
    focus("g4.jpg", "scenario-guess.webp", states["g4"]["boxes"], "s3-guess", "s3-reveal", scale, last_height=25)
