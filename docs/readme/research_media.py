"""Make the reader illustrations from the published paper and original film."""

from io import BytesIO
from pathlib import Path
import subprocess

import fitz
from PIL import Image, ImageDraw, ImageFont, ImageOps


ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "docs/project/assets"
FONTS = ROOT / "video/public/fonts"
INK = "#103638"
CREAM = "#fcf9ee"
MINT = "#b6d8c7"
CHARCOAL = "#142b2c"


def font(face, size):
    return ImageFont.truetype(str(FONTS / face), size)


def page_image(page, scale, clip=None):
    bitmap = page.get_pixmap(matrix=fitz.Matrix(scale, scale), clip=clip, alpha=False)
    return Image.frombytes("RGB", (bitmap.width, bitmap.height), bitmap.samples)


def paper_detail():
    with fitz.open(ROOT / "paper/icde/main.pdf") as pdf:
        page = pdf[2]
        bounds = fitz.Rect(310, 373, 565, 463)
        detail = page_image(page, 5, bounds)
        locator = page_image(page, 1)
        ImageDraw.Draw(locator).rectangle(tuple(bounds), outline="#933d1b", width=6)
    canvas = Image.new("RGB", (1440, 508), CREAM)
    draw = ImageDraw.Draw(canvas)
    mono = font("JetBrainsMono-Medium.ttf", 20)
    draw.text((44, 28), "FIGURE 3B", font=mono, fill=INK)
    draw.text((1028, 28), "PAPER  /  PAGE 3 OF 4", font=mono, fill=INK)
    draw.line((44, 70, 1396, 70), fill="#abbdb1", width=2)
    detail = ImageOps.contain(detail, (902, 342), Image.Resampling.LANCZOS)
    x, y = 63, 103 + (334 - detail.height) // 2
    draw.rectangle((44, 94, 991, 455), fill="white", outline="#c1c7bc", width=2)
    canvas.paste(detail, (x, y))
    locator = ImageOps.contain(locator, (293, 376), Image.Resampling.LANCZOS)
    x, y = 1055, 91
    draw.rectangle((x-1, y-1, x+locator.width, y+locator.height), outline="#aab7ac", width=2)
    canvas.paste(locator, (x, y))
    # The rule meets the highlighted panel at its actual position on page three.
    target_y = y + round(418 / 792 * locator.height)
    draw.line((992, target_y, x + round(310 / 612 * locator.width), target_y), fill="#933d1b", width=2)
    canvas.save(ASSETS / "paper-detail.webp", lossless=True, method=6)


def frame(seconds):
    command = ["ffmpeg", "-v", "error", "-ss", str(seconds), "-i",
               str(ROOT / "paper/video/countguard_demo.mp4"), "-frames:v", "1",
               "-c:v", "png", "-f", "image2pipe", "-"]
    return Image.open(BytesIO(subprocess.check_output(command))).convert("RGB")


def film_stills():
    opening = frame(14)
    opening.resize((1280, 720), Image.Resampling.LANCZOS).save(ASSETS / "film-poster.webp", quality=87, method=6)
    shots = [
        (opening, (500, 160, 1750, 925), "00:14", "The revealing total"),
        (frame(167), (322, 138, 1572, 902), "02:47", "The routine request"),
        (frame(177.5), (317, 116, 1574, 885), "02:57", "The checker’s view"),
    ]
    canvas = Image.new("RGB", (1440, 440), CHARCOAL)
    draw = ImageDraw.Draw(canvas)
    mono = font("JetBrainsMono-Medium.ttf", 23)
    heading = font("InterDisplay-SemiBold.otf", 31)
    for i, (source, box, stamp, title) in enumerate(shots):
        x = 34 + i * 463
        draw.text((x, 20), stamp, font=mono, fill=MINT)
        draw.line((x, 64, x + 445, 64), fill="#638680", width=2)
        crop = ImageOps.fit(source.crop(box), (445, 272), method=Image.Resampling.LANCZOS)
        canvas.paste(crop, (x, 79))
        draw.text((x, 367), title, font=heading, fill=CREAM)
    canvas.save(ASSETS / "film-stills.webp", quality=92, method=6)


if __name__ == "__main__":
    paper_detail()
    film_stills()
