VERTICAL_METRICS = {
    "hhea": {"ascent": 1901, "descent": -483, "lineGap": 0},
    "OS/2": {
        "sTypoAscender": 1556,
        "sTypoDescender": -492,
        "sTypoLineGap": 410,
        "usWinAscent": 1901,
        "usWinDescent": 483,
    },
}
PUNCTUATION_SHIFTS = {
    "Regular": {"*": (0, -285)},
    "Bold": {"*": (0, -285), "|": (0, 9), "]": (35, 1)},
    "Italic": {"*": (0, -285), "|": (0, 9)},
    "BoldItalic": {"*": (0, -285), "|": (0, 9)},
}
PRIVATE_USE_AREA = range(0xE000, 0xF900)


def shift_punctuation(font, style):
    for character, offset in PUNCTUATION_SHIFTS[style].items():
        glyph = font["glyf"][font.getBestCmap()[ord(character)]]
        glyph.coordinates.translate(offset)
        glyph.recalcBounds(font["glyf"])


def tighten_line_height(font):
    old_top, old_bottom = font["hhea"].ascent, font["hhea"].descent
    new_top, new_bottom = VERTICAL_METRICS["hhea"]["ascent"], VERTICAL_METRICS["hhea"]["descent"]
    ratio = (new_top - new_bottom) / (old_top - old_bottom)
    for name in {name for code, name in font.getBestCmap().items() if code in PRIVATE_USE_AREA}:
        glyph = font["glyf"][name]
        if glyph.numberOfContours > 0 and (glyph.yMax > new_top or glyph.yMin < new_bottom):
            glyph.coordinates.scale((1, ratio))
            glyph.coordinates.translate((0, new_bottom - old_bottom * ratio))
            glyph.coordinates.toInt()
            glyph.recalcBounds(font["glyf"])
    for tag, fields in VERTICAL_METRICS.items():
        for field, value in fields.items():
            setattr(font[tag], field, value)
