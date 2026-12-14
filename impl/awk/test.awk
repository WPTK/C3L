# Replay the flat C3L vectors.
#   awk -v dir=impl/_vectors -f impl/awk/c3l.awk -f impl/awk/test.awk
# Prints one line per operation and a total. Exit status 1 on any mismatch.

function check(op, got, want, shown) {
    total++
    count[op]++
    if (got "" != want "") {
        failed++
        print "FAIL " op ": " shown ": got " got ", want " want
    }
}

function run(op,    file, n, f, w) {
    file = dir "/" op ".tsv"
    while ((getline line < file) > 0) {
        n = split(line, f, "\t")
        if (op == "validate") check(op, c3l_is_valid(f[1]) ? 1 : 0, f[2], f[1])
        else if (op == "band") check(op, c3l_band(f[1]), f[2], f[1])
        else if (op == "parse") check(op, c3l_parse(f[1]), f[2], f[3])
        else if (op == "serialize") check(op, c3l_serialize(f[1]), f[2], f[1])
        else if (op == "aggregate") check(op, c3l_aggregate(f[1]), f[2], f[1])
        else if (op == "from_scale") check(op, c3l_from_scale(f[1], f[2]), f[3], f[1] " of " f[2])
        else if (op == "rounded") {
            w = f[1] + 0
            check("rounded.half_stars", c3l_half_stars(w), f[2], w)
            check("rounded.quarter_stars", c3l_quarter_stars(w), f[3], w)
            check("rounded.ten_point", c3l_ten_point(w), f[4], w)
            check("rounded.hundred_point", c3l_hundred_point(w), f[5], w)
        }
    }
    close(file)
}

BEGIN {
    if (dir == "") dir = "impl/_vectors"
    nops = split("validate band parse serialize aggregate from_scale rounded", ops, " ")
    for (i = 1; i <= nops; i++) run(ops[i])
    printf "c3l awk: replayed %d vectors, %d failed\n", total, failed + 0
    exit (failed > 0)
}
