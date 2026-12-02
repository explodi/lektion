#!/usr/bin/env python3
"""Build Lektion from the unmodified Lekton files in upstream/.

Lektion is Lekton (Accademia di Belle Arti di Urbino, SIL OFL 1.1) with the
glyphs German, Portuguese, Polish, Turkish, Russian and Ukrainian need and
Lekton lacks, drawn from Lekton's own shapes:

  Regular  „ U+201E  ‚ U+201A
           АБВГДЖЗИІЛМНОПРСТУФХЦЧЯ абвгдежзийклмнопрстуфхцчшщыьэюяёєії
  Italic   „ U+201E  ‚ U+201A  ß U+00DF  – U+2013  — U+2014  ª U+00AA  º U+00BA
           Ą ą Ć ć Ę ę Ł ł Ń ń Ś ś Ź ź Ż ż (Polish)  Ğ ğ İ Ş ş (Turkish)
           БВГДП авгдежзийклмнопрстуфхчщыюяі

  „ ‚   Lekton's ” and ’, lowered so their tops meet the comma's top and
        centred on the comma, as references to the same outlines (composites).
  ß – — (Italic) Lekton Regular's outlines through the transform that turns
        Lekton Regular into Lekton Italic, measured from glyphs both styles
        draw with the same points (n, u, L, R, 1): a slight horizontal
        condensing, the italic slant and a shift. Every advance stays 500.
  ª º   (Italic) Lekton Italic's own a and o, made small as Lekton Regular
        makes its ª and º: scaled to their height, strokes thickened to their
        weight, and set where the transform above puts them.
  Ą … ş (Italic) Lekton Italic's own letter with Lekton Regular's mark
        (ogonek, stroke, breve, dot) through the transform; the acute and the
        cedilla are Lekton Italic's own, from é and ç. Marks below the
        baseline follow the italic letter's foot; capitals' marks above sit as
        high as Lekton Italic sets Ö's dieresis.
  Cyrillic (only the letters Russian and Ukrainian text set in each style
        needs) Lekton's Latin look-alikes (А В І М Н О Р С Т Х, а е о р с у х
        і ё ї) as references to the same outlines; every other letter a union of
        Lekton Regular's own outlines, stems, bars and bowls: И Я и я are N, R
        and the small capitals n, r turned around, в к м н т the small
        capitals b k m h t at the x-height, Ж ж K's arms both ways, З з the 3,
        Л л J's hook, У y on the baseline, Ч ч U and u raised onto a stem, Б ь
        P's bowl upside down, й ŭ's breve; a part scaled to fit keeps its
        stems and bars at their weight. Italic puts them through the
        regular-to-italic transform, its look-alikes being Lekton Italic's own.

  python3 build.py                     fonts/Lektion-{Regular,Italic}.{ttf,woff2}
  python3 build.py --install DIR       also copies the TTFs into DIR
  python3 specimens/make.py           renders the specimens (needs Pillow)

Needs fontTools and skia-pathops (and brotli for WOFF2):
pip install fonttools skia-pathops brotli
"""

import argparse
import math
import shutil
from array import array
from copy import deepcopy
from itertools import accumulate
from pathlib import Path

import pathops
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphComponent, GlyphCoordinates
from fontTools.ttLib.tables.ttProgram import Program

HERE = Path(__file__).resolve().parent
UPSTREAM = HERE / "upstream"
OUT = HERE / "fonts"
FAMILY = "Lektion"
VERSION = "1.300"
COPYRIGHT = "Copyright (c) 2026 explodi (Lektion), derived from Lekton by the Accademia di Belle Arti di Urbino."
ADVANCE = 500
# 2026-12-02 00:00 UTC, in seconds since 1904 (the 'head' table's epoch).
RELEASED = 3879014400
# Glyphs both Lekton styles draw with the same points, in the same order.
FIT_GLYPHS = ["n", "u", "L", "R", "one"]
# Lekton Regular's ª and º are 0.63 of its a and o tall, with strokes 0.84 as
# thick (º's sides 48 units, o's 57): a plain scaling would leave them 6 units
# thin on each side.
ORDINAL_THICKENING = 6
# Polish and Turkish letters for Italic: (name, codepoint, Lekton Italic's
# base letter, the Lekton Italic letter whose mark it shares, if any).
ACCENTED = [
    ("Aogonek", 0x0104, "A", None), ("aogonek", 0x0105, "a", None),
    ("Cacute", 0x0106, "C", "Eacute"), ("cacute", 0x0107, "c", "eacute"),
    ("Eogonek", 0x0118, "E", None), ("eogonek", 0x0119, "e", None),
    ("Gbreve", 0x011E, "G", None), ("gbreve", 0x011F, "g", None),
    ("Idotaccent", 0x0130, "I", None),
    ("Lslash", 0x0141, "L", None), ("lslash", 0x0142, "l", None),
    ("Nacute", 0x0143, "N", "Eacute"), ("nacute", 0x0144, "n", "eacute"),
    ("Sacute", 0x015A, "S", "Eacute"), ("sacute", 0x015B, "s", "eacute"),
    ("Scedilla", 0x015E, "S", "Ccedilla"), ("scedilla", 0x015F, "s", "ccedilla"),
    ("Zacute", 0x0179, "Z", "Eacute"), ("zacute", 0x017A, "z", "eacute"),
    ("Zdotaccent", 0x017B, "Z", None), ("zdotaccent", 0x017C, "z", None),
]
# Lekton Regular draws these letters' outlines anew around their marks; their
# capital's mark, moved to the small letter's lowest point, is the same mark.
REDRAWN = {"aogonek": "Aogonek", "eogonek": "Eogonek", "scedilla": "Scedilla"}
CAP_HEIGHT = 655
# Russian and Ukrainian: the Cyrillic letters their strings set in each style
# (Deep Terror's card texts and buttons in Regular, its invocations and credit
# roles in Italic), and no others.
CYRILLIC_REGULAR = "АБВГДЖЗИІЛМНОПРСТУФХЦЧЯабвгдежзийклмнопрстуфхцчшщыьэюяёєії"
CYRILLIC_ITALIC = "БВГДПавгдежзийклмнопрстуфхчщыюяі"
# Cyrillic letters that are Lekton's Latin ones: references to the same outlines.
LOOKALIKES = {
    "А": "A", "В": "B", "І": "I", "М": "M", "Н": "H", "О": "O", "Р": "P", "С": "C", "Т": "T", "Х": "X",
    "а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x", "і": "i", "ё": "edieresis", "ї": "idieresis",
}
ITALIC_LOOKALIKES = {"В": "B", "а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x", "і": "i"}


def bounds(font, name):
    pen = BoundsPen(font.getGlyphSet())
    font.getGlyphSet()[name].draw(pen)
    return pen.bounds


def add_glyph(font, name, codepoint, glyph, advance=ADVANCE):
    """Adds `glyph` as `name`, mapped from `codepoint` in every Unicode cmap."""
    order = font.getGlyphOrder()
    if name in order:
        raise SystemExit(f"{name} is already in the font")
    font.setGlyphOrder(order + [name])
    font["glyf"].glyphs[name] = glyph
    font["glyf"].glyphOrder = font.getGlyphOrder()
    glyph.recalcBounds(font["glyf"])
    font["hmtx"][name] = (advance, getattr(glyph, "xMin", 0))
    for table in font["cmap"].tables:
        if table.isUnicode():
            table.cmap[codepoint] = name


def low_quote(font, name, codepoint, source):
    """`source` (” or ’) lowered to the comma: tops level, centres aligned."""
    comma, quote = bounds(font, "comma"), bounds(font, source)
    dx = round((comma[0] + comma[2]) / 2 - (quote[0] + quote[2]) / 2)
    dy = round(comma[3] - quote[3])
    component = GlyphComponent()
    component.glyphName, component.x, component.y, component.flags = source, dx, dy, 0x4  # ROUND_XY_TO_GRID
    glyph = Glyph()
    glyph.numberOfContours, glyph.components = -1, [component]
    add_glyph(font, name, codepoint, glyph)


def italic_transform(regular, italic):
    """x' = a·x + b·y + c (y unchanged): least squares over FIT_GLYPHS."""
    rows, targets = [], []
    for name in FIT_GLYPHS:
        r = regular["glyf"][name].getCoordinates(regular["glyf"])[0]
        i = italic["glyf"][name].getCoordinates(italic["glyf"])[0]
        if len(r) != len(i):
            raise SystemExit(f"{name}: the styles' point counts differ; pick another glyph to fit")
        rows += [(x, y, 1.0) for x, y in r]
        targets += [x for x, _ in i]
    # Normal equations for three unknowns, without numpy.
    m = [[sum(p[i] * p[j] for p in rows) for j in range(3)] for i in range(3)]
    v = [sum(p[i] * t for p, t in zip(rows, targets)) for i in range(3)]
    for col in range(3):
        pivot = max(range(col, 3), key=lambda r: abs(m[r][col]))
        m[col], m[pivot], v[col], v[pivot] = m[pivot], m[col], v[pivot], v[col]
        for r in range(3):
            if r != col:
                f = m[r][col] / m[col][col]
                m[r] = [a - f * b for a, b in zip(m[r], m[col])]
                v[r] -= f * v[col]
    a, b, c = (v[i] / m[i][i] for i in range(3))
    error = max(abs(a * x + b * y + c - t) for (x, y, _), t in zip(rows, targets))
    if error > 12:
        raise SystemExit(f"the regular-to-italic fit is off by {error:.1f} units")
    return a, b, c, error


def transformed(regular, name, matrix):
    pen = TTGlyphPen(None)
    a, b, c = matrix
    regular.getGlyphSet()[name].draw(TransformPen(pen, (a, 0, b, 1, c, 0)))
    return pen.glyph()


def thickened(points, ends, amount, vertical=None):
    """Each contour's points moved `amount` units outward from the ink, along
    the bisector of their neighbours' normals: TrueType draws ink to the right
    of a contour's direction, so the left is outward for outlines and counters
    alike. With `vertical`, points move `amount` across and `vertical` up or
    down: stems gain 2·amount of width and bars 2·vertical of thickness."""
    vertical = amount if vertical is None else vertical
    moved, start = [], 0
    for end in ends:
        contour = points[start:end + 1]
        count = len(contour)
        for k, (x, y) in enumerate(contour):
            normals = []
            for step in (-1, 1):
                j = (k + step) % count
                while contour[j] == (x, y) and j != k:
                    j = (j + step) % count
                dx, dy = (x - contour[j][0], y - contour[j][1]) if step < 0 else (contour[j][0] - x, contour[j][1] - y)
                length = math.hypot(dx, dy) or 1.0
                normals.append((-dy / length, dx / length))
            bx, by = normals[0][0] + normals[1][0], normals[0][1] + normals[1][1]
            length = math.hypot(bx, by) or 1.0
            bx, by = bx / length, by / length
            # The miter: a corner's point moves further, so both edges move `amount`.
            reach = 1 / max(bx * normals[0][0] + by * normals[0][1], 0.5)
            moved.append((x + bx * reach * amount, y + by * reach * vertical))
        start = end + 1
    return moved


def ordinal(regular, italic, name, codepoint, letter, matrix):
    """Lekton Italic's `letter` as the small ª or º: its height and place are
    Lekton Regular's `name`, through the regular-to-italic transform."""
    model, source = bounds(regular, name), bounds(italic, letter)
    scale = (model[3] - model[1] - 2 * ORDINAL_THICKENING) / (source[3] - source[1])
    glyph = deepcopy(italic["glyf"][letter])
    points, ends, _ = glyph.getCoordinates(italic["glyf"])
    small = [(x * scale, y * scale) for x, y in points]
    grown = thickened(small, ends, ORDINAL_THICKENING)
    # Bottom on the regular's, centre where the transform puts the regular's centre.
    a, b, c = matrix
    centre_x = a * (model[0] + model[2]) / 2 + b * (model[1] + model[3]) / 2 + c
    xs, ys = [x for x, _ in grown], [y for _, y in grown]
    dx, dy = centre_x - (min(xs) + max(xs)) / 2, model[1] - min(ys)
    glyph.coordinates = GlyphCoordinates([(round(x + dx), round(y + dy)) for x, y in grown])
    add_glyph(italic, name, codepoint, glyph)


def contours(font, name):
    """`name`'s contours as lists of (x, y, on-curve) points."""
    points, ends, flags = font["glyf"][name].getCoordinates(font["glyf"])
    starts = [0] + [end + 1 for end in ends[:-1]]
    return [[(x, y, flags[i] & 1) for i, (x, y) in enumerate(points[start:end + 1], start)]
            for start, end in zip(starts, ends)]


def mark(font, name):
    """The contours `name` draws besides those of its base letter, the letter
    its name starts with."""
    letter = contours(font, name[0])
    return [contour for contour in contours(font, name) if contour not in letter]


def place(contours_):
    """The centre of the contours' box and its bottom."""
    points = sum(contours_, [])
    xs, ys = [x for x, _, _ in points], [y for _, y, _ in points]
    return (min(xs) + max(xs)) / 2, min(ys)


def foot(font, name):
    """The middle of `name`'s lowest points."""
    points = sum(contours(font, name), [])
    bottom = min(y for _, y, _ in points)
    xs = [x for x, y, _ in points if y == bottom]
    return (min(xs) + max(xs)) / 2, bottom


def moved(contour, dx, dy):
    return [(x + dx, y + dy, on) for x, y, on in contour]


def regular_mark(regular, name):
    if name not in REDRAWN:
        return mark(regular, name)
    capital = REDRAWN[name]
    dx = foot(regular, name)[0] - foot(regular, capital)[0]
    return [moved(contour, dx, 0) for contour in mark(regular, capital)]


def accented(regular, italic, name, codepoint, base, shares, matrix):
    """Lekton Italic's `base` with Lekton Regular's mark from `name`, set where
    the regular-to-italic transform puts it. A mark hanging below the baseline
    also follows Lekton Italic's letter where its foot strays from the
    transform's. Where Lekton Italic draws the mark itself (`shares`: é for an
    acute, ç for a cedilla), its own mark is used, at its own height and as far
    from that place as it is in `shares`. A capital's mark above the letter
    rises as far as Lekton Italic raises Ö's dieresis over Lekton Regular's."""
    a, b, c = matrix
    transform = lambda contour: [(a * x + b * y + c, y, on) for x, y, on in contour]

    def italic_place(regular_contours, letter):
        placed = [transform(contour) for contour in regular_contours]
        if place(placed)[1] < 0:
            (x, y), (italic_x, _) = foot(regular, letter), foot(italic, letter)
            placed = [moved(contour, italic_x - (a * x + b * y + c), 0) for contour in placed]
        return placed

    placed = italic_place(regular_mark(regular, name), name[0])
    x, bottom = place(placed)
    if shares:
        own = mark(italic, shares)
        model_x, _ = place(italic_place(mark(regular, shares), shares[0]))
        placed = [moved(contour, x - model_x, 0) for contour in own]
    elif bottom > CAP_HEIGHT:
        rise = place(mark(italic, "Odieresis"))[1] - place(mark(regular, "Odieresis"))[1]
        placed = [moved(contour, 0, rise) for contour in placed]
    outlines = contours(italic, base) + placed
    points = sum(outlines, [])
    glyph = deepcopy(italic["glyf"][base])
    glyph.coordinates = GlyphCoordinates([(round(x), round(y)) for x, y, _ in points])
    glyph.flags = array("B", [on for _, _, on in points])
    glyph.endPtsOfContours = [end - 1 for end in accumulate(len(contour) for contour in outlines)]
    glyph.numberOfContours = len(outlines)
    glyph.program = Program()
    glyph.program.fromBytecode(b"")
    add_glyph(italic, name, codepoint, glyph)


# Cyrillic: drawn as unions of Lekton Regular's own outlines, stems, bars and
# bowls (skia-pathops removes the overlaps), in Lekton Regular's units.

def outline(font, name, matrix=(1, 0, 0, 1, 0, 0)):
    path = pathops.Path()
    glyphs = font.getGlyphSet()
    glyphs[name].draw(TransformPen(pathops.PathPen(path, glyphs), matrix))
    return pathops.simplify(path, clockwise=True)


def box(x0, y0, x1, y1):
    """A stem or a bar."""
    path = pathops.Path()
    pen = pathops.PathPen(path)
    pen.moveTo((x0, y0)), pen.lineTo((x0, y1)), pen.lineTo((x1, y1)), pen.lineTo((x1, y0)), pen.closePath()
    return path


def polygon(*points):
    path = pathops.Path()
    pen = pathops.PathPen(path)
    pen.moveTo(points[0])
    for point in points[1:]:
        pen.lineTo(point)
    pen.closePath()
    return path


def bowl(x0, y0, x1, y1, side, cap):
    """A bowl drawn as Lekton draws o: four off-curve corners, a superellipse,
    and its counter inset `side` at the sides and `cap` at top and bottom."""
    path = pathops.Path()
    pen = pathops.PathPen(path)
    pen.qCurveTo((x0, y1), (x1, y1), (x1, y0), (x0, y0), None)
    pen.closePath()
    pen.qCurveTo((x0 + side, y1 - cap), (x0 + side, y0 + cap), (x1 - side, y0 + cap), (x1 - side, y1 - cap), None)
    pen.closePath()
    return path


def united(*paths):
    result = pathops.Path()
    for path in paths:
        result = pathops.op(result, path, pathops.PathOp.UNION, clockwise=True)
    return result


def without(path, cut):
    return pathops.op(path, cut, pathops.PathOp.DIFFERENCE, clockwise=True)


def within(path, x0, y0, x1, y1):
    return pathops.op(path, box(x0, y0, x1, y1), pathops.PathOp.INTERSECTION, clockwise=True)


def mapped(path, matrix):
    result = pathops.Path()
    path.draw(TransformPen(pathops.PathPen(result), matrix))
    return pathops.simplify(result, clockwise=True)


def shifted(path, dx=0, dy=0):
    return mapped(path, (1, 0, 0, 1, dx, dy))


def mirrored(path):
    """Left for right, about the middle of the advance."""
    return mapped(path, (-1, 0, 0, 1, ADVANCE, 0))


def tt_glyph(path):
    pen = TTGlyphPen(None)
    pathops.simplify(path, clockwise=True).draw(pen)
    glyph = pen.glyph()
    glyph.program = Program()
    glyph.program.fromBytecode(b"")
    return glyph


def resized(path, sx, sy, stem, bar):
    """`path` scaled by sx and sy about the origin, its outlines then moved out
    so that `stem`-wide strokes and `bar`-thick bars keep their weight, and its
    bottom where the scaling put it."""
    scaled = mapped(path, (sx, 0, 0, sy, 0, 0))
    glyph = tt_glyph(scaled)
    points = thickened(list(glyph.coordinates), glyph.endPtsOfContours, stem * (1 - sx) / 2, bar * (1 - sy) / 2)
    glyph.coordinates = GlyphCoordinates(points)
    result = pathops.Path()
    glyph.draw(pathops.PathPen(result), None)
    result = pathops.simplify(result, clockwise=True)
    return shifted(result, 0, scaled.bounds[1] - result.bounds[1])


def cyrillic_shapes(regular):
    """The Cyrillic letters Lekton Regular has no Latin look-alike for."""
    glyph = lambda name: outline(regular, name)
    cap, x_height, ascender, tail = CAP_HEIGHT, 475, 664, -150
    # Lekton's small capitals are 517 units tall: scaled by this, their 50-unit
    # bars kept 50 thick, they are x_height tall.
    small_cap = (x_height - 50) / (517 - 50)
    at_x_height = lambda name: resized(glyph(name), 1, small_cap, 54, 50)

    def soft_sign(source, stem_right, top):
        """The bowl of P (or its small capital) upside down, `top` units tall."""
        height = glyph(source).bounds[3]
        part = mapped(without(glyph(source), box(-100, -300, stem_right, 1000)), (1, 0, 0, -1, 0, height))
        part = shifted(part, 0, -part.bounds[1])
        return resized(part, 1, top / part.bounds[3], 54, 50)

    def k_arms(source, stem_right, sx, sy):
        """K's (or its small capital's) arms, narrowed to the right of a middle stem."""
        arms = without(glyph(source), box(-100, -100, stem_right, 1000))
        return shifted(resized(shifted(arms, -stem_right, 0), sx, sy, 70, 50), 270, 0)

    def flag():
        """б's ascender: up from the bowl's left side and round into a bar."""
        path = pathops.Path()
        pen = pathops.PathPen(path)
        pen.moveTo((59, 240)), pen.lineTo((59, 540)), pen.qCurveTo((59, ascender), (183, ascender))
        pen.lineTo((420, ascender)), pen.lineTo((420, ascender - 49)), pen.lineTo((183, ascender - 49))
        pen.qCurveTo((116, ascender - 49), (116, 540)), pen.lineTo((116, 240)), pen.closePath()
        return path

    # J without its top bar: Л's left leg and its hook, narrowed.
    j_leg = without(glyph("J"), box(-100, 605, 1000, 1000))
    left_leg = shifted(resized(shifted(j_leg, -257, 0), 0.55, 1, 55, 0), 162, 0)
    shapes = {
        "Б": united(box(69, 0, 124, cap), box(69, 604, 428, cap), soft_sign("P", 124, 363)),
        "Г": united(box(86, 0, 141, cap), box(86, 604, 428, cap)),  # F's stem and top bar
        "Д": united(box(28, 0, 472, 50), box(28, tail, 83, 0), box(417, tail, 472, 0), box(363, 0, 418, cap),
                    box(140, 605, 418, cap), polygon((140, cap), (195, cap), (138, 50), (83, 50))),
        "Ж": united(box(222, 0, 278, cap), k_arms("K", 126, 0.62, 1), mirrored(k_arms("K", 126, 0.62, 1))),
        "З": mapped(glyph("three"), (1, 0, 0, 675 / 653, 0, 10 * 675 / 653 - 10)),  # 3 at the rounds' height
        "И": mirrored(glyph("N")),
        "Л": united(box(391, 0, 446, cap), box(150, 605, 446, cap), left_leg),
        "П": united(box(54, 0, 109, cap), box(391, 0, 446, cap), box(54, 604, 446, cap)),  # H's stems
        "У": mapped(glyph("y"), (1, 0, 0, cap / 681, 0, 206 * cap / 681)),  # y, standing on the baseline
        "Ф": united(box(222, 0, 278, cap), bowl(36, 95, 464, 565, 52, 50)),
        "Ц": united(box(54, 0, 109, cap), box(363, 0, 418, cap), box(54, 0, 472, 50), box(417, tail, 472, 0)),
        "Ч": united(within(shifted(resized(glyph("U"), 1, 0.7, 54, 50), 0, 300), 0, 0, ADVANCE, cap), box(391, 0, 446, cap)),
        "Я": mirrored(glyph("R")),
        "б": united(bowl(59, -9, 441, 481, 57, 52), flag()),
        "в": at_x_height("b.sc"),
        "г": united(box(100, 0, 153, x_height), box(100, 425, 412, x_height)),
        "д": united(box(36, 0, 464, 50), box(36, tail, 89, 0), box(411, tail, 464, 0), box(358, 0, 411, x_height),
                    box(160, 425, 411, x_height), polygon((160, x_height), (213, x_height), (150, 50), (97, 50))),
        "ж": united(box(223, 0, 277, x_height), k_arms("k.sc", 148, 0.7, small_cap), mirrored(k_arms("k.sc", 148, 0.7, small_cap))),
        "з": shifted(resized(shifted(glyph("three"), 0, 10), 0.88, (490 - 50) / (653 - 50), 55, 50), 30, -9),
        "и": mirrored(at_x_height("n.sc")),
        "к": at_x_height("k.sc"),
        "м": at_x_height("m.sc"),
        "н": at_x_height("h.sc"),
        "п": united(box(80, 0, 133, x_height), box(367, 0, 420, x_height), box(80, 425, 420, x_height)),
        "т": at_x_height("t.sc"),
        "ф": united(box(223, -192, 277, ascender), bowl(40, -9, 460, 481, 50, 52)),
        "ц": united(box(70, 0, 123, x_height), box(360, 0, 413, x_height), box(70, 0, 466, 50), box(413, tail, 466, 0)),
        "ч": united(within(shifted(resized(glyph("u"), 1, 0.75, 53, 50), 0, 190), 0, 0, ADVANCE, x_height), box(372, 0, 425, x_height)),
        "ш": united(box(40, 0, 93, x_height), box(224, 0, 277, x_height), box(407, 0, 460, x_height), box(40, 0, 460, 50)),
        "щ": united(box(28, 0, 79, x_height), box(196, 0, 247, x_height), box(364, 0, 415, x_height), box(28, 0, 472, 50),
                    box(421, tail, 472, 0)),
        "ь": united(box(98, 0, 152, x_height), soft_sign("p.sc", 152, 290)),
        "э": united(mirrored(glyph("c")), box(170, 212, 362, 262)),  # c the other way, and e's bar
        "ю": united(box(50, 0, 103, x_height), box(103, 212, 200, 262), bowl(178, -9, 458, 481, 50, 52)),
        "я": mirrored(at_x_height("r.sc")),
        "є": united(glyph("c"), box(138, 212, 330, 262)),
    }
    shapes["й"] = united(shapes["и"], without(glyph("ubreve"), glyph("u")))  # ŭ's breve
    shapes["л"] = resized(shapes["Л"], 0.95, (x_height - 50) / (cap - 50), 55, 50)
    shapes["ы"] = united(shifted(resized(shapes["ь"], 0.85, 1, 54, 0), -60, 0), box(394, 0, 447, x_height))
    return shapes


def component(base, dx=0):
    reference = GlyphComponent()
    reference.glyphName, reference.x, reference.y, reference.flags = base, dx, 0, 0x4  # ROUND_XY_TO_GRID
    glyph = Glyph()
    glyph.numberOfContours, glyph.components = -1, [reference]
    return glyph


def cyrillic(source, regular, italic, matrix):
    """CYRILLIC_REGULAR into `regular` and CYRILLIC_ITALIC into `italic`: a
    look-alike as a reference to the style's own Latin letter (centred in the
    advance), every other letter drawn by cyrillic_shapes and, for Italic,
    put through the regular-to-italic transform."""
    shapes = cyrillic_shapes(source)
    a, b, c = matrix
    for font, letters, lookalikes in ((regular, CYRILLIC_REGULAR, LOOKALIKES), (italic, CYRILLIC_ITALIC, ITALIC_LOOKALIKES)):
        for letter in letters:
            name = f"uni{ord(letter):04X}"
            if letter in lookalikes:
                base = lookalikes[letter]
                glyph = component(base, round((ADVANCE - font["hmtx"][base][0]) / 2))
            elif font is regular:
                glyph = tt_glyph(shapes[letter])
            else:
                glyph = tt_glyph(mapped(shapes[letter], (a, 0, b, 1, c, 0)))
            add_glyph(font, name, ord(letter), glyph)


def rename(font, style):
    full = f"{FAMILY} {style}"
    postscript = f"{FAMILY}-{style}"
    upstream_copyright = font["name"].getDebugName(0).strip()
    upstream_version = font["name"].getDebugName(5)
    names = {
        0: f"{upstream_copyright} {COPYRIGHT}",
        1: FAMILY, 2: style, 3: f"{VERSION};explodi;{postscript}", 4: full,
        5: f"Version {VERSION}; from Lekton {upstream_version.replace('Version ', '')}",
        6: postscript,
    }
    table = font["name"]
    for record in list(table.names):
        if record.nameID in (16, 17, 18, 21, 22):
            table.removeNames(nameID=record.nameID)
    for platform, encoding, language in ((1, 0, 0), (3, 1, 0x409)):
        for name_id, text in names.items():
            table.setName(text, name_id, platform, encoding, language)
    font["head"].fontRevision = float(VERSION)
    font["head"].modified = RELEASED
    cmap = font.getBestCmap()
    font["OS/2"].usFirstCharIndex = min(cmap)
    font["OS/2"].usLastCharIndex = min(max(cmap), 0xFFFF)


def build():
    # Fixed timestamps, so a build of the same sources gives the same bytes;
    # Lekton's glyphs keep their stored bounds (fontTools would recompute
    # some), so they rasterize exactly as Lekton's do.
    regular = TTFont(UPSTREAM / "Lekton-Regular.ttf", recalcTimestamp=False, recalcBBoxes=False)
    italic = TTFont(UPSTREAM / "Lekton-Italic.ttf", recalcTimestamp=False, recalcBBoxes=False)
    source = TTFont(UPSTREAM / "Lekton-Regular.ttf")  # untouched outlines to transform

    for font in (regular, italic):
        low_quote(font, "quotesinglbase", 0x201A, "quoteright")
        low_quote(font, "quotedblbase", 0x201E, "quotedblright")

    a, b, c, error = italic_transform(source, italic)
    print(f"italic transform: x' = {a:.4f}·x + {b:.4f}·y + {c:.1f} (largest miss {error:.1f} units)")
    for name, codepoint in (("germandbls", 0x00DF), ("endash", 0x2013), ("emdash", 0x2014)):
        add_glyph(italic, name, codepoint, transformed(source, name, (a, b, c)))
    for name, codepoint, letter in (("ordfeminine", 0x00AA, "a"), ("ordmasculine", 0x00BA, "o")):
        ordinal(source, italic, name, codepoint, letter, (a, b, c))
    for name, codepoint, base, shares in ACCENTED:
        accented(source, italic, name, codepoint, base, shares, (a, b, c))
    cyrillic(source, regular, italic, (a, b, c))

    OUT.mkdir(exist_ok=True)
    built = []
    for font, style in ((regular, "Regular"), (italic, "Italic")):
        rename(font, style)
        font["maxp"].recalc(font)  # counts and the font box, from the stored bounds
        # Device metrics tables would no longer match the glyph count.
        for tag in ("hdmx", "LTSH", "VDMX"):
            if tag in font:
                del font[tag]
        ttf = OUT / f"{FAMILY}-{style}.ttf"
        font.save(ttf)
        font.flavor = "woff2"
        font.save(OUT / f"{FAMILY}-{style}.woff2")
        font.flavor = None
        built.append(ttf)
        print(f"wrote {ttf.relative_to(HERE)} and .woff2")
    return built


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--install", type=Path, help="also copy the TTFs into this folder")
    args = parser.parse_args()
    for ttf in build():
        if args.install:
            shutil.copy(ttf, args.install / ttf.name)
            print(f"installed {ttf.name} in {args.install}")
