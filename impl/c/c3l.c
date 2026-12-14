/* C3L, the 350-point rating scale. C11 port of the Python reference implementation.
 * Copyright (c) WPTK. MIT license. See c3l.h. */
#include "c3l.h"

#include <stdio.h>
#include <string.h>

static const char *const BANDS[C3L_BAND_COUNT] = {"Poor", "Fair", "Average", "Good", "Excellent"};

const char *c3l_strerror(c3l_status status) {
    switch (status) {
    case C3L_OK:
        return "ok";
    case C3L_ERR_SCORE:
        return "not a valid C3L score (integer 1 to 350)";
    case C3L_ERR_FORMAT:
        return "malformed string";
    case C3L_ERR_RANGE:
        return "scale maximum must be greater than 0, and a value must be within 0 to the maximum";
    case C3L_ERR_EMPTY:
        return "cannot aggregate an empty list of scores";
    case C3L_ERR_BAND:
        return "not a band name";
    case C3L_ERR_OVERFLOW:
        return "number is too large for exact 64-bit arithmetic";
    case C3L_ERR_BUFFER:
        return "output buffer too small";
    case C3L_ERR_ARG:
        return "bad argument";
    }
    return "unknown status";
}

/* ---- checked 64-bit arithmetic -------------------------------------------------------------- */

static int add_ok(int64_t a, int64_t b, int64_t *r) {
    if ((b > 0 && a > INT64_MAX - b) || (b < 0 && a < INT64_MIN - b)) {
        return 0;
    }
    *r = a + b;
    return 1;
}

static int mul_ok(int64_t a, int64_t b, int64_t *r) {
    if (a == 0 || b == 0) {
        *r = 0;
        return 1;
    }
    if (a == INT64_MIN || b == INT64_MIN) {
        return 0;
    }
    uint64_t ua = (uint64_t)(a < 0 ? -a : a);
    uint64_t ub = (uint64_t)(b < 0 ? -b : b);
    int negative = (a < 0) != (b < 0);
    if (ua > (uint64_t)INT64_MAX / ub) {
        return 0;
    }
    *r = negative ? -(int64_t)(ua * ub) : (int64_t)(ua * ub);
    return 1;
}

static int64_t gcd64(int64_t a, int64_t b) {
    /* Neither value is INT64_MIN: every constructor rejects it. */
    if (a < 0) {
        a = -a;
    }
    if (b < 0) {
        b = -b;
    }
    while (b != 0) {
        int64_t t = a % b;
        a = b;
        b = t;
    }
    return a;
}

/* Floor division by a positive divisor. */
static int64_t floor_div(int64_t a, int64_t b) {
    int64_t q = a / b;
    if (a % b != 0 && a < 0) {
        q -= 1;
    }
    return q;
}

static int pow10_ok(unsigned exp, int64_t *r) {
    int64_t v = 1;
    for (unsigned i = 0; i < exp; i++) {
        if (!mul_ok(v, 10, &v)) {
            return 0;
        }
    }
    *r = v;
    return 1;
}

/* ---- scores --------------------------------------------------------------------------------- */

int c3l_is_valid(int64_t score) {
    return score >= C3L_MIN_SCORE && score <= C3L_MAX_SCORE;
}

c3l_status c3l_validate(int64_t score) {
    return c3l_is_valid(score) ? C3L_OK : C3L_ERR_SCORE;
}

c3l_status c3l_band(int64_t score, const char **name) {
    if (name == NULL) {
        return C3L_ERR_ARG;
    }
    if (!c3l_is_valid(score)) {
        return C3L_ERR_SCORE;
    }
    *name = BANDS[(score - 1) / C3L_BAND_WIDTH];
    return C3L_OK;
}

c3l_status c3l_band_range(const char *name, int *low, int *high) {
    if (name == NULL || low == NULL || high == NULL) {
        return C3L_ERR_ARG;
    }
    for (int i = 0; i < C3L_BAND_COUNT; i++) {
        if (strcmp(name, BANDS[i]) == 0) {
            *low = i * C3L_BAND_WIDTH + 1;
            *high = (i + 1) * C3L_BAND_WIDTH;
            return C3L_OK;
        }
    }
    return C3L_ERR_BAND;
}

/* Copy text to a caller buffer, or fail if it does not fit with its terminator. */
static c3l_status put(char *buf, size_t size, const char *text) {
    size_t n = strlen(text);
    if (buf == NULL || n + 1 > size) {
        return C3L_ERR_BUFFER;
    }
    memcpy(buf, text, n + 1);
    return C3L_OK;
}

c3l_status c3l_serialize(int64_t score, char *buf, size_t size) {
    if (!c3l_is_valid(score)) {
        return C3L_ERR_SCORE;
    }
    char tmp[16];
    snprintf(tmp, sizeof tmp, "%d/%d", (int)score, C3L_MAX_SCORE);
    return put(buf, size, tmp);
}

c3l_status c3l_parse(const char *text, int64_t *score) {
    if (text == NULL || score == NULL) {
        return C3L_ERR_ARG;
    }
    /* Exactly one '/'. */
    const char *slash = strchr(text, '/');
    if (slash == NULL || strchr(slash + 1, '/') != NULL) {
        return C3L_ERR_FORMAT;
    }
    if (strcmp(slash + 1, "350") != 0) {
        return C3L_ERR_FORMAT;
    }
    size_t len = (size_t)(slash - text);
    if (len == 0 || len > 3) {
        return C3L_ERR_FORMAT; /* empty, or too long (a longer numerator is never valid) */
    }
    int value = 0;
    for (size_t i = 0; i < len; i++) {
        if (text[i] < '0' || text[i] > '9') {
            return C3L_ERR_FORMAT;
        }
        value = value * 10 + (text[i] - '0');
    }
    if (text[0] == '0' || value > C3L_MAX_SCORE) {
        return C3L_ERR_FORMAT;
    }
    *score = value;
    return C3L_OK;
}

/* ---- rationals ------------------------------------------------------------------------------ */

c3l_status c3l_rational_make(int64_t num, int64_t den, c3l_rational *out) {
    if (out == NULL || den == 0) {
        return C3L_ERR_ARG;
    }
    if (num == INT64_MIN || den == INT64_MIN) {
        return C3L_ERR_OVERFLOW;
    }
    if (den < 0) {
        num = -num;
        den = -den;
    }
    int64_t g = gcd64(num, den);
    if (g > 1) {
        num /= g;
        den /= g;
    }
    out->num = num;
    out->den = den;
    return C3L_OK;
}

/* magnitude = magnitude * 10 + digit, failing if the result would exceed INT64_MAX. */
static int accumulate(uint64_t *magnitude, unsigned digit) {
    if (*magnitude > ((uint64_t)INT64_MAX - digit) / 10) {
        return 0;
    }
    *magnitude = *magnitude * 10 + digit;
    return 1;
}

c3l_status c3l_rational_parse(const char *decimal, c3l_rational *out) {
    if (decimal == NULL || out == NULL) {
        return C3L_ERR_ARG;
    }
    const char *p = decimal;
    int negative = 0;
    if (*p == '-' || *p == '+') {
        negative = (*p == '-');
        p++;
    }
    uint64_t magnitude = 0;
    int frac_len = 0;
    int digits = 0;
    for (; *p >= '0' && *p <= '9'; p++, digits++) {
        if (!accumulate(&magnitude, (unsigned)(*p - '0'))) {
            return C3L_ERR_OVERFLOW;
        }
    }
    if (digits == 0) {
        return C3L_ERR_FORMAT;
    }
    if (*p == '.') {
        p++;
        for (; *p >= '0' && *p <= '9'; p++, frac_len++) {
            if (!accumulate(&magnitude, (unsigned)(*p - '0'))) {
                return C3L_ERR_OVERFLOW;
            }
        }
        if (frac_len == 0) {
            return C3L_ERR_FORMAT;
        }
    }
    int exp = 0;
    if (*p == 'e' || *p == 'E') {
        p++;
        int exp_negative = 0;
        if (*p == '-' || *p == '+') {
            exp_negative = (*p == '-');
            p++;
        }
        int exp_digits = 0;
        for (; *p >= '0' && *p <= '9'; p++) {
            if (++exp_digits > 4) {
                return C3L_ERR_OVERFLOW;
            }
            exp = exp * 10 + (*p - '0');
        }
        if (exp_digits == 0) {
            return C3L_ERR_FORMAT;
        }
        if (exp_negative) {
            exp = -exp;
        }
    }
    if (*p != '\0') {
        return C3L_ERR_FORMAT;
    }
    int64_t num = (int64_t)magnitude;
    if (negative) {
        num = -num;
    }
    int power = exp - frac_len;
    unsigned abs_power = (unsigned)(power < 0 ? -power : power);
    int64_t scale;
    if (abs_power > 18 || !pow10_ok(abs_power, &scale)) {
        if (num == 0) {
            return c3l_rational_make(0, 1, out);
        }
        return C3L_ERR_OVERFLOW;
    }
    if (power >= 0) {
        int64_t scaled;
        if (!mul_ok(num, scale, &scaled)) {
            return C3L_ERR_OVERFLOW;
        }
        return c3l_rational_make(scaled, 1, out);
    }
    return c3l_rational_make(num, scale, out);
}

c3l_status c3l_rational_mul(c3l_rational a, c3l_rational b, c3l_rational *out) {
    if (out == NULL) {
        return C3L_ERR_ARG;
    }
    int64_t g1 = gcd64(a.num, b.den);
    int64_t g2 = gcd64(b.num, a.den);
    if (g1 < 1) {
        g1 = 1;
    }
    if (g2 < 1) {
        g2 = 1;
    }
    int64_t num;
    int64_t den;
    if (!mul_ok(a.num / g1, b.num / g2, &num) || !mul_ok(a.den / g2, b.den / g1, &den)) {
        return C3L_ERR_OVERFLOW;
    }
    return c3l_rational_make(num, den, out);
}

c3l_status c3l_rational_div(c3l_rational a, c3l_rational b, c3l_rational *out) {
    if (out == NULL || b.num == 0) {
        return C3L_ERR_ARG;
    }
    c3l_rational inverse;
    c3l_status s = c3l_rational_make(b.den, b.num, &inverse);
    return s != C3L_OK ? s : c3l_rational_mul(a, inverse, out);
}

c3l_status c3l_rational_compare(c3l_rational a, c3l_rational b, int *order) {
    int64_t l;
    int64_t r;
    if (order == NULL) {
        return C3L_ERR_ARG;
    }
    if (!mul_ok(a.num, b.den, &l) || !mul_ok(b.num, a.den, &r)) {
        return C3L_ERR_OVERFLOW;
    }
    *order = (l > r) - (l < r);
    return C3L_OK;
}

c3l_status c3l_rational_round_half_up(c3l_rational x, int64_t *out) {
    int64_t top;
    int64_t bottom;
    if (out == NULL) {
        return C3L_ERR_ARG;
    }
    /* floor((2n + d) / (2d)) */
    if (!mul_ok(x.num, 2, &top) || !add_ok(top, x.den, &top) || !mul_ok(x.den, 2, &bottom)) {
        return C3L_ERR_OVERFLOW;
    }
    *out = floor_div(top, bottom);
    return C3L_OK;
}

c3l_status c3l_rational_to_fixed(c3l_rational x, unsigned places, char *buf, size_t size) {
    int64_t scale;
    int64_t scaled;
    c3l_rational product;
    if (places > 18) {
        return C3L_ERR_ARG;
    }
    if (!pow10_ok(places, &scale)) {
        return C3L_ERR_OVERFLOW;
    }
    c3l_rational factor = {scale, 1};
    c3l_status s = c3l_rational_mul(x, factor, &product);
    if (s == C3L_OK) {
        s = c3l_rational_round_half_up(product, &scaled);
    }
    if (s != C3L_OK) {
        return s;
    }
    uint64_t magnitude = scaled < 0 ? (uint64_t)(-scaled) : (uint64_t)scaled;
    char digits[32];
    snprintf(digits, sizeof digits, "%llu", (unsigned long long)magnitude);
    size_t ndigits = strlen(digits);
    char out[64];
    size_t n = 0;
    if (scaled < 0) {
        out[n++] = '-';
    }
    /* Pad on the left so that at least one digit precedes the point. */
    size_t width = ndigits > places + 1 ? ndigits : (size_t)places + 1;
    for (size_t i = 0; i < width; i++) {
        if (places > 0 && i == width - places) {
            out[n++] = '.';
        }
        size_t pad = width - ndigits;
        out[n++] = i < pad ? '0' : digits[i - pad];
    }
    out[n] = '\0';
    return put(buf, size, out);
}

c3l_status c3l_rational_to_string(c3l_rational x, char *buf, size_t size) {
    char tmp[64];
    snprintf(tmp, sizeof tmp, "%lld/%lld", (long long)x.num, (long long)x.den);
    return put(buf, size, tmp);
}

/* ---- aggregation and conversion ------------------------------------------------------------- */

c3l_status c3l_aggregate(const int64_t *scores, size_t n, int64_t *out) {
    if (out == NULL || (scores == NULL && n > 0)) {
        return C3L_ERR_ARG;
    }
    int64_t sum = 0;
    for (size_t i = 0; i < n; i++) {
        if (!c3l_is_valid(scores[i])) {
            return C3L_ERR_SCORE;
        }
        sum += scores[i]; /* at most n * 350 */
    }
    if (n == 0) {
        return C3L_ERR_EMPTY;
    }
    c3l_rational mean;
    c3l_status s = c3l_rational_make(sum, (int64_t)n, &mean);
    return s != C3L_OK ? s : c3l_rational_round_half_up(mean, out);
}

static c3l_status check_maximum(c3l_rational max) {
    return max.num > 0 ? C3L_OK : C3L_ERR_RANGE;
}

c3l_status c3l_to_scale_rat(int64_t score, c3l_rational max, c3l_rational *out) {
    if (out == NULL) {
        return C3L_ERR_ARG;
    }
    if (!c3l_is_valid(score)) {
        return C3L_ERR_SCORE;
    }
    c3l_status s = check_maximum(max);
    if (s != C3L_OK) {
        return s;
    }
    c3l_rational fraction;
    s = c3l_rational_make(score, C3L_MAX_SCORE, &fraction);
    return s != C3L_OK ? s : c3l_rational_mul(fraction, max, out);
}

c3l_status c3l_to_scale(int64_t score, const char *max, c3l_rational *out) {
    c3l_rational m;
    c3l_status s = c3l_rational_parse(max, &m);
    return s != C3L_OK ? s : c3l_to_scale_rat(score, m, out);
}

c3l_status c3l_from_scale_rat(c3l_rational value, c3l_rational max, int64_t *out) {
    if (out == NULL) {
        return C3L_ERR_ARG;
    }
    c3l_status s = check_maximum(max);
    if (s != C3L_OK) {
        return s;
    }
    int order;
    s = c3l_rational_compare(value, max, &order);
    if (s != C3L_OK) {
        return s;
    }
    if (value.num < 0 || order > 0) {
        return C3L_ERR_RANGE;
    }
    c3l_rational top = {C3L_MAX_SCORE, 1};
    c3l_rational w;
    s = c3l_rational_mul(top, value, &w);
    if (s == C3L_OK) {
        s = c3l_rational_div(w, max, &w);
    }
    if (s == C3L_OK) {
        s = c3l_rational_round_half_up(w, out);
    }
    if (s == C3L_OK && *out < C3L_MIN_SCORE) {
        *out = C3L_MIN_SCORE;
    }
    return s;
}

c3l_status c3l_from_scale(const char *value, const char *max, int64_t *out) {
    c3l_rational v;
    c3l_rational m;
    c3l_status s = c3l_rational_parse(value, &v);
    if (s == C3L_OK) {
        s = c3l_rational_parse(max, &m);
    }
    return s != C3L_OK ? s : c3l_from_scale_rat(v, m, out);
}

/* Round the score on a scale with the given integer maximum to steps per unit, half up. */
static c3l_status round_to(int64_t score, int64_t max, int64_t steps, c3l_rational *out) {
    c3l_rational x;
    c3l_rational scaled;
    int64_t n;
    c3l_rational m = {max, 1};
    c3l_rational st = {steps, 1};
    c3l_status s = c3l_to_scale_rat(score, m, &x);
    if (s == C3L_OK) {
        s = c3l_rational_mul(x, st, &scaled);
    }
    if (s == C3L_OK) {
        s = c3l_rational_round_half_up(scaled, &n);
    }
    return s != C3L_OK ? s : c3l_rational_make(n, steps, out);
}

c3l_status c3l_half_stars(int64_t score, c3l_rational *out) {
    return out == NULL ? C3L_ERR_ARG : round_to(score, 5, 2, out);
}

c3l_status c3l_quarter_stars(int64_t score, c3l_rational *out) {
    if (out == NULL) {
        return C3L_ERR_ARG;
    }
    c3l_status s = round_to(score, 5, 4, out);
    if (s != C3L_OK) {
        return s;
    }
    /* Clamp to 0.25 through 5.00. */
    if (out->num * 4 < out->den) {
        out->num = 1;
        out->den = 4;
    } else if (out->num > out->den * 5) {
        out->num = 5;
        out->den = 1;
    }
    return C3L_OK;
}

c3l_status c3l_ten_point(int64_t score, c3l_rational *out) {
    return out == NULL ? C3L_ERR_ARG : round_to(score, 10, 10, out);
}

c3l_status c3l_hundred_point(int64_t score, int64_t *out) {
    c3l_rational x;
    c3l_rational m = {100, 1};
    if (out == NULL) {
        return C3L_ERR_ARG;
    }
    c3l_status s = c3l_to_scale_rat(score, m, &x);
    return s != C3L_OK ? s : c3l_rational_round_half_up(x, out);
}
