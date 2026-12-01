#!/usr/bin/env python3
"""Build Lektion from the unmodified Lekton files in upstream/.

Lektion is Lekton (Accademia di Belle Arti di Urbino, SIL OFL 1.1) with the
glyphs German, Portuguese, Polish and Turkish need and Lekton lacks, drawn
from Lekton's own shapes:

  Regular  „ U+201E  ‚ U+201A
  Italic   „ U+201E  ‚ U+201A  ß U+00DF  – U+2013  — U+2014  ª U+00AA  º U+00BA
           Ą ą Ć ć Ę ę Ł ł Ń ń Ś ś Ź ź Ż ż (Polish)  Ğ ğ İ Ş ş (Turkish)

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

  python3 build.py                     fonts/Lektion-{Regular,Italic}.{ttf,woff2}
  python3 build.py --install DIR       also copies the TTFs into DIR
  python3 specimens/make.py           renders the specimens (needs Pillow)

Needs fontTools (and brotli for WOFF2): pip install fonttools brotli
"""

import argparse
import math
import shutil
from array import array
from copy import deepcopy
from itertools import accumulate
from pathlib import Path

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
VERSION = "1.200"
COPYRIGHT = "Copyright (c) 2026 explodi (Lektion), derived from Lekton by the Accademia di Belle Arti di Urbino."
ADVANCE = 500
# 2026-12-01 00:00 UTC, in seconds since 1904 (the 'head' table's epoch).
RELEASED = 3878928000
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


def thickened(points, ends, amount):
    """Each contour's points moved `amount` units outward from the ink, along
    the bisector of their neighbours' normals: TrueType draws ink to the right
    of a contour's direction, so the left is outward for outlines and counters
    alike."""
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
            reach = amount / max(bx * normals[0][0] + by * normals[0][1], 0.5)
            moved.append((x + bx * reach, y + by * reach))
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
