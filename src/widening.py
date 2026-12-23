def widen_glyphs(font, factor):
    glyf, hmtx = font["glyf"], font["hmtx"]
    names = font.getGlyphOrder()
    for name in names:
        glyph = glyf[name]
        glyph.removeHinting()
        if glyph.isComposite():
            for component in glyph.components:
                component.x = round(component.x * factor)
        elif glyph.numberOfContours > 0:
            glyph.coordinates.scale((factor, 1))
            glyph.coordinates.toInt()
    for name in names:
        glyf[name].recalcBounds(glyf)
    for name, (advance, _) in list(hmtx.metrics.items()):
        hmtx.metrics[name] = (round(advance * factor), getattr(glyf[name], "xMin", 0) or 0)
    font["OS/2"].xAvgCharWidth = round(font["OS/2"].xAvgCharWidth * factor)


def walk(node, visit, seen):
    if id(node) in seen:
        return
    seen.add(id(node))
    if isinstance(node, (list, tuple)):
        for item in node:
            walk(item, visit, seen)
    elif hasattr(node, "__dict__"):
        visit(node)
        for item in list(vars(node).values()):
            walk(item, visit, seen)


def widen_positioning(font, factor):
    if "GPOS" not in font:
        return

    def visit(node):
        for attribute in ("XCoordinate", "XPlacement", "XAdvance"):
            value = getattr(node, attribute, None)
            if isinstance(value, int):
                setattr(node, attribute, round(value * factor))

    font.ensureDecompiled()
    walk(font["GPOS"].table, visit, set())
