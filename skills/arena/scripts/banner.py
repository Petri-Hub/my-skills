#!/usr/bin/env python3
"""Add a thin banner with the contender's name to the top of its images.

Usage:
    python3 banner.py <experiment folder> <animal>="<model name>" ...

Reads the images in <experiment folder>/shots/ named <run>-<view>, such as
fox-desktop.png or fox-2-desktop.png, and writes copies with the banner to
shots/labeled/. The originals stay as they are. Give the model name alone: the effort
comes from measures.json and is always shown. For a blind pick, leave the model
empty (fox=""), which hides the effort too.
Needs Pillow (python3-pil).
"""

import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.dont_write_bytecode = True  # keep a __pycache__ folder out of the skill
from contenders import ANIMALS, animal_of, display, read_contenders  # noqa: E402

STRIP, TEXT, QUIET = "#191919", "#ffffff", "#b5b5b5"
EMOJI_SIZE = 109  # Noto Color Emoji is a bitmap font that only loads at this size.


def font_file(pattern):
    """Ask fontconfig for the file of a font. None when that font isn't installed."""
    found = subprocess.run(["fc-list", "-f", "%{file}\n", pattern], capture_output=True, text=True).stdout.split("\n")
    return found[0] or None


def load_font(weight, size):
    file = font_file(f"Noto Sans:style={weight}") or font_file(f"DejaVu Sans:style={weight}")
    return ImageFont.truetype(file, size) if file else ImageFont.load_default(size)


def draw_emoji(emoji, size):
    file = font_file("Noto Color Emoji")
    if not file:
        return None
    tile = Image.new("RGBA", (EMOJI_SIZE * 2, EMOJI_SIZE * 2))
    ImageDraw.Draw(tile).text((20, 20), emoji, font=ImageFont.truetype(file, EMOJI_SIZE), embedded_color=True)
    tile = tile.crop(tile.getbbox())
    tile.thumbnail((size, size))
    return tile


def add_banner(source, target, codename, label, view, color):
    picture = Image.open(source).convert("RGB")
    height = max(34, round(picture.width * 0.042))
    result = Image.new("RGB", (picture.width, picture.height + height), STRIP)
    result.paste(picture, (0, height))
    draw = ImageDraw.Draw(result)
    middle, gap, size = height // 2, height // 3, round(height * 0.48)

    emoji = draw_emoji(ANIMALS[animal_of(codename)][0], round(height * 0.72))
    edge = max(6, height // 6)
    block = edge + height
    draw.rectangle((0, 0, edge, height - 1), fill=color)
    if emoji:
        result.paste(emoji, (edge + (height - emoji.width) // 2 + gap // 4, (height - emoji.height) // 2), emoji)

    x = block + gap
    for text, weight, ink in ((display(codename).split(" ", 1)[1], "Bold", TEXT), (label, "Regular", TEXT)):
        font = load_font(weight, size)
        draw.text((x, middle), text, font=font, fill=ink, anchor="lm")
        x += draw.textlength(text, font=font) + gap
    font = load_font("Regular", round(size * 0.85))
    if x + draw.textlength(view, font=font) + gap < picture.width:
        draw.text((picture.width - gap, middle), view, font=font, fill=QUIET, anchor="rm")
    result.save(target, quality=90)


def main(arguments):
    if len(arguments) < 2 or any("=" not in pair for pair in arguments[1:]):
        raise SystemExit(__doc__)
    folder = Path(arguments[0]).expanduser()
    shots = folder / "shots"
    target = shots / "labeled"
    target.mkdir(parents=True, exist_ok=True)
    for contender in read_contenders(folder, arguments[1:]):
        for run in contender["runs"]:
            codename = run["codename"]
            images = sorted(file for file in shots.glob(f"{codename}-*") if file.suffix in (".png", ".jpg", ".jpeg", ".webp"))
            if not images:
                print(f"no images named {codename}-<view> in {shots}")
            for image in images:
                view = image.stem.removeprefix(f"{codename}-").replace("-", " ")
                add_banner(image, target / image.name, codename, contender["label"], view, contender["dark"])
                print(f"wrote {target / image.name}")


if __name__ == "__main__":
    main(sys.argv[1:])
