import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from fontTools.ttLib import TTFont

from metrics import shift_punctuation, tighten_line_height
from vietnamese import add_missing_characters
from widening import widen_glyphs, widen_positioning

VERSION = "1.000"
STYLES = ("Regular", "Bold", "Italic", "BoldItalic")
STALE_TABLES = ("fpgm", "prep", "cvt ", "hdmx", "VDMX", "LTSH", "gasp", "DSIG", "FFTM")
DESCRIPTION = (
    "Modified from Meslo LG S (Nerd Fonts 3.4.0): letterforms and cell widened, "
    "Menlo line height, and added Vietnamese characters."
)


def describe(font, family, style):
    label = style.replace("BoldI", "Bold I")
    postscript = f"{family.replace(' ', '')}-{style}"
    values = {
        1: family,
        2: label,
        3: f"{VERSION};{postscript}",
        4: f"{family} {label}",
        5: f"Version {VERSION}; based on Meslo LG S 1.210; Nerd Fonts 3.4.0",
        6: postscript,
        10: DESCRIPTION,
        13: "Licensed under the Apache License, Version 2.0",
        14: "http://www.apache.org/licenses/LICENSE-2.0",
        16: family,
        17: label,
    }
    table = font["name"]
    table.names = [record for record in table.names if record.nameID not in {*values, 18, 21, 22}]
    for name_id, value in values.items():
        table.setName(value, name_id, 3, 1, 0x409)
        table.setName(value, name_id, 1, 0, 0)
    font["head"].fontRevision = float(VERSION)


def set_style_bits(font, style):
    bold, italic = "Bold" in style, "Italic" in style
    font["head"].macStyle = bold | italic << 1
    selection = font["OS/2"].fsSelection & ~0b1100001
    font["OS/2"].fsSelection = selection | italic | bold << 5 | (not bold and not italic) << 6


def build(job):
    source, output, percent, style = job
    font = TTFont(source / f"MesloLGSNerdFontMono-{style}.ttf")
    shift_punctuation(font, style)
    tighten_line_height(font)
    add_missing_characters(font)
    widen_glyphs(font, percent / 100)
    widen_positioning(font, percent / 100)
    describe(font, f"Meslo Wide {percent}", style)
    set_style_bits(font, style)
    for tag in STALE_TABLES:
        if tag in font:
            del font[tag]
    target = output / f"MesloWide{percent}-{style}.ttf"
    font.save(target)
    return target


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("--output", type=Path, default=Path("fonts"))
    parser.add_argument("--percent", type=int, default=105)
    options = parser.parse_args()
    options.output.mkdir(parents=True, exist_ok=True)
    jobs = [(options.source, options.output, options.percent, style) for style in STYLES]
    with ProcessPoolExecutor(max_workers=len(STYLES)) as pool:
        for target in pool.map(build, jobs):
            print(target)


if __name__ == "__main__":
    main()
