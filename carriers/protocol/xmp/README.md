# XMP metadata for images and documents

Nothing here is registered with Adobe or anyone else. The namespace URI is an identifier under the project's own site.

## Rule

- Namespace `https://wptk.github.io/C3L/ns/xmp/1.0/`, prefix `c3l`.
- `c3l:Score`: an integer from 1 to 350 (XMP Integer).
- `c3l:Band`: the band name (XMP Text), one of `Poor`, `Fair`, `Average`, `Good`, `Excellent`, and the band of `c3l:Score`.
- `c3l:Score` is the source of truth. A reader that finds `c3l:Band` disagreeing with it uses the score.

### Mapping to the standard `xmp:Rating`

`xmp:Rating` is a real number from 0 to 5 in XMP, where 0 means unrated and -1 means rejected. A writer that also
wants ordinary photo and document tools to show a rating writes it by the half-star rule of the C3L specification,
with a floor of 0.5:

```
xmp:Rating = max(0.5, half_stars(score))     written with one decimal, for example 4.0 or 0.5
half_stars(score) = round_half_up(2 * 5 * score / 350) / 2
```

This is the half-star rule (not the integer rule), so 267 gives `4.0`, 332 gives `4.5` and 333 gives `5.0`. The floor keeps
every valid score (1 to 17 would round to 0) from being written as 0, which tools read as unrated. The mapping is
one-way: `xmp:Rating` cannot be turned back into a score, so a reader prefers `c3l:Score` when both are present.

## Files

- `c3l.config` is an ExifTool configuration that defines the two tags.
- `check.py OUT_DIR` generates a PNG and a PDF per sample score (1, 17, 18, 52, 53, 70, 71, 267, 332, 333, 350), writes
  `XMP-c3l:Score`, `XMP-c3l:Band` and `XMP-xmp:Rating` with
  `exiftool -config c3l.config`, and reads them back with `exiftool -j -n`. The files for score 267 are left in
  `OUT_DIR/carriers/` so they can be inspected. They are generated, not committed.
