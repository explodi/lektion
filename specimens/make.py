#!/usr/bin/env python3
"""Render Lektion's specimens from the built fonts (../fonts): python3 specimens/make.py"""

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
FONTS = HERE.parent / "fonts"
W, H = 1600, 520


def font(style, size):
    return ImageFont.truetype(str(FONTS / f"Lektion-{style}.ttf"), size)


def gradient(top, bottom):
    image = Image.new("RGB", (W, H))
    draw = ImageDraw.Draw(image)
    for y in range(H):
        t = y / (H - 1)
        draw.line([(0, y), (W, y)], fill=tuple(round(a + (b - a) * t) for a, b in zip(top, bottom)))
    return image


def waves(image, colour, base, count, amplitude, alpha):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    for i in range(count):
        y0 = base + i * 18
        points = [(x, y0 + amplitude * math.sin(x / (90 + i * 13) + i * 1.7)) for x in range(0, W + 8, 8)]
        draw.line(points, fill=colour + (max(0, alpha - i * 12),), width=2)
    image.paste(layer, (0, 0), layer)


def centred(draw, y, text, typeface, fill):
    width = draw.textlength(text, font=typeface)
    draw.text(((W - width) / 2, y), text, font=typeface, fill=fill)


def glow(image, y, text, typeface, fill, radius=10):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    centred(ImageDraw.Draw(layer), y, text, typeface, fill + (150,))
    image.paste(layer.filter(ImageFilter.GaussianBlur(radius)), (0, 0), layer.filter(ImageFilter.GaussianBlur(radius)))


def caption(draw, text, fill):
    draw.text((56, H - 48), text, font=font("Regular", 20), fill=fill)


def deep_sea():
    image = gradient((6, 22, 38), (1, 5, 10))
    waves(image, (40, 120, 140), 70, 6, 10, 70)
    teal = (120, 230, 215)
    bubbles = ImageDraw.Draw(image)
    # Two thin columns of rising bubbles, clear of the words.
    for column, x0 in ((0, 120), (1, W - 150)):
        for i in range(9):
            y = H - 96 - i * 40 - (i * i * 3) % 17
            x = x0 + 14 * math.sin(i * 1.3 + column)
            r = 2 + (i * 5 + column * 3) % 4
            bubbles.ellipse((x - r, y - r, x + r, y + r), outline=(36, 96, 112), width=1)
    glow(image, 210, "„Die Tiefe ruft – leise.“", font("Regular", 96), (60, 200, 190))
    draw = ImageDraw.Draw(image)
    centred(draw, 210, "„Die Tiefe ruft – leise.“", font("Regular", 96), teal)
    centred(draw, 350, "‚Antworte nicht‘, steht am Rand.", font("Regular", 44), (70, 150, 150))
    caption(draw, "Lektion Regular  ·  „ ‚ ‘ “ –", (50, 100, 110))
    return image


def journal():
    image = gradient((242, 233, 212), (226, 213, 184))
    draw = ImageDraw.Draw(image)
    rules = list(range(96, H - 40, 56))
    for y in rules:
        draw.line([(56, y), (W - 56, y)], fill=(208, 195, 168), width=1)
    draw.line([(150, 30), (150, H - 70)], fill=(204, 128, 116), width=2)
    # A ring left by a cup, faint and soft.
    ring = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(ring).ellipse((W - 360, 250, W - 170, 440), outline=(150, 105, 70, 90), width=7)
    ring = ring.filter(ImageFilter.GaussianBlur(2))
    image.paste(ring, (0, 0), ring)
    draw = ImageDraw.Draw(image)
    ink = (52, 38, 30)
    lines = [
        (rules[0], 30, "14. März – Ebbe. Die Glocke unter dem Wasser schlug dreizehn."),
        (rules[2], 60, "‚Großes Grauen, kleine Schrift.‘"),
        (rules[4], 30, "„Bloß ein Traum“, schrieb ich. Draußen grüßte das Meer."),
        (rules[5], 30, "Den Rest weiß nur die Fußnote."),
    ]
    for baseline, size, text in lines:
        draw.text((172, baseline - 6), text, font=font("Italic", size), fill=ink, anchor="ls")
    caption(draw, "Lektion Italic  ·  ß „ ‚ ‘ “ –", (140, 110, 80))
    return image


def invocation():
    image = gradient((14, 16, 16), (24, 27, 27))
    draw = ImageDraw.Draw(image)
    mint, deep = (20, 221, 129), (10, 132, 76)
    for r in range(120, 900, 60):
        draw.ellipse((W / 2 - r, H * 1.45 - r, W / 2 + r, H * 1.45 + r), outline=(18, 44, 34), width=1)
    glow(image, 120, "„Man liest nicht ungestraft", font("Italic", 70), deep, 14)
    glow(image, 210, "bis zum Schluss.“", font("Italic", 70), deep, 14)
    draw = ImageDraw.Draw(image)
    centred(draw, 120, "„Man liest nicht ungestraft", font("Italic", 70), mint)
    centred(draw, 210, "bis zum Schluss.“", font("Italic", 70), mint)
    centred(draw, 370, "Fußnote: ‚Nicht laut vorlesen.‘ – Zu spät.", font("Regular", 36), deep)
    caption(draw, "Lektion Italic & Regular  ·  „ ‚ ‘ “ ß –", (40, 90, 66))
    return image


def lesson():
    image = gradient((12, 14, 22), (20, 18, 30))
    draw = ImageDraw.Draw(image)
    chalk = (226, 226, 214)
    draw.text((80, 56), "Lektion 1: Anführungszeichen", font=font("Regular", 40), fill=(150, 150, 140))
    draw.text((80, 140), "Lekton:   \"Wo fängt das an?\"", font=font("Regular", 56), fill=(120, 120, 112))
    draw.text((80, 230), "Lektion:  „Unten. Und es endet oben.“", font=font("Regular", 56), fill=chalk)
    draw.text((80, 340), "Kursiv, mit Eszett: „Gruß aus der Tiefe – bis bald.“", font=font("Italic", 40), fill=(190, 200, 180))
    caption(draw, "Lektion: a Lekton that took a German lesson", (90, 90, 100))
    return image


def licao():
    image = gradient((10, 20, 30), (4, 8, 14))
    draw = ImageDraw.Draw(image)
    brass, faded = (222, 196, 140), (130, 116, 90)
    draw.text((80, 56), "Lição 2: ordinais, em itálico", font=font("Italic", 40), fill=faded)
    draw.text((80, 150), "A 1ª página, o 2º livro,", font=font("Italic", 72), fill=brass)
    draw.text((80, 250), "a 16ª invocação.", font=font("Italic", 72), fill=brass)
    draw.text((80, 370), "Rua da Aurora, nº 7 – no 1º andar, a porta não abre.", font=font("Regular", 36), fill=faded)
    caption(draw, "Lektion Italic & Regular  ·  ª º", (90, 84, 70))
    return image


def lekcja():
    image = gradient((18, 12, 24), (6, 4, 10))
    draw = ImageDraw.Draw(image)
    amber, faded = (232, 176, 120), (136, 104, 92)
    draw.text((80, 56), "Lekcja 3 – Ders 3: kreski, ogonki, çengeller", font=font("Italic", 40), fill=faded)
    draw.text((80, 140), "Zażółć gęślą jaźń.", font=font("Italic", 80), fill=amber)
    draw.text((80, 250), "Pijamalı hasta yağız şoföre çabucak güvendi.", font=font("Italic", 44), fill=amber)
    draw.text((80, 340), "ĄĆĘŁŃŚŹŻ  ĞİŞ  ąćęłńśźż  ğış", font=font("Italic", 44), fill=(200, 150, 110))
    caption(draw, "Lektion Italic  ·  Ą Ć Ę Ł Ń Ś Ź Ż Ğ İ Ş", (96, 76, 80))
    return image


def urok():
    image = gradient((8, 18, 16), (2, 6, 6))
    draw = ImageDraw.Draw(image)
    mint, faded = (150, 226, 190), (82, 132, 112)
    draw.text((80, 56), "Урок 4 – Урок 4: кириллица, кирилиця", font=font("Regular", 40), fill=faded)
    draw.text((80, 140), "Глубины зовут.", font=font("Regular", 80), fill=mint)
    draw.text((80, 250), "Безодня кличе – тихо.", font=font("Regular", 56), fill=mint)
    draw.text((80, 340), "Прийди з моря, Q'Tul.", font=font("Italic", 44), fill=(120, 200, 170))
    caption(draw, "Lektion Regular & Italic  ·  Б Д Ж З И Л Ф Ц Ч Я  б д ж з и л ф ц ч ш щ ы ь э ю я є ї", (60, 100, 86))
    return image


def main():
    images = []
    for name, make in (("deep-sea", deep_sea), ("journal", journal), ("invocation", invocation), ("lesson", lesson), ("licao", licao), ("lekcja", lekcja), ("urok", urok)):
        image = make()
        image.save(HERE / f"{name}.png", optimize=True)
        images.append(image)
        print(f"wrote specimens/{name}.png")
    # All of them, one above the other: the release's specimen.png.
    sheet = Image.new("RGB", (W, H * len(images)))
    for i, image in enumerate(images):
        sheet.paste(image, (0, i * H))
    sheet.save(HERE.parent / "specimen.png", optimize=True)
    print("wrote specimen.png")


if __name__ == "__main__":
    main()
