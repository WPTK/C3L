# QR codes

The convention: a QR code carries the serialization as its text payload, exactly `N/350`,
and nothing else. No URI scheme, no spaces, no trailing newline. Every payload uses only
digits and the slash, which are in the QR alphanumeric set, so the codes are small.

- `generate.py`: writes `payloads.txt` (`1/350`, `267/350`, `350/350`); `--png DIR` also
  runs `qrencode` to write the images.
- `check.py`: encodes with `qrencode -l M` and decodes with `zbarimg --raw`. The decoded text
  must equal the serialization and parse back to the score.

Run: `python media/qr/check.py` (the three examples) or `--all` (all 350).

This proves one encoder and one decoder agree. It does not prove every scanner app delivers
the text unchanged.
