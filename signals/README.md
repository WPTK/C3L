# C3L in signalling and notation systems

The serialization `N/350` (a score from 1 to 350, written as ASCII digits, a slash and 350) written in older and
unusual signalling systems, by WPTK. One folder per system. Everything is standard-library Python 3.11 or later;
the encoders take the serialization from the reference implementation in `src/c3l`.

| Folder | System | Decoder in CI |
| --- | --- | --- |
| `roman/` | Roman numerals over CCCL | own strict parser |
| `numerals/` | Babylonian, Egyptian, Mayan, counting rod, Greek, Suzhou numerals | own strict parsers |
| `braille/` | Unified English Braille, text and SVG | own code, from the SVG dot coordinates |
| `morse/` | International Morse code, text, timing units, WAV | own code, envelope detection on the WAV samples |
| `dtmf/` | DTMF tones, WAV | own Goertzel decoder and `multimon-ng` |
| `punchcard/` | IBM 80-column card, Hollerith code | own code, from the hole map and the SVG holes |
| `papertape/` | Five-level ITA2 paper tape | own code, from the hole map and the SVG holes |
| `barcode/` | Code 128, PDF417, Data Matrix, Aztec | `zbarimg`, `zxing-cpp`, `dmtxread` |
| `semaphore/` | Flag semaphore, ICS numeral pennants | own code, from the position lists |
| `sevensegment/` | Seven-segment display, 5x7 dot matrix | own code, from the bits, dots and SVG |
| `midi/` | Standard MIDI File | own code, cross-checked with `mido` |
| `tapcode/` | Tap code, text and WAV clicks | own code, from the taps and the WAV samples |

## The check digit

The Roman, numeral and barcode encodings carry exactly the serialization. Every other encoding is a physical
or audible signal that can be damaged in one place, so it carries one extra character after the serialization:
the sum of the decimal digits of `N/350`, modulo 10, as a digit written the same way as the other digits. For
267 that is 2+6+7+3+5+0 = 23, so the check digit is 3 and the signal is `267/3503`. A decoder strips the last
character, parses the rest with the strict C3L parser, and checks the digit. One changed hole, dot, tone,
segment or click either breaks the parse or changes the digit sum, so a decoder rejects it instead of returning
another score. `tests/test_signals.py` changes every hole, dot, segment, click and byte of the examples one at
a time and checks that each change is rejected. The Morse and tap code timing readers accept a little timing
drift, so a unit flipped in the timing text can still decode, but only to the same score.

## Files

Each folder has a `README.md` with the exact encoding rule and its source, a Python package that holds the
encoder and the decoder (`python -m signals.<folder> verify` round-trips all 350 scores), and `example/` with the
text artifacts for 267, which a test compares byte for byte with the encoder. Binary outputs (WAV, MIDI, PNG)
are not committed; `scripts/build_signals.sh OUT_DIR` regenerates every output, runs every round trip, and
writes `OUT_DIR/signals/index.html`. The `Signals` workflow runs it with the independent decoders installed.

Drawings are black, white and grey line drawings with a generic sans-serif for labels. MIT license.
