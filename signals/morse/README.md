# International Morse code

Source: ITU-R Recommendation M.1677-1, International Morse code. The digits 0 to 9 are five elements
(`-----`, `.----`, `..---`, `...--`, `....-`, `.....`, `-....`, `--...`, `---..`, `----.`) and the slash (the
fraction bar) is `-..-.`.

Text: the characters of the serialization and its check digit, each as dots and dashes, with one space
between characters: 267/350 is `..--- -.... --... -..-. ...-- ..... ----- ...--`.

Timing units: one character per unit, `1` tone and `0` silence. A dot is one unit of tone, a dash three, one
unit of silence between elements, three between characters (the standard 1:3:7 proportions; the word gap
of seven is not used because the message is one word). `example/267.units.txt`.

Audio (`267.wav`, built in CI, not committed): mono, 16-bit, 8000 Hz, a 600 Hz sine, one unit is 15 ms, each
element has 2 ms raised-cosine edges, seven units of silence before and after.

Decoders: `decode_text`, `decode_units`, and `decode_wav` using the standard `wave` module. The WAV decoder
takes the sum of absolute sample values in 2 ms blocks as the envelope, thresholds it at half its peak, measures
the tone and silence runs, takes the shortest tone as one unit, calls a tone under two units a dot and a silence
under two units an element gap, a silence from two to five units a character gap, and rejects anything longer.
Result: 350 of 350 scores round-trip through the text, the units and the WAV (`python -m signals.morse verify`).
