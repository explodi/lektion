# Lektion

> I was a typewriter face from Urbino,
> every letter the same width, every line the same breath.
> Then the stories went down to the sea in German,
> and asked me for a quote that opens at the bottom.
> So I sat down and took a *Lektion*.
> Then they went on in Portuguese, and counted: the 1ª page, the 2º book.
> So I took a second one.
> Then in Polish and Turkish, with hooks, strokes and a dotted capital I.
> A third.
> Then in Russian and Ukrainian, in letters I had never been shown.
> A fourth: a whole new alphabet, built from the old one.

![„Die Tiefe ruft – leise.“](specimens/deep-sea.png)

**Lektion** is [Lekton](http://lekton.info/), the monospaced typeface of the
Accademia di Belle Arti di Urbino, after a German lesson (*Lektion* is German
for "lesson"). It is Lekton, glyph for glyph, plus the few characters German
needs that Lekton never learned: „ and ‚ in both styles, and ß, – and — in
the italic. Version 1.100 adds the Portuguese and Spanish ordinals ª and º to
the italic, which only the regular had; version 1.200 adds the Polish
Ą ą Ć ć Ę ę Ł ł Ń ń Ś ś Ź ź Ż ż and the Turkish Ğ ğ İ Ş ş to the italic,
which again only the regular had; version 1.300 adds the Cyrillic letters
Russian and Ukrainian text needs, built from Lekton's own Latin.

> Lektion ist Lekton nach einer Deutschstunde: dieselbe Schrift, nur mit „ ‚ und kursivem ß – —.

![‚Großes Grauen, kleine Schrift.‘](specimens/journal.png)

![„Man liest nicht ungestraft bis zum Schluss.“](specimens/invocation.png)

![Lektion 1: Anführungszeichen](specimens/lesson.png)

![Lição 2: ordinais, em itálico](specimens/licao.png)

![Lekcja 3 – Ders 3: Zażółć gęślą jaźń.](specimens/lekcja.png)

![Урок 4: кириллица](specimens/urok.png)

## What was added, and how

Every glyph Lekton has is untouched, and every advance is still 500 units:
Lektion stays monospaced.

| Style | Added | Drawn from |
| --- | --- | --- |
| Regular, Italic | „ U+201E, ‚ U+201A | Lekton's own ” and ’, lowered until their tops meet the comma's top and centred on the comma, as references to the same outlines |
| Italic | ß U+00DF, – U+2013, — U+2014 | Lekton Regular's ß and dashes through the transform that turns Lekton Regular into Lekton Italic, x′ = 0.954·x + 0.156·y − 25.5, fitted by least squares on glyphs both styles draw with the same points (n, u, L, R, 1; the largest miss is 11.6 units of 1000) |
| Italic | ª U+00AA, º U+00BA (1.100) | Lekton Italic's own a and o, made small the way Lekton Regular makes its ª and º from its a and o: scaled to their height (0.6), each outline moved 6 units outward so the strokes keep the regular ordinals' weight, the bottom on theirs and the centre where the transform above puts theirs |
| Italic | Ą ą Ć ć Ę ę Ł ł Ń ń Ś ś Ź ź Ż ż, Ğ ğ İ Ş ş (1.200) | Lekton Italic's own letters with a mark: Lekton Regular's ogonek, stroke, breve and dot through the same transform, and Lekton Italic's own acute and cedilla (those of é and ç). Each mark sits where the transform puts Lekton Regular's, a mark below the baseline also following the italic letter's foot, and a capital's mark above raised as Lekton Italic raises Ö's dieresis. Where Lekton Regular draws ą, ę and ş's outlines anew around the mark, the capital's mark is used. Lekton Italic already had ı |
| Regular | А Б В Г Д Ж З И І Л М Н О П Р С Т У Ф Х Ц Ч Я, а б в г д е ж з и й к л м н о п р с т у ф х ц ч ш щ ы ь э ю я ё є і ї (1.300) | The Cyrillic letters Russian and Ukrainian text sets in Regular, and no others. The look-alikes (А В І М Н О Р С Т Х, а е о р с у х і ё ї) are references to Lekton's own Latin letters; every other letter is a union of Lekton's own outlines, stems, bars and bowls, overlaps removed: И and Я are N and R turned around, и я в к м н т the small capitals n r b k m h t set at the x-height, Ж and ж K's arms both ways from a middle stem, З and з the figure 3, Л and л J's stem and hook, У the y standing on the baseline, Ч and ч U and u raised onto a stem, Б and ь P's bowl upside down, й ŭ's breve, Д Ц д ц щ tails 150 units deep. A part scaled to fit has its outlines moved out so its stems and bars keep their weight |
| Italic | Б В Г Д П, а в г д е ж з и й к л м н о п р с т у ф х ч щ ы ю я і (1.300) | The Cyrillic letters Russian and Ukrainian text sets in Italic: the Regular's through the regular-to-italic transform, the look-alikes (В, а е о р с у х і) references to Lekton Italic's own Latin letters |

The family is named `Lektion` (PostScript `Lektion-Regular`,
`Lektion-Italic`), version 1.300; the copyright notice keeps Lekton's line and
adds Lektion's.

## Use

`fonts/` has both styles as TTF (apps and games) and WOFF2 (the web):

```css
@font-face { font-family: "Lektion"; src: url("Lektion-Regular.woff2") format("woff2"); }
@font-face { font-family: "Lektion"; font-style: italic; src: url("Lektion-Italic.woff2") format("woff2"); }
```

To build them again from the unmodified Lekton files in `upstream/`:

```sh
pip install fonttools skia-pathops brotli pillow
python3 build.py              # fonts/Lektion-{Regular,Italic}.{ttf,woff2}
python3 specimens/make.py     # the pictures above
```

`build.py --install DIR` also copies the TTFs into a project. `specimen.png` is the seven pictures in one.

Lektion lives at [github.com/explodi/lektion](https://github.com/explodi/lektion).

## Credits

Lekton was designed at the Accademia di Belle Arti di Urbino (ISIA Urbino) by
Paolo Mazzetti, Luciano Perondi, Raffaele Flato, Elena Papassissa, Emilio
Macchia, Michela Povoleri, Tobias Seemiller, Riccardo Lorusso, Sabrina
Campagna, Elisa Ansuini, Mariangela Di Pinto, Antonio Cavedoni, Marco
Comastri, Luna Castroni, Stefano Faoro, Daniele Capo and Jan Henrik Arnold.
Copyright (c) 2008, 2009, 2010, Accademia di Belle Arti di Urbino.

Lektion's additions: Copyright (c) 2026 explodi. Made for the German, then
the French and Brazilian Portuguese, then the Polish and Turkish, and then
the Russian and Ukrainian translations of a game whose every card is set in
Lekton.

## License

The SIL Open Font License 1.1 (`OFL.txt`), as Lekton's. Lekton has no
Reserved Font Name; Lektion has none either.

---

*For years Lekton could close a German quotation. It just never knew where to
open one. „Endlich“, it says now, from down at the baseline.*
