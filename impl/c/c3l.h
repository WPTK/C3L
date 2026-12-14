/* C3L, the 350-point rating scale. A C11 port of the Python reference implementation.
 *
 * Spec: https://wptk.github.io/C3L/spec/
 * Copyright (c) WPTK. MIT license.
 *
 * Integer arithmetic only. "Round" always means round half up. Values on other scales are exact
 * rationals (int64 numerator and denominator); decimal inputs are strings such as "7.5".
 * An input whose exact value does not fit in 64 bits is rejected with C3L_ERR_OVERFLOW, never
 * rounded or wrapped.
 */
#ifndef C3L_H
#define C3L_H

#include <stddef.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

#define C3L_MIN_SCORE 1
#define C3L_MAX_SCORE 350
#define C3L_BAND_WIDTH 70
#define C3L_BAND_COUNT 5

/* Every function that can fail returns one of these; C3L_OK is 0. */
typedef enum c3l_status {
    C3L_OK = 0,
    C3L_ERR_SCORE,    /* not an integer from 1 to 350 */
    C3L_ERR_FORMAT,   /* a string that is not in the required form */
    C3L_ERR_RANGE,    /* a scale maximum <= 0, or a value outside 0 to the maximum */
    C3L_ERR_EMPTY,    /* aggregate of no scores */
    C3L_ERR_BAND,     /* not a band name */
    C3L_ERR_OVERFLOW, /* the exact value does not fit in 64 bits */
    C3L_ERR_BUFFER,   /* output buffer too small */
    C3L_ERR_ARG       /* a NULL pointer or other bad argument */
} c3l_status;

/* An exact rational number num/den in lowest terms, den > 0. */
typedef struct c3l_rational {
    int64_t num;
    int64_t den;
} c3l_rational;

/* Short description of a status. Never NULL. */
const char *c3l_strerror(c3l_status status);

/* Scores and bands. */
int c3l_is_valid(int64_t score);
c3l_status c3l_validate(int64_t score);
c3l_status c3l_band(int64_t score, const char **name);
c3l_status c3l_band_range(const char *name, int *low, int *high);

/* "267/350". The buffer needs 8 bytes (7 characters and the terminator). */
c3l_status c3l_serialize(int64_t score, char *buf, size_t size);
c3l_status c3l_parse(const char *text, int64_t *score);

/* Mean of n >= 1 scores, rounded half up. */
c3l_status c3l_aggregate(const int64_t *scores, size_t n, int64_t *out);

/* Rationals. */
c3l_status c3l_rational_make(int64_t num, int64_t den, c3l_rational *out);
c3l_status c3l_rational_parse(const char *decimal, c3l_rational *out); /* "7.5", "-0.01", "1e-3" */
c3l_status c3l_rational_mul(c3l_rational a, c3l_rational b, c3l_rational *out);
c3l_status c3l_rational_div(c3l_rational a, c3l_rational b, c3l_rational *out);
c3l_status c3l_rational_compare(c3l_rational a, c3l_rational b, int *order); /* -1, 0 or 1 */
c3l_status c3l_rational_round_half_up(c3l_rational x, int64_t *out);
/* Fixed count of decimals (0 to 18), rounding half up: "3.81". */
c3l_status c3l_rational_to_fixed(c3l_rational x, unsigned places, char *buf, size_t size);
/* "numerator/denominator", always with a denominator: "5/1". */
c3l_status c3l_rational_to_string(c3l_rational x, char *buf, size_t size);

/* Conversion to and from other scales. */
c3l_status c3l_to_scale_rat(int64_t score, c3l_rational max, c3l_rational *out);
c3l_status c3l_to_scale(int64_t score, const char *max, c3l_rational *out);
c3l_status c3l_from_scale_rat(c3l_rational value, c3l_rational max, int64_t *out);
c3l_status c3l_from_scale(const char *value, const char *max, int64_t *out);

/* Rounded variants. */
c3l_status c3l_half_stars(int64_t score, c3l_rational *out);
c3l_status c3l_quarter_stars(int64_t score, c3l_rational *out);
c3l_status c3l_ten_point(int64_t score, c3l_rational *out);
c3l_status c3l_hundred_point(int64_t score, int64_t *out);

#ifdef __cplusplus
}
#endif

#endif /* C3L_H */
