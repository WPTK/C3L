#!/bin/sh
# Replay the flat C3L vectors through impl/sed/c3l.sed.
#   sh impl/sed/test_c3l.sh [vector-directory]
# Prints the number of vectors replayed, skipped and failed. Exit status 1 on a mismatch.
#
# The operations sed can express are replayed:
#   validate   the JSON text of a value, with /350 added, must not give ERR
#   band       the band of "W/350"
#   parse      the decoded input must give the score, or ERR
#   serialize  the JSON text with /350 added gives the serialization, or ERR
# A parse vector whose input contains a line feed is skipped and counted: sed
# reads one line at a time and cannot see the line feed inside an input.

LC_ALL=C
export LC_ALL

here=$(cd "$(dirname "$0")" && pwd)
dir=${1:-impl/_vectors}
script="$here/c3l.sed"
work=$(mktemp -d) || exit 2
trap 'rm -rf "$work"' EXIT

total=0
failed=0
skipped=0

# compare NAME GOT WANT: both files have one line per case.
compare() {
    n=$(wc -l < "$3" | tr -d ' ')
    if [ "$(wc -l < "$2" | tr -d ' ')" != "$n" ]; then
        echo "FAIL $1: sed printed a different number of lines than expected"
        failed=$((failed + n))
        total=$((total + n))
        return
    fi
    bad=$(paste -d '	' "$2" "$3" | awk -F '	' -v name="$1" '$1 != $2 { print "FAIL " name ": got " $1 ", want " $2 }')
    if [ -n "$bad" ]; then
        echo "$bad"
        failed=$((failed + $(echo "$bad" | wc -l)))
    fi
    total=$((total + n))
}

# validate: 1 if the text with /350 added is accepted
awk -F '	' '{ print $1 "/350" }' "$dir/validate.tsv" | sed -f "$script" \
    | awk '{ print ($0 == "ERR") ? 0 : 1 }' > "$work/got"
awk -F '	' '{ print $2 }' "$dir/validate.tsv" > "$work/want"
compare validate "$work/got" "$work/want"

# band: "W/350" gives "W Band"
awk -F '	' '{ print $1 "/350" }' "$dir/band.tsv" | sed -f "$script" \
    | awk '{ print $2 }' > "$work/got"
awk -F '	' '{ print $2 }' "$dir/band.tsv" > "$work/want"
compare band "$work/got" "$work/want"

# parse: decode the hex, skip inputs with a line feed
awk -F '	' '
    BEGIN { for (i = 0; i < 16; i++) v[substr("0123456789abcdef", i + 1, 1)] = i }
    {
        s = ""; skip = 0; n = length($1) / 2
        for (i = 1; i <= n; i++) {
            b = v[substr($1, 2 * i - 1, 1)] * 16 + v[substr($1, 2 * i, 1)]
            if (b == 10) skip = 1
            s = s sprintf("%c", b)
        }
        if (skip) print "skip" > "'"$work"'/skipped"
        else { print s > "'"$work"'/parse.in"; print $2 > "'"$work"'/want" }
    }' "$dir/parse.tsv"
if [ -f "$work/skipped" ]; then
    skipped=$((skipped + $(wc -l < "$work/skipped")))
fi
sed -f "$script" "$work/parse.in" | awk '{ print $1 }' > "$work/got"
compare parse "$work/got" "$work/want"

# serialize: the JSON text with /350 added gives the serialization
awk -F '	' '{ print $1 "/350" }' "$dir/serialize.tsv" | sed -f "$script" \
    | awk '{ print ($1 == "ERR") ? "ERR" : $1 "/350" }' > "$work/got"
awk -F '	' '{ print $2 }' "$dir/serialize.tsv" > "$work/want"
compare serialize "$work/got" "$work/want"

echo "c3l sed: replayed $total vectors, skipped $skipped, $failed failed"
[ "$failed" -eq 0 ]
