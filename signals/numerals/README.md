# Other numeral systems

Each system writes the numerator, the ASCII slash U+002F, then 350, all in its own numerals. The code points
come from the Unicode Standard blocks named below. Every reader is strict: it decodes the numeral and accepts it
only if re-encoding the value gives the same characters. `example/267.<system>.txt` holds the text and
`example/267.<system>.codepoints.txt` lists its code points. Result: 350 of 350 scores round-trip in each of
the six systems (`python -m signals.numerals verify`).

| System | Block | Rule | Code points used |
| --- | --- | --- | --- |
| Babylonian | Cuneiform (U+12000), Cuneiform Numbers and Punctuation (U+12400) | Base 60, most significant place first, places separated by a space. A place is 1 to 59: tens signs, then the units sign. A zero place is the placeholder. | ten U+1230B; one U+12079; two is U+12079 twice; three to nine U+12408 to U+1240E; zero placeholder U+12472 (Unicode has no Babylonian zero, so this punctuation sign stands in) |
| Egyptian hieroglyphs | Egyptian Hieroglyphs (U+13000) | Additive decimal, hundreds then tens then units, each sign repeated. | 100 V001 U+13362; 10 V020 U+13386; 1 Z001 U+133E4 |
| Mayan | Mayan Numerals (U+1D2E0) | Base 20, one code point per place, most significant first, no leading zero. | zero U+1D2E0 to nineteen U+1D2F3 |
| Counting rods | Counting Rod Numerals (U+1D360) | Decimal. The units place and every second place after it use the unit digit signs, the tens place and every second place after it use the tens digit signs. An empty place is the ideographic zero. | unit digits one to nine U+1D360 to U+1D368; tens digits one to nine U+1D369 to U+1D371; zero U+3007 |
| Greek (Ionic) | Greek and Coptic (U+0370) | Alphabetic, letters in descending value, then the numeral sign. | 1 to 9 alpha U+03B1, beta U+03B2, gamma U+03B3, delta U+03B4, epsilon U+03B5, stigma U+03DB, zeta U+03B6, eta U+03B7, theta U+03B8; 10 to 90 iota U+03B9, kappa U+03BA, lambda U+03BB, mu U+03BC, nu U+03BD, xi U+03BE, omicron U+03BF, pi U+03C0, koppa U+03D9; 100 to 900 rho U+03C1, sigma U+03C3, tau U+03C4, upsilon U+03C5, phi U+03C6, chi U+03C7, psi U+03C8, omega U+03C9, sampi U+03E1; numeral sign U+0374 |
| Suzhou | CJK Symbols and Punctuation (U+3000), CJK Unified Ideographs | Decimal, positional. A 1, 2 or 3 directly after a vertical 1, 2 or 3 is written in its horizontal form. | one to nine U+3021 to U+3029 (Unicode calls them Hangzhou numerals); zero U+3007; horizontal one U+4E00, two U+4E8C, three U+4E09 |

Decoders: the six `*_decode` functions in `signals/numerals/__init__.py`, each followed by `c3l.parse`.
The Babylonian numeral for 267 is `4*60+27` (four, twenty-seven). Scores that are multiples of 60 need the
zero placeholder only in the units place, for example 120 is two then the placeholder.
