# Lektion

> I was a typewriter face from Urbino,
> every letter the same width, every line the same breath.
> Then the stories went down to the sea in German,
> and asked me for a quote that opens at the bottom.
> So I sat down and took a *Lektion*.
> Then they went on in Portuguese, and counted: the 1ª page, the 2º book.
> So I took a second one.

![„Die Tiefe ruft – leise.“](specimens/deep-sea.png)

**Lektion** is [Lekton](http://lekton.info/), the monospaced typeface of the
Accademia di Belle Arti di Urbino, after a German lesson (*Lektion* is German
for "lesson"). It is Lekton, glyph for glyph, plus the few characters German
needs that Lekton never learned: „ and ‚ in both styles, and ß, – and — in
the italic. Version 1.100 adds the Portuguese and Spanish ordinals ª and º to
the italic, which only the regular had.

> Lektion ist Lekton nach einer Deutschstunde: dieselbe Schrift, nur mit „ ‚ und kursivem ß – —.

![‚Großes Grauen, kleine Schrift.‘](specimens/journal.png)

![„Man liest nicht ungestraft bis zum Schluss.“](specimens/invocation.png)

![Lektion 1: Anführungszeichen](specimens/lesson.png)

![Lição 2: ordinais, em itálico](specimens/licao.png)

## What was added, and how

Every glyph Lekton has is untouched, and every advance is still 500 units:
Lektion stays monospaced.

| Style | Added | Drawn from |
| --- | --- | --- |
| Regular, Italic | „ U+201E, ‚ U+201A | Lekton's own ” and ’, lowered until their tops meet the comma's top and centred on the comma, as references to the same outlines |
| Italic | ß U+00DF, – U+2013, — U+2014 | Lekton Regular's ß and dashes through the transform that turns Lekton Regular into Lekton Italic, x′ = 0.954·x + 0.156·y − 25.5, fitted by least squares on glyphs both styles draw with the same points (n, u, L, R, 1; the largest miss is 11.6 units of 1000) |
| Italic | ª U+00AA, º U+00BA (1.100) | Lekton Italic's own a and o, made small the way Lekton Regular makes its ª and º from its a and o: scaled to their height (0.6), each outline moved 6 units outward so the strokes keep the regular ordinals' weight, the bottom on theirs and the centre where the transform above puts theirs |

The family is named `Lektion` (PostScript `Lektion-Regular`,
`Lektion-Italic`), version 1.100; the copyright notice keeps Lekton's line and
adds Lektion's.

## Use

`fonts/` has both styles as TTF (apps and games) and WOFF2 (the web):

```css
@font-face { font-family: "Lektion"; src: url("Lektion-Regular.woff2") format("woff2"); }
@font-face { font-family: "Lektion"; font-style: italic; src: url("Lektion-Italic.woff2") format("woff2"); }
```

To build them again from the unmodified Lekton files in `upstream/`:

```sh
pip install fonttools brotli pillow
python3 build.py              # fonts/Lektion-{Regular,Italic}.{ttf,woff2}
python3 specimens/make.py     # the pictures above
```

`build.py --install DIR` also copies the TTFs into a project. `specimen.png` is the five pictures in one.

Lektion lives at [github.com/explodi/lektion](https://github.com/explodi/lektion).

## Credits

Lekton was designed at the Accademia di Belle Arti di Urbino (ISIA Urbino) by
Paolo Mazzetti, Luciano Perondi, Raffaele Flato, Elena Papassissa, Emilio
Macchia, Michela Povoleri, Tobias Seemiller, Riccardo Lorusso, Sabrina
Campagna, Elisa Ansuini, Mariangela Di Pinto, Antonio Cavedoni, Marco
Comastri, Luna Castroni, Stefano Faoro, Daniele Capo and Jan Henrik Arnold.
Copyright (c) 2008, 2009, 2010, Accademia di Belle Arti di Urbino.

Lektion's additions: Copyright (c) 2026 explodi. Made for the German, and
then the French and Brazilian Portuguese, translations of a game whose every
card is set in Lekton.

## License

The SIL Open Font License 1.1 (`OFL.txt`), as Lekton's. Lekton has no
Reserved Font Name; Lektion has none either.

---

*For years Lekton could close a German quotation. It just never knew where to
open one. „Endlich“, it says now, from down at the baseline.*
