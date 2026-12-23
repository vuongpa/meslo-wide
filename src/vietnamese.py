import math
import unicodedata

from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen

LOWER = "ảắẳẵấầẩẫẻếềểễỉỏốồổỗởủửỷ"
CHARACTERS = LOWER + LOWER.upper()
GRAVE, ACUTE, CIRCUMFLEX, TILDE, BREVE, HOOK = 0x300, 0x301, 0x302, 0x303, 0x306, 0x309
DOTLESS_I = 0x131
STACKED_MARKS = {
    (CIRCUMFLEX, ACUTE): (0.78, 370, -165),
    (CIRCUMFLEX, GRAVE): (0.78, -370, -165),
    (CIRCUMFLEX, HOOK): (0.72, 370, -165),
    (CIRCUMFLEX, TILDE): (0.80, 0, 45),
    (BREVE, ACUTE): (0.78, 20, -60),
    (BREVE, GRAVE): (0.78, -20, -60),
    (BREVE, HOOK): (0.72, 0, -60),
    (BREVE, TILDE): (0.80, 0, 60),
}
SINGLE_MARK_UPPER = (0.80, 0, 70)
SINGLE_MARK_LOWER = (0.92, 0, 130)


def bounds(font, codepoint):
    glyph = font["glyf"][font.getBestCmap()[codepoint]]
    return glyph.xMin, glyph.yMin, glyph.xMax, glyph.yMax


def layout(font, character):
    letter, *marks = (ord(c) for c in unicodedata.normalize("NFD", character))
    top_mark = marks[-1]
    plain = DOTLESS_I if letter == ord("i") else letter
    carrier = plain
    if len(marks) == 2:
        carrier = ord(unicodedata.normalize("NFC", chr(letter) + chr(marks[0])))
    stacked = STACKED_MARKS.get((marks[0], top_mark)) if len(marks) == 2 else None
    x_min, y_min, x_max, y_max = bounds(font, plain)
    if stacked:
        scale, dx, gap = stacked
        bottom = bounds(font, carrier)[3] + gap
    else:
        scale, dx, gap = SINGLE_MARK_UPPER if character.isupper() else SINGLE_MARK_LOWER
        bottom = y_max + gap
    mark_x_min, mark_y_min, mark_x_max, mark_y_max = bounds(font, top_mark)
    slant = math.tan(math.radians(-font["post"].italicAngle))
    height = (mark_y_max - mark_y_min) * scale
    center = (x_min + x_max) / 2 + dx + slant * (bottom + height / 2 - (y_min + y_max) / 2)
    offset_x = center - scale * (mark_x_min + mark_x_max) / 2
    offset_y = bottom - scale * mark_y_min
    return carrier, top_mark, (scale, 0, 0, scale, offset_x, offset_y)


def draw(font, codepoint, pen):
    glyph_set = font.getGlyphSet()
    recording = DecomposingRecordingPen(glyph_set)
    glyph_set[font.getBestCmap()[codepoint]].draw(recording)
    recording.replay(pen)


def add_missing_characters(font):
    cmap = font.getBestCmap()
    advance = font["hmtx"][cmap[ord("a")]][0]
    composed = {}
    for character in CHARACTERS:
        if ord(character) in cmap:
            continue
        carrier, mark, transform = layout(font, character)
        pen = TTGlyphPen(None)
        draw(font, carrier, pen)
        draw(font, mark, TransformPen(pen, transform))
        composed[character] = pen.glyph()
    font.setGlyphOrder(font.getGlyphOrder() + [f"uni{ord(c):04X}" for c in composed])
    for character, glyph in composed.items():
        name = f"uni{ord(character):04X}"
        font["glyf"].glyphs[name] = glyph
        glyph.recalcBounds(font["glyf"])
        font["hmtx"].metrics[name] = (advance, glyph.xMin)
        for table in font["cmap"].tables:
            if table.isUnicode():
                table.cmap[ord(character)] = name
