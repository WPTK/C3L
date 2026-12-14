# Barcodes

The data is exactly the serialization, for example `267/350`, with no check digit, because each symbology
detects errors itself. Source of the symbologies: ISO/IEC 15417 (Code 128), ISO/IEC 15438 (PDF417),
ISO/IEC 16022 (Data Matrix), ISO/IEC 24778 (Aztec Code). QR is not here.

Encoder: `zint` (apt package `zint`), `zint -b <symbology> --scale=4 -w 10 --vwhitesp=10 -o out.png -d "267/350"` with
symbology 20 for Code 128, 55 for PDF417, 71 for Data Matrix and 92 for Aztec Code. The PNGs are built in CI and
are not committed.

Decoders, each independent of the encoder:

- Code 128: `zbarimg --raw` (apt package `zbar-tools`) and zxing-cpp.
- PDF417, Data Matrix, Aztec: zxing-cpp (`pip install zxing-cpp pillow`), which must report exactly one barcode of
  the right format.
- Data Matrix: also `dmtxread` (apt package `dmtx-utils`).

The decoded text goes through `c3l.parse`. `python -m signals.barcode verify` makes and reads all four symbologies
for all 350 scores, so it needs those tools and is run by `scripts/build_signals.sh` and the workflow, not by
the pytest suite. See the pull request for the result of the CI run.
