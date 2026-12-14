# Audio metadata

Nothing here is registered with any registry or standards body.

## Rule

The value is always the C3L string `N/350` (no spaces, no leading zero, 1 to 350).

| Format | Where | Example |
| --- | --- | --- |
| ID3v2 (MP3 and others) | a user-defined text frame `TXXX` with description `C3L` | `TXXX:C3L` = `267/350` |
| Vorbis comment (Ogg Vorbis, FLAC, Opus) | the field `C3L` (field names are case-insensitive) | `C3L=267/350` |

One `TXXX:C3L` frame or one `C3L` field per file. A reader that finds more than one, or an invalid value, ignores them.
For ID3v2.4 the frame is written with UTF-8 encoding; the value is ASCII, so any encoding works.

`check.py OUT_DIR` makes silent files with `ffmpeg` (MP3, FLAC, Ogg Vorbis), writes the tag with `mutagen`, reopens each
file, reads the tag back, and parses the value with the C3L string rules, for scores 1, 70, 71, 267 and 350. The files
for score 267 are left in `OUT_DIR/carriers/`. They are generated, not committed.
