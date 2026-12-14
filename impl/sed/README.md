# C3L in sed

`c3l.sed` reads one line, checks that it is a C3L serialization such as `267/350`, and prints the score
and its band, for example `267 Good`, or the word `ERR`. It uses only POSIX basic regular expressions:
no alternation, no intervals and no GNU extensions. The valid numerators, 1 to 350 without a leading
zero, are written as explicit ranges, grouped by band.

```sh
printf '267/350\n0/350\n' | sed -f impl/sed/c3l.sed
# 267 Good
# ERR
```

## Run the vectors

From the repository root:

```sh
sh impl/sed/test_c3l.sh impl/_vectors
```

The last line reads `c3l sed: replayed 1155 vectors, skipped 3, 0 failed`. The exit status is 1 on a
mismatch. The harness is a shell and awk wrapper that feeds the vector inputs to sed and compares what
sed prints. `scripts/test_impl_vintage.sh sed` runs it.

## Operations

| Operation | How | Vectors |
| --- | --- | --- |
| parse (accept or reject) | the line goes through `c3l.sed`; the first word of the output is the score or `ERR` | 421 of 424 |
| band | the line `W/350` goes through `c3l.sed`; the second word is the band | 350 |
| validate | the JSON text of the value with `/350` added is accepted | 21 |
| serialize | the JSON text with `/350` added is accepted, and the output is the score and `/350` | 363 |

## Not covered

- aggregate, from_scale and the four rounded variants. sed has no arithmetic, and a lookup table of 350
  rows for each variant would be data and not a regular expression. They are not approximated.
- Three parse vectors are skipped: the inputs `"267/350\n"`, `"\n1/350"` and `"1/350\r\n"`. sed reads
  line by line and never sees the line feed inside an input, so it cannot judge them. The last one
  contains a carriage return and a line feed; sed sees `1/350` followed by an empty line.
- Validate and serialize take the JSON text of a value and add `/350` in the wrapper. That is a
  rewrite of the input, not part of `c3l.sed`.
