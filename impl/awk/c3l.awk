# C3L in POSIX awk. Library: load it with -f before a program that calls it.
#
# Every function returns the string "ERR" for an input that C3L rejects.
# Arithmetic is on whole numbers held in awk numbers (IEEE doubles). Every
# division goes through c3l_idiv, which uses % and so is exact while the
# operands stay below 2^53. Only from_scale can approach that limit; it
# returns "RANGE" instead of a result when an operand would pass 2^53.

function c3l_idiv(a, b) {
    return (a - a % b) / b
}

# round half up of a/b for whole a >= 0 and b > 0: floor((2a + b) / 2b)
function c3l_rhu(a, b) {
    return c3l_idiv(2 * a + b, 2 * b)
}

# JSON text of a value -> score, or ERR. Valid only for a JSON integer 1..350.
function c3l_validate(json) {
    if (json !~ /^[1-9][0-9]*$/ || length(json) > 3) return "ERR"
    if (json + 0 > 350) return "ERR"
    return json + 0
}

function c3l_is_valid(json) {
    return c3l_validate(json) != "ERR"
}

function c3l_band_names(n) {
    if (n == 1) return "Poor"
    if (n == 2) return "Fair"
    if (n == 3) return "Average"
    if (n == 4) return "Good"
    return "Excellent"
}

function c3l_band(score) {
    if (c3l_validate(score "") == "ERR") return "ERR"
    return c3l_band_names(c3l_idiv(score + 69, 70))
}

function c3l_serialize(json) {
    if (c3l_validate(json) == "ERR") return "ERR"
    return (json + 0) "/350"
}

function c3l_hexval(h,    p) {
    p = index("0123456789abcdef", substr(h, 1, 1)) - 1
    return p * 16 + index("0123456789abcdef", substr(h, 2, 1)) - 1
}

# hex = the input string as hexadecimal bytes. Follows the spec's algorithm.
function c3l_parse(hex,    n, i, b, slashes, at, d, value) {
    n = length(hex) / 2
    slashes = 0
    for (i = 1; i <= n; i++) {
        b[i] = c3l_hexval(substr(hex, 2 * i - 1, 2))
        if (b[i] == 47) { slashes++; at = i }
    }
    if (slashes != 1) return "ERR"
    # the denominator is exactly the bytes "350"
    if (n - at != 3 || b[at + 1] != 51 || b[at + 2] != 53 || b[at + 3] != 48) return "ERR"
    # the numerator is 1 to 3 ASCII digits and does not start with 0
    if (at - 1 < 1 || at - 1 > 3) return "ERR"
    value = 0
    for (i = 1; i < at; i++) {
        if (b[i] < 48 || b[i] > 57) return "ERR"
        value = value * 10 + (b[i] - 48)
    }
    if (b[1] == 48) return "ERR"
    if (value > 350) return "ERR"
    return value
}

# list = JSON text of each score joined by commas.
function c3l_aggregate(list,    n, i, parts, v, sum) {
    if (list == "") return "ERR"
    n = split(list, parts, ",")
    sum = 0
    for (i = 1; i <= n; i++) {
        v = c3l_validate(parts[i])
        if (v == "ERR") return "ERR"
        sum += v
    }
    return c3l_rhu(sum, n)
}

# Split a decimal string into mantissa and number of decimals. Returns 0 if
# the text is not a decimal; otherwise sets c3l_neg, c3l_mant, c3l_dec.
function c3l_decimal(text,    t, dot, intpart, frac) {
    if (text !~ /^-?[0-9]+(\.[0-9]+)?$/) return 0
    c3l_neg = (substr(text, 1, 1) == "-")
    t = c3l_neg ? substr(text, 2) : text
    dot = index(t, ".")
    if (dot == 0) { intpart = t; frac = "" }
    else { intpart = substr(t, 1, dot - 1); frac = substr(t, dot + 1) }
    if (length(intpart frac) > 15) return 0
    c3l_mant = (intpart frac) + 0
    c3l_dec = length(frac)
    return 1
}

function c3l_pow10(k,    r, i) {
    r = 1
    for (i = 0; i < k; i++) r *= 10
    return r
}

# W = max(1, round_half_up(350 * S / M)) with 0 <= S <= M and M > 0.
function c3l_from_scale(value, maximum,    sm, sd, sneg, mm, md, mneg, num, den, w) {
    if (!c3l_decimal(value)) return "ERR"
    sneg = c3l_neg; sm = c3l_mant; sd = c3l_dec
    if (!c3l_decimal(maximum)) return "ERR"
    mneg = c3l_neg; mm = c3l_mant; md = c3l_dec
    if (mm == 0 || mneg) return "ERR"
    if (sneg && sm != 0) return "ERR"
    # compare S and M over the common denominator 10^(sd+md)
    num = sm * c3l_pow10(md)
    den = mm * c3l_pow10(sd)
    if (num > den) return "ERR"
    num = 350 * num
    if (num >= 9007199254740992 / 2 || den >= 9007199254740992 / 2) return "RANGE"
    w = c3l_rhu(num, den)
    return w < 1 ? 1 : w
}

function c3l_half_stars(w,    k) {
    k = c3l_idiv(4 * w + 70, 140)
    return sprintf("%d.%d", c3l_idiv(k, 2), (k % 2) * 5)
}

function c3l_quarter_stars(w,    k) {
    k = c3l_idiv(8 * w + 70, 140)
    if (k < 1) k = 1
    if (k > 20) k = 20
    return sprintf("%d.%02d", c3l_idiv(k, 4), (k % 4) * 25)
}

function c3l_ten_point(w,    k) {
    k = c3l_idiv(20 * w + 35, 70)
    return sprintf("%d.%d", c3l_idiv(k, 10), k % 10)
}

function c3l_hundred_point(w) {
    return sprintf("%d", c3l_idiv(4 * w + 7, 14))
}
