//! C3L, the 350-point rating scale. A port of the Python reference implementation.
//!
//! Spec: <https://wptk.github.io/C3L/spec/>. Copyright (c) WPTK. MIT license.
//!
//! All arithmetic is exact: integers and [`Rational`] values over `i128`. "Round" always means
//! round half up; no floating point is used. Decimal inputs are strings such as `"7.5"`.
//!
//! shortcut: rationals are `i128` pairs, so an input whose exact value needs more than about 38
//! digits is rejected with an error instead of growing. Upgrade to a big integer if that matters.

use std::cmp::Ordering;
use std::fmt;

/// Lowest valid score.
pub const MIN_SCORE: i64 = 1;
/// Highest valid score, and the denominator of the serialized form.
pub const MAX_SCORE: i64 = 350;
/// Number of scores in a band.
pub const BAND_WIDTH: i64 = 70;
/// Band names, lowest first.
pub const BANDS: [&str; 5] = ["Poor", "Fair", "Average", "Good", "Excellent"];

/// Anything that is not a valid C3L score, string or input.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct C3lError {
    message: String,
}

impl C3lError {
    fn new(message: impl Into<String>) -> Self {
        C3lError {
            message: message.into(),
        }
    }
}

impl fmt::Display for C3lError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        f.write_str(&self.message)
    }
}

impl std::error::Error for C3lError {}

/// Result type of this crate.
pub type Result<T> = std::result::Result<T, C3lError>;

fn overflow() -> C3lError {
    C3lError::new("number is too large for exact arithmetic")
}

fn gcd(mut a: i128, mut b: i128) -> i128 {
    a = a.abs();
    b = b.abs();
    while b != 0 {
        (a, b) = (b, a % b);
    }
    a
}

fn pow10(exp: u32) -> Result<i128> {
    10i128.checked_pow(exp).ok_or_else(overflow)
}

/// An exact rational number `num/den`, in lowest terms, with `den > 0`.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct Rational {
    num: i128,
    den: i128,
}

impl Rational {
    /// Build `num/den` in lowest terms. Fails if `den` is zero.
    pub fn new(num: i128, den: i128) -> Result<Rational> {
        if den == 0 {
            return Err(C3lError::new("zero denominator"));
        }
        let (mut num, mut den) = (num, den);
        if den < 0 {
            num = num.checked_neg().ok_or_else(overflow)?;
            den = den.checked_neg().ok_or_else(overflow)?;
        }
        let g = gcd(num, den);
        if g > 1 {
            num /= g;
            den /= g;
        }
        Ok(Rational { num, den })
    }

    /// The whole number `n`.
    pub fn from_int(n: i128) -> Rational {
        Rational { num: n, den: 1 }
    }

    /// Read a plain decimal string such as `"7.5"`, `"-0.01"` or `"1e-3"`.
    pub fn parse_decimal(text: &str) -> Result<Rational> {
        let bad = || C3lError::new(format!("not a decimal number: {text:?}"));
        let b = text.as_bytes();
        let mut i = 0;
        let negative = match b.first() {
            Some(b'-') => {
                i += 1;
                true
            }
            Some(b'+') => {
                i += 1;
                false
            }
            _ => false,
        };
        let start = i;
        while i < b.len() && b[i].is_ascii_digit() {
            i += 1;
        }
        if i == start {
            return Err(bad());
        }
        let whole = &text[start..i];
        let mut frac = "";
        if i < b.len() && b[i] == b'.' {
            let f0 = i + 1;
            i = f0;
            while i < b.len() && b[i].is_ascii_digit() {
                i += 1;
            }
            if i == f0 {
                return Err(bad());
            }
            frac = &text[f0..i];
        }
        let mut exp: i64 = 0;
        if i < b.len() && (b[i] == b'e' || b[i] == b'E') {
            i += 1;
            let e0 = i;
            if i < b.len() && (b[i] == b'+' || b[i] == b'-') {
                i += 1;
            }
            let d0 = i;
            while i < b.len() && b[i].is_ascii_digit() {
                i += 1;
            }
            if i == d0 || i - d0 > 6 {
                return Err(bad());
            }
            exp = text[e0..i].parse().map_err(|_| bad())?;
        }
        if i != b.len() {
            return Err(bad());
        }
        let mut num: i128 = 0;
        for d in whole.bytes().chain(frac.bytes()) {
            num = num
                .checked_mul(10)
                .and_then(|n| n.checked_add(i128::from(d - b'0')))
                .ok_or_else(overflow)?;
        }
        if negative {
            num = -num;
        }
        let power = exp - frac.len() as i64;
        if power.unsigned_abs() > 100 {
            return Err(overflow());
        }
        let scale = pow10(power.unsigned_abs() as u32)?;
        if power >= 0 {
            Ok(Rational::from_int(
                num.checked_mul(scale).ok_or_else(overflow)?,
            ))
        } else {
            Rational::new(num, scale)
        }
    }

    /// The numerator, in lowest terms.
    pub fn num(&self) -> i128 {
        self.num
    }

    /// The denominator, in lowest terms, always positive.
    pub fn den(&self) -> i128 {
        self.den
    }

    /// `self * other`.
    pub fn times(&self, other: &Rational) -> Result<Rational> {
        let g1 = gcd(self.num, other.den).max(1);
        let g2 = gcd(other.num, self.den).max(1);
        let num = (self.num / g1)
            .checked_mul(other.num / g2)
            .ok_or_else(overflow)?;
        let den = (self.den / g2)
            .checked_mul(other.den / g1)
            .ok_or_else(overflow)?;
        Rational::new(num, den)
    }

    /// `self / other`. Fails if `other` is zero.
    pub fn divided_by(&self, other: &Rational) -> Result<Rational> {
        if other.num == 0 {
            return Err(C3lError::new("division by zero"));
        }
        self.times(&Rational::new(other.den, other.num)?)
    }

    /// Compare with another rational.
    pub fn compare(&self, other: &Rational) -> Result<Ordering> {
        let l = self.num.checked_mul(other.den).ok_or_else(overflow)?;
        let r = other.num.checked_mul(self.den).ok_or_else(overflow)?;
        Ok(l.cmp(&r))
    }

    /// Round to the nearest integer, with exact halves going up.
    pub fn round_half_up(&self) -> Result<i128> {
        // floor((2n + d) / (2d)); div_euclid is floor for a positive divisor.
        let top = self
            .num
            .checked_mul(2)
            .and_then(|n| n.checked_add(self.den))
            .ok_or_else(overflow)?;
        let bottom = self.den.checked_mul(2).ok_or_else(overflow)?;
        Ok(top.div_euclid(bottom))
    }

    /// Format with a fixed count of decimals, rounding half up.
    pub fn to_fixed(&self, places: u32) -> Result<String> {
        let scaled = self
            .times(&Rational::from_int(pow10(places)?))?
            .round_half_up()?;
        let sign = if scaled < 0 { "-" } else { "" };
        let digits = scaled.unsigned_abs().to_string();
        let width = places as usize + 1;
        let digits = format!("{digits:0>width$}");
        if places == 0 {
            return Ok(format!("{sign}{digits}"));
        }
        let (whole, frac) = digits.split_at(digits.len() - places as usize);
        Ok(format!("{sign}{whole}.{frac}"))
    }
}

/// `"numerator/denominator"`, always with a denominator, so 5 is `"5/1"`.
impl fmt::Display for Rational {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "{}/{}", self.num, self.den)
    }
}

/// True if `score` is an integer from 1 to 350.
pub fn is_valid(score: i64) -> bool {
    (MIN_SCORE..=MAX_SCORE).contains(&score)
}

/// Return `score` unchanged if it is a valid C3L score, else an error.
pub fn validate(score: i64) -> Result<i64> {
    if is_valid(score) {
        Ok(score)
    } else {
        Err(C3lError::new(format!(
            "not a valid C3L score (integer 1 to 350): {score}"
        )))
    }
}

/// Name of the band a score falls in.
pub fn band(score: i64) -> Result<&'static str> {
    let score = validate(score)?;
    Ok(BANDS[((score - 1) / BAND_WIDTH) as usize])
}

/// Lowest and highest score of a band, both inclusive.
pub fn band_range(name: &str) -> Result<(i64, i64)> {
    match BANDS.iter().position(|b| *b == name) {
        Some(i) => Ok((i as i64 * BAND_WIDTH + 1, (i as i64 + 1) * BAND_WIDTH)),
        None => Err(C3lError::new(format!("not a band: {name:?}"))),
    }
}

/// Serialize a score as `"<score>/350"`.
pub fn serialize(score: i64) -> Result<String> {
    Ok(format!("{}/{}", validate(score)?, MAX_SCORE))
}

/// Parse a serialized C3L score. Follows the spec's algorithm step by step.
pub fn parse(text: &str) -> Result<i64> {
    let bad = |why: &str| C3lError::new(format!("{why}: {text:?}"));
    let mut parts = text.split('/');
    let (numerator, denominator) = match (parts.next(), parts.next(), parts.next()) {
        (Some(n), Some(d), None) => (n, d),
        _ => return Err(bad("expected exactly one '/'")),
    };
    if denominator != "350" {
        return Err(bad("denominator must be exactly '350'"));
    }
    if numerator.is_empty() || !numerator.bytes().all(|c| c.is_ascii_digit()) {
        return Err(bad("numerator must be ASCII digits only"));
    }
    if numerator.starts_with('0') {
        return Err(bad("numerator must not be 0 or start with 0"));
    }
    if numerator.len() > 3 {
        return Err(bad("numerator is too long"));
    }
    let value: i64 = numerator.parse().map_err(|_| bad("numerator is invalid"))?;
    if value > MAX_SCORE {
        return Err(bad("numerator is over 350"));
    }
    Ok(value)
}

/// Mean of one or more scores, rounded half up to a whole C3L score.
pub fn aggregate(scores: &[i64]) -> Result<i64> {
    let mut sum: i64 = 0;
    for &s in scores {
        sum += validate(s)?;
    }
    if scores.is_empty() {
        return Err(C3lError::new("cannot aggregate an empty list of scores"));
    }
    let mean = Rational::new(i128::from(sum), scores.len() as i128)?;
    Ok(mean.round_half_up()? as i64)
}

fn check_maximum(max: &Rational) -> Result<()> {
    if max.num <= 0 {
        Err(C3lError::new(format!(
            "scale maximum must be greater than 0: {max}"
        )))
    } else {
        Ok(())
    }
}

/// Convert a score to a scale with the given maximum. Exact, not rounded.
pub fn to_scale_rat(score: i64, max: &Rational) -> Result<Rational> {
    let score = validate(score)?;
    check_maximum(max)?;
    Rational::new(i128::from(score), i128::from(MAX_SCORE))?.times(max)
}

/// [`to_scale_rat`] with the maximum given as a decimal string.
pub fn to_scale(score: i64, max: &str) -> Result<Rational> {
    to_scale_rat(score, &Rational::parse_decimal(max)?)
}

/// Convert a value `S` on a scale with maximum `M` to a C3L score:
/// `W = 350 * (S / M)`, rounded half up, with a floor of 1.
pub fn from_scale_rat(value: &Rational, max: &Rational) -> Result<i64> {
    check_maximum(max)?;
    if value.num < 0 || value.compare(max)? == Ordering::Greater {
        return Err(C3lError::new(format!(
            "value {value} is outside 0 to {max}"
        )));
    }
    let w = Rational::from_int(i128::from(MAX_SCORE))
        .times(value)?
        .divided_by(max)?;
    Ok((w.round_half_up()? as i64).max(MIN_SCORE))
}

/// [`from_scale_rat`] with the value and the maximum given as decimal strings.
pub fn from_scale(value: &str, max: &str) -> Result<i64> {
    from_scale_rat(
        &Rational::parse_decimal(value)?,
        &Rational::parse_decimal(max)?,
    )
}

fn round_to(x: &Rational, steps: i128) -> Result<Rational> {
    let n = x.times(&Rational::from_int(steps))?.round_half_up()?;
    Rational::new(n, steps)
}

/// 5-star value in half-star steps (0, 0.5, ... 5.0).
pub fn half_stars(score: i64) -> Result<Rational> {
    round_to(&to_scale(score, "5")?, 2)
}

/// 5-star value in quarter-star steps, clamped to 0.25 through 5.00.
pub fn quarter_stars(score: i64) -> Result<Rational> {
    let rounded = round_to(&to_scale(score, "5")?, 4)?;
    let (low, high) = (Rational::new(1, 4)?, Rational::from_int(5));
    if rounded.compare(&low)? == Ordering::Less {
        Ok(low)
    } else if rounded.compare(&high)? == Ordering::Greater {
        Ok(high)
    } else {
        Ok(rounded)
    }
}

/// 10-point value with one decimal, such as 7.6.
pub fn ten_point(score: i64) -> Result<Rational> {
    round_to(&to_scale(score, "10")?, 10)
}

/// 100-point value as an integer, such as 76.
pub fn hundred_point(score: i64) -> Result<i64> {
    Ok(to_scale(score, "100")?.round_half_up()? as i64)
}
