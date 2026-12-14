"""Write and read back the C3L audio tags with mutagen (pip install mutagen) on silent files.

Usage: check.py OUT_DIR. The silent files are made with ffmpeg. The tagged files go to OUT_DIR/carriers/.
"""

import shutil
import subprocess
import sys
from pathlib import Path

from mutagen.flac import FLAC
from mutagen.id3 import ID3, TXXX
from mutagen.mp3 import MP3
from mutagen.oggvorbis import OggVorbis

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent.parent.parent / "src"))

import c3l  # noqa: E402

SAMPLES = [1, 70, 71, 267, 350]


def silent(path):
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "anullsrc=r=16000:cl=mono", "-t", "0.5", str(path)],
        check=True,
    )


def main(out_dir):
    out = Path(out_dir) / "carriers"
    out.mkdir(parents=True, exist_ok=True)
    failures = 0
    for score in SAMPLES:
        text = c3l.serialize(score)

        mp3 = out / f"audio-{score}.mp3"
        silent(mp3)
        tags = MP3(mp3).tags or ID3()
        tags.add(TXXX(encoding=3, desc="C3L", text=[text]))
        tags.save(mp3, v2_version=4)
        read = MP3(mp3).tags.getall("TXXX:C3L")
        if len(read) != 1 or list(read[0].text) != [text]:
            print(f"FAIL id3 {score}: {read}")
            failures += 1
        elif c3l.parse(str(read[0].text[0])) != score:
            failures += 1

        for ext, cls in (("flac", FLAC), ("ogg", OggVorbis)):
            path = out / f"audio-{score}.{ext}"
            silent(path)
            audio = cls(path)
            audio["C3L"] = [text]
            audio.save()
            back = cls(path)
            if back.get("C3L") != [text] or back.get("c3l") != [text]:  # Vorbis comment names ignore case
                print(f"FAIL {ext} {score}: {back.get('C3L')}")
                failures += 1
        if score != 267:
            for ext in ("mp3", "flac", "ogg"):
                (out / f"audio-{score}.{ext}").unlink()
    print(f"audio: {len(SAMPLES)} scores x 3 formats, {failures} failures")
    return 1 if failures else 0


if __name__ == "__main__":
    if shutil.which("ffmpeg") is None:
        sys.exit("ffmpeg is not installed")
    sys.exit(main(sys.argv[1]))
