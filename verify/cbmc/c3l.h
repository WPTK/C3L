/* C3L over integers. Round half up of a/b is (2a + b) / (2b); every operand is
 * positive, so C integer division (truncation) is floor division. */
#ifndef C3L_H
#define C3L_H

static int rdiv(int a, int b) { return (2 * a + b) / (2 * b); }

static int is_valid(int w) { return 1 <= w && w <= 350; }

/* band number 1..5 = ceil(w / 70) */
static int band(int w) { return (w + 69) / 70; }
/* the five bands as ranges, independent of the formula */
static int in_band(int w, int b) { return 70 * (b - 1) + 1 <= w && w <= 70 * b; }

static int q_raw(int w) { return rdiv(4 * w, 70); }
static int q_units(int w) {
  int r = q_raw(w);
  if (r < 1) return 1;
  if (r > 20) return 20;
  return r;
}
static int back(int q) {
  int r = rdiv(350 * q, 20);
  return r < 1 ? 1 : r;
}
static int round_trip(int w) { return back(q_units(w)); }

static int from_scale(int s, int m) {
  int r = rdiv(350 * s, m);
  return r < 1 ? 1 : r;
}

static int in_change_set(int w) {
  return (71 <= w && w <= 78) || (141 <= w && w <= 148) ||
         (211 <= w && w <= 218) || (281 <= w && w <= 288);
}

/* Serialization "<score>/350" into buf; returns the length. buf holds at least 8 bytes. */
static int serialize(int w, char *buf) {
  int n = 0;
  if (w >= 100) buf[n++] = (char)('0' + w / 100);
  if (w >= 10) buf[n++] = (char)('0' + (w / 10) % 10);
  buf[n++] = (char)('0' + w % 10);
  buf[n++] = '/';
  buf[n++] = '3';
  buf[n++] = '5';
  buf[n++] = '0';
  return n;
}

/* Parse "<score>/350" from buf of length len. Returns the score, or 0 if rejected.
 * Follows the specification step by step: exactly one '/', denominator "350",
 * numerator is 1 to 3 ASCII digits, no leading zero, value at most 350. */
static int parse(const char *buf, int len) {
  int slash = -1, slashes = 0;
  for (int i = 0; i < len; i++) {
    if (buf[i] == '/') {
      slashes++;
      if (slash < 0) slash = i;
    }
  }
  if (slashes != 1) return 0;
  if (len - slash - 1 != 3 || buf[slash + 1] != '3' || buf[slash + 2] != '5' || buf[slash + 3] != '0') return 0;
  if (slash < 1 || slash > 3) return 0;
  if (buf[0] == '0') return 0;
  int v = 0;
  for (int i = 0; i < slash; i++) {
    if (buf[i] < '0' || buf[i] > '9') return 0;
    v = v * 10 + (buf[i] - '0');
  }
  if (v < 1 || v > 350) return 0;
  return v;
}

/* A rounded variant round(k*w/b) lands exactly on a half. */
static int on_half(int k, int b, int w) { return (2 * k * w) % (2 * b) == b; }

#endif
