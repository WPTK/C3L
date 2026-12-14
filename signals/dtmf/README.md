# DTMF telephone tones

Source: ITU-T Recommendation Q.23, technical features of push-button telephone sets. A key is the sum of one
row tone and one column tone.

| | 1209 Hz | 1336 Hz | 1477 Hz | 1633 Hz |
| --- | --- | --- | --- | --- |
| 697 Hz | 1 | 2 | 3 | A |
| 770 Hz | 4 | 5 | 6 | B |
| 852 Hz | 7 | 8 | 9 | C |
| 941 Hz | * | 0 | # | D |

Rule: the keys are the digits of the serialization and its check digit, with the slash sent as `*`:
267/350 is `267*3503` (`example/267.txt`). Each key is 50 ms of the two sine tones at 0.4 of full scale each,
followed by 50 ms of silence, with 100 ms of silence before and after. `267.wav` is mono, 16-bit, 8000 Hz.
`267.22050.raw` is the same signal at 22050 Hz as raw little-endian 16-bit samples, the input multimon-ng expects.
Neither is committed; the build creates them.

Decoders:

- `signals.dtmf.decode_wav`, standard library only. It finds tone bursts from a 5 ms envelope, requires each
  to last 40 to 60 ms, runs the Goertzel algorithm for the eight frequencies on the middle three fifths of the
  burst, and rejects a burst unless exactly one row and one column tone stand at least 20 times above the other
  six and within a factor of 6 of each other.
- `multimon-ng -t raw -a DTMF` (apt package `multimon-ng`), run by `scripts/build_signals.sh` on twelve scores
  across the bands and the edges: 1, 70, 71, 140, 141, 210, 211, 267, 280, 281, 349, 350.

Result: 350 of 350 scores round-trip through the Goertzel decoder (`python -m signals.dtmf verify`).
