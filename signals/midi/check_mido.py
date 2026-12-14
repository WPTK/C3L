"""Cross-check the stdlib MIDI encoder and decoder against mido (pip install mido).

python -m signals.midi.check_mido
"""

import io

import mido

from signals.common import SCORES
from signals.midi import decode, midi_file, pitches


def main() -> None:
    for score in SCORES:
        data = midi_file(score)
        mid = mido.MidiFile(file=io.BytesIO(data))
        assert mid.type == 0 and mid.ticks_per_beat == 480 and len(mid.tracks) == 1, score
        got = [m.note for m in mid.tracks[0] if m.type == "note_on"]
        assert got == pitches(score), (score, got)
        offs = [m.note for m in mid.tracks[0] if m.type == "note_off"]
        assert offs == got, score
        assert decode(data) == score, score
    print(f"midi: mido agrees with the stdlib codec on {len(SCORES)}/{len(SCORES)} scores")


if __name__ == "__main__":
    main()
