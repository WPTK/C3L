//! C3L over integers, with Kani proof harnesses.
//!
//! Round half up of a/b is (2a + b) / (2b). All operands are non-negative, so Rust's
//! truncating division is floor division. Arithmetic is checked: Kani fails a harness on
//! any overflow or division by zero.

pub fn rdiv(a: u64, b: u64) -> u64 {
    (2 * a + b) / (2 * b)
}

pub fn is_valid(w: u64) -> bool {
    (1..=350).contains(&w)
}

/// Band number 1..=5, ceil(w / 70).
pub fn band(w: u64) -> u64 {
    (w + 69) / 70
}

/// The five bands as ranges, independent of the formula.
pub fn in_band(w: u64, b: u64) -> bool {
    70 * (b - 1) + 1 <= w && w <= 70 * b
}

pub fn q_raw(w: u64) -> u64 {
    rdiv(4 * w, 70)
}

pub fn q_units(w: u64) -> u64 {
    q_raw(w).clamp(1, 20)
}

pub fn back(q: u64) -> u64 {
    rdiv(350 * q, 20).max(1)
}

pub fn round_trip(w: u64) -> u64 {
    back(q_units(w))
}

pub fn from_scale(s: u64, m: u64) -> u64 {
    rdiv(350 * s, m).max(1)
}

pub fn in_change_set(w: u64) -> bool {
    matches!(w, 71..=78 | 141..=148 | 211..=218 | 281..=288)
}

/// Whether round(k*w/b) lands exactly on a half.
pub fn on_half(k: u64, b: u64, w: u64) -> bool {
    (2 * k * w) % (2 * b) == b
}

/// Serialize a score as "<score>/350" into a 7-byte buffer; returns the length.
pub fn serialize(w: u64, buf: &mut [u8; 7]) -> usize {
    let mut n = 0;
    if w >= 100 {
        buf[n] = b'0' + (w / 100) as u8;
        n += 1;
    }
    if w >= 10 {
        buf[n] = b'0' + ((w / 10) % 10) as u8;
        n += 1;
    }
    buf[n] = b'0' + (w % 10) as u8;
    n += 1;
    for &c in b"/350" {
        buf[n] = c;
        n += 1;
    }
    n
}

/// Parse "<score>/350". Follows the specification: exactly one '/', denominator "350",
/// a numerator of 1 to 3 ASCII digits with no leading zero, value at most 350.
pub fn parse(text: &[u8]) -> Option<u64> {
    let slashes = text.iter().filter(|&&c| c == b'/').count();
    if slashes != 1 {
        return None;
    }
    let slash = text.iter().position(|&c| c == b'/')?;
    if &text[slash + 1..] != b"350" {
        return None;
    }
    let numerator = &text[..slash];
    if numerator.is_empty() || numerator.len() > 3 || numerator[0] == b'0' {
        return None;
    }
    let mut v: u64 = 0;
    for &c in numerator {
        if !c.is_ascii_digit() {
            return None;
        }
        v = v * 10 + u64::from(c - b'0');
    }
    if (1..=350).contains(&v) {
        Some(v)
    } else {
        None
    }
}

#[cfg(kani)]
mod proofs {
    use super::*;

    fn any_score() -> u64 {
        let w: u64 = kani::any();
        kani::assume(1 <= w && w <= 350);
        w
    }

    /// P1: every score is in exactly one band and band() names it.
    #[kani::proof]
    fn p1_one_band() {
        let w = any_score();
        let mut count = 0;
        for b in 1..=5u64 {
            if in_band(w, b) {
                count += 1;
            }
        }
        assert!(count == 1);
        assert!((1..=5).contains(&band(w)));
        assert!(in_band(w, band(w)));
    }

    /// P2: the boundaries; 0 and 351 are not scores.
    #[kani::proof]
    fn p2_boundaries() {
        assert!(band(1) == 1 && band(70) == 1);
        assert!(band(71) == 2 && band(140) == 2);
        assert!(band(141) == 3 && band(210) == 3);
        assert!(band(211) == 4 && band(280) == 4);
        assert!(band(281) == 5 && band(350) == 5);
        assert!(!is_valid(0) && !is_valid(351));
    }

    /// P3: parse(serialize(w)) = w, over real byte buffers.
    #[kani::proof]
    #[kani::unwind(9)]
    fn p3_parse_serialize() {
        let w = any_score();
        let mut buf = [0u8; 7];
        let n = serialize(w, &mut buf);
        assert!(n >= 5 && n <= 7);
        assert!(parse(&buf[..n]) == Some(w));
    }

    /// P3b: parse accepts only canonical strings: any accepted input is the
    /// serialization of the score it returns, and the score is valid.
    #[kani::proof]
    #[kani::unwind(9)]
    fn p3b_parse_canonical() {
        let buf: [u8; 7] = kani::any();
        let len: usize = kani::any();
        kani::assume(len <= 7);
        if let Some(v) = parse(&buf[..len]) {
            assert!(is_valid(v));
            let mut out = [0u8; 7];
            let n = serialize(v, &mut out);
            assert!(n == len);
            assert!(out[..n] == buf[..len]);
        }
    }

    /// P4: the rounded mean of two scores is a score.
    #[kani::proof]
    fn p4_mean_two() {
        let a = any_score();
        let b = any_score();
        assert!(is_valid(rdiv(a + b, 2)));
    }

    /// P4: the rounded mean of n scores (n up to 100000) is a score; it depends only on
    /// the sum.
    #[kani::proof]
    fn p4_mean_n() {
        let n: u64 = kani::any();
        let s: u64 = kani::any();
        kani::assume(1 <= n && n <= 100_000);
        kani::assume(n <= s && s <= 350 * n);
        assert!(is_valid(rdiv(s, n)));
    }

    /// P5: from_scale is a score for every maximum 1..=100000 and value 0..=maximum.
    #[kani::proof]
    fn p5_from_scale() {
        let m: u64 = kani::any();
        let s: u64 = kani::any();
        kani::assume(1 <= m && m <= 100_000);
        kani::assume(s <= m);
        assert!(is_valid(from_scale(s, m)));
    }

    /// P6: no rounded variant lands exactly on a half.
    #[kani::proof]
    fn p6_no_half() {
        let w = any_score();
        assert!(!on_half(2, 70, w));
        assert!(!on_half(4, 70, w));
        assert!(!on_half(10, 35, w));
        assert!(!on_half(2, 7, w));
    }

    /// P7: the clamp changes the result exactly for scores 1..=8; units are 1..=20.
    #[kani::proof]
    fn p7_clamp() {
        let w = any_score();
        assert!((q_units(w) != q_raw(w)) == (w <= 8));
        assert!((1..=20).contains(&q_units(w)));
        assert!(q_raw(w) <= 20);
    }

    /// P8: the round trip is a score; the band changes exactly on the 32-score change
    /// set, always to the band below.
    #[kani::proof]
    fn p8_round_trip() {
        let w = any_score();
        let r = round_trip(w);
        assert!(is_valid(r));
        let changed = band(r) != band(w);
        assert!(changed == in_change_set(w));
        if changed {
            assert!(band(r) + 1 == band(w));
        }
    }

    /// P8b: exactly 32 scores change band.
    #[kani::proof]
    #[kani::unwind(352)]
    fn p8b_count_32() {
        let mut count = 0;
        for w in 1..=350u64 {
            if band(round_trip(w)) != band(w) {
                count += 1;
            }
        }
        assert!(count == 32);
    }

    /// Negative control: a false claim, so the assertion must fail. `should_panic` makes
    /// the harness pass only if Kani finds that failure, which shows the harnesses can
    /// detect a violation.
    #[kani::proof]
    #[kani::should_panic]
    fn neg_false_claim() {
        let w = any_score();
        assert!(band(round_trip(w)) == band(w));
    }
}
