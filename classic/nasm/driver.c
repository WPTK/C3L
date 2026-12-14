/* Replays the flat C3L vectors against c3l.asm.
 * Usage: vectors <vectors directory>
 * Prints the count of vectors replayed and exits with status 1 on any mismatch.
 * Not covered: parse and serialize (no text in the assembly), validate and aggregate cases whose
 * input is not an integer, and scale values with decimal places. They are counted, not replayed. */
#include <errno.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int64_t c3l_valid(int64_t x);
int64_t c3l_band(int64_t w);
int64_t c3l_half_steps(int64_t w);
int64_t c3l_quarter_steps(int64_t w);
int64_t c3l_tenths(int64_t w);
int64_t c3l_hundred_point(int64_t w);
int64_t c3l_aggregate(const int64_t *scores, int64_t n);
int64_t c3l_from_scale(int64_t s, int64_t m);

static const char *const BANDS[] = {"Poor", "Fair", "Average", "Good", "Excellent"};

static long replayed, failed, not_covered;
static const char *group;

static void fail(const char *line, int64_t got) {
    failed++;
    if (failed <= 10) {
        printf("FAIL %s: %s -> got %lld\n", group, line, (long long)got);
    }
}

/* Splits line in place at tabs; returns the number of fields. */
static int split(char *line, char *fields[], int max) {
    int n = 0;
    fields[n++] = line;
    for (char *p = line; *p && n < max; p++) {
        if (*p == '\t') {
            *p = '\0';
            fields[n++] = p + 1;
        }
    }
    return n;
}

static int is_integer_text(const char *s) {
    if (*s == '-') s++;
    if (!*s) return 0;
    for (; *s; s++) {
        if (*s < '0' || *s > '9') return 0;
    }
    return 1;
}

/* The expected column as a result: ERR is -1. */
static int64_t expected(const char *s) {
    return strcmp(s, "ERR") == 0 ? -1 : strtoll(s, NULL, 10);
}

static void check(int64_t got, int64_t want, const char *line) {
    replayed++;
    if (got != want) fail(line, got);
}

static void replay(const char *dir, const char *name) {
    char path[1024];
    snprintf(path, sizeof path, "%s/%s.tsv", dir, name);
    FILE *f = fopen(path, "r");
    if (!f) {
        fprintf(stderr, "cannot open %s: %s\n", path, strerror(errno));
        exit(2);
    }
    group = name;
    long before = replayed, bad_before = failed, skipped_before = not_covered;
    static char buf[16384], copy[16384];
    char *fld[8];
    while (fgets(buf, sizeof buf, f)) {
        buf[strcspn(buf, "\n")] = '\0';
        if (!buf[0]) continue;
        strcpy(copy, buf);
        int n = split(buf, fld, 8);

        if (strcmp(name, "validate") == 0 && n == 3) {
            if (strcmp(fld[0], "int") != 0) { not_covered++; continue; }
            check(c3l_valid(strtoll(fld[1], NULL, 10)), strcmp(fld[2], "1") == 0, copy);
        } else if (strcmp(name, "band") == 0 && n == 2) {
            int want = 0;
            for (int i = 0; i < 5; i++) {
                if (strcmp(fld[1], BANDS[i]) == 0) want = i + 1;
            }
            check(c3l_band(strtoll(fld[0], NULL, 10)), want, copy);
        } else if (strcmp(name, "aggregate") == 0 && n == 2) {
            int64_t scores[400];
            int64_t count = 0;
            int integers = 1;
            if (strcmp(fld[0], "-") != 0) {
                char *save = NULL;
                for (char *t = strtok_r(fld[0], ",", &save); t; t = strtok_r(NULL, ",", &save)) {
                    if (!is_integer_text(t) || count >= 400) { integers = 0; break; }
                    scores[count++] = strtoll(t, NULL, 10);
                }
            }
            if (!integers) { not_covered++; continue; }
            check(c3l_aggregate(scores, count), expected(fld[1]), copy);
        } else if (strcmp(name, "from_scale") == 0 && n == 7) {
            if (strcmp(fld[3], "0") != 0 || strcmp(fld[5], "0") != 0) { not_covered++; continue; }
            check(c3l_from_scale(strtoll(fld[2], NULL, 10), strtoll(fld[4], NULL, 10)),
                  expected(fld[6]), copy);
        } else if (strcmp(name, "rounded") == 0 && n == 8) {
            int64_t w = strtoll(fld[0], NULL, 10);
            check(c3l_half_steps(w), strtoll(fld[1], NULL, 10), copy);
            check(c3l_quarter_steps(w), strtoll(fld[2], NULL, 10), copy);
            check(c3l_tenths(w), strtoll(fld[3], NULL, 10), copy);
            check(c3l_hundred_point(w), strtoll(fld[4], NULL, 10), copy);
        } else {
            /* parse, serialize: text is not in the assembly. */
            not_covered++;
        }
    }
    fclose(f);
    long count = replayed - before;
    printf("%s: %ld/%ld passed, %ld not covered\n", name, count - (failed - bad_before), count,
           not_covered - skipped_before);
}

int main(int argc, char **argv) {
    if (argc != 2) {
        fprintf(stderr, "usage: %s <vectors directory>\n", argv[0]);
        return 2;
    }
    const char *names[] = {"validate", "band", "parse", "serialize", "aggregate", "from_scale", "rounded"};
    for (size_t i = 0; i < sizeof names / sizeof *names; i++) {
        replay(argv[1], names[i]);
    }
    printf("c3l nasm: %ld vectors replayed, %ld failed, %ld not covered\n", replayed, failed,
           not_covered);
    return failed ? 1 : 0;
}
