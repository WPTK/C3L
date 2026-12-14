# C3L in J

This folder is `impl/j/` and not `impl/apl/`. GNU APL is not in the Ubuntu 24.04 package archive that
`ubuntu-latest` uses (`apt-cache policy apl gnu-apl` finds nothing), and building it from source was not
done. The one APL-family package in that archive, A+ (`aplus-fsf`), reads its own single-byte APL font
encoding and not ASCII or UTF-8 source. J is the nearest array language with plain ASCII source and an
official Linux release, which CI downloads.

`c3l.ijs` defines the verbs. `test_c3l.ijs` replays the flat vectors in `impl/_vectors/`.

## Run

From the repository root, with J's `jconsole` on the path (not the Java tool of the same name):

```sh
jconsole impl/j/test_c3l.ijs
```

The vector directory is `impl/_vectors`, or the value of the environment variable `C3L_VECTORS`. The last
line reads `c3l j: replayed 3339 vectors, 0 failed`, and the exit status is 1 if any vector failed and 2 if
a vector file cannot be read. `scripts/test_impl_vintage.sh j` downloads J 9.4 into a temporary directory
unless the environment variable `JCONSOLE` names a J console.

## Verbs

| Verb | Operation |
| --- | --- |
| `validate`, `jscore` | validate: `jscore` gives the score of the JSON text of a value, or 0 |
| `band` | band, from a score |
| `parse` | parse, over the input as hexadecimal bytes |
| `serialize` | serialize, over the JSON text of a score |
| `aggregate` | aggregate, over a comma-separated list of JSON values |
| `from_scale` | dyad, value on the left and maximum on the right, both decimal strings |
| `half_stars`, `quarter_stars`, `ten_point`, `hundred_point` | the four rounded variants |

Verbs take and return text, except `band` and the rounded verbs, which take a score as a number. A rejected
input gives `ERR`. Rounding uses extended integers and rationals (`x:`): round half up of `a/b` is
`<. 1r2 + a % b`, exact for any size. `from_scale` has no range limit.

## Not covered

`to_scale` is not implemented in this folder, because it is not part of the set the flat vectors carry.
