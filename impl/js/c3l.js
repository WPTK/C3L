// C3L, the 350-point rating scale. Port of the Python reference implementation.
// Spec: https://wptk.github.io/C3L/spec/
// Copyright (c) WPTK. MIT license.
//
// All arithmetic is exact: integers and BigInt rationals, never binary floating point.
// "Round" always means round half up. Runs unchanged in browsers and Node.

export const MIN_SCORE = 1;
export const MAX_SCORE = 350;
export const BAND_WIDTH = 70;
export const BANDS = Object.freeze(["Poor", "Fair", "Average", "Good", "Excellent"]);

/** Raised for anything that is not a valid C3L score, string or input. */
export class C3LError extends Error {
  constructor(message) {
    super(message);
    this.name = "C3LError";
  }
}

function floorDiv(a, b) {
  // b > 0. BigInt division truncates toward zero; this floors.
  const q = a / b;
  return a % b !== 0n && a < 0n ? q - 1n : q;
}

function gcd(a, b) {
  a = a < 0n ? -a : a;
  while (b !== 0n) [a, b] = [b, a % b];
  return a;
}

const MAX_EXPONENT = 1000;
const DECIMAL = /^([+-]?)(\d+)(?:\.(\d+))?(?:[eE]([+-]?\d+))?$/;

/** An exact rational number num/den, in lowest terms, with den > 0. */
export class Rational {
  /**
   * @param {bigint} num
   * @param {bigint} [den]
   */
  constructor(num, den = 1n) {
    if (typeof num !== "bigint" || typeof den !== "bigint") {
      throw new C3LError("Rational needs BigInt parts");
    }
    if (den === 0n) throw new C3LError("zero denominator");
    if (den < 0n) {
      num = -num;
      den = -den;
    }
    const g = gcd(num, den);
    this.num = g > 1n ? num / g : num;
    this.den = g > 1n ? den / g : den;
    Object.freeze(this);
  }

  /** Convert a number to an exact Rational. See the module docs for what is accepted. */
  static from(value) {
    if (value instanceof Rational) return value;
    if (typeof value === "bigint") return new Rational(value);
    if (typeof value === "number") {
      if (!Number.isFinite(value)) throw new C3LError(`not a finite number: ${value}`);
      // A number is read through its shortest decimal form, so 7.5 means 15/2 and 0.1 means 1/10.
      return Rational.from(String(value));
    }
    if (typeof value === "string") {
      const m = DECIMAL.exec(value);
      if (!m) throw new C3LError(`not a decimal number: ${JSON.stringify(value)}`);
      const [, sign, whole, frac = "", exp = "0"] = m;
      let power = Number(exp) - frac.length;
      if (!Number.isSafeInteger(power) || Math.abs(power) > MAX_EXPONENT) {
        throw new C3LError(`exponent out of range: ${JSON.stringify(value)}`);
      }
      let num = BigInt(whole + frac);
      if (sign === "-") num = -num;
      return power >= 0 ? new Rational(num * 10n ** BigInt(power)) : new Rational(num, 10n ** BigInt(-power));
    }
    throw new C3LError(`not a number: ${String(value)}`);
  }

  plus(other) {
    const o = Rational.from(other);
    return new Rational(this.num * o.den + o.num * this.den, this.den * o.den);
  }

  times(other) {
    const o = Rational.from(other);
    return new Rational(this.num * o.num, this.den * o.den);
  }

  dividedBy(other) {
    const o = Rational.from(other);
    if (o.num === 0n) throw new C3LError("division by zero");
    return new Rational(this.num * o.den, this.den * o.num);
  }

  /** -1, 0 or 1. */
  compare(other) {
    const o = Rational.from(other);
    const l = this.num * o.den;
    const r = o.num * this.den;
    return l < r ? -1 : l > r ? 1 : 0;
  }

  equals(other) {
    return this.compare(other) === 0;
  }

  /** Round to the nearest integer (a BigInt), with exact halves going up. */
  roundHalfUp() {
    return floorDiv(2n * this.num + this.den, 2n * this.den);
  }

  /** Format with a fixed count of decimals, rounding half up. */
  toFixed(places) {
    return toFixed(this, places);
  }

  /** "numerator/denominator", always with a denominator, so 5 is "5/1". */
  toString() {
    return `${this.num}/${this.den}`;
  }
}

/** Round to the nearest integer, with exact halves going up. Returns a Number. */
export function roundHalfUp(value) {
  return Number(Rational.from(value).roundHalfUp());
}

/** Format a number with a fixed count of decimals, rounding half up. */
export function toFixed(value, places) {
  if (!Number.isInteger(places) || places < 0) throw new C3LError("places must be 0 or more");
  const scaled = Rational.from(value).times(new Rational(10n ** BigInt(places))).roundHalfUp();
  const sign = scaled < 0n ? "-" : "";
  const digits = (scaled < 0n ? -scaled : scaled).toString().padStart(places + 1, "0");
  if (places === 0) return sign + digits;
  return `${sign}${digits.slice(0, -places)}.${digits.slice(-places)}`;
}

/** True if score is an integer from 1 to 350 (a Number or a BigInt). */
export function isValid(score) {
  if (typeof score === "bigint") return score >= BigInt(MIN_SCORE) && score <= BigInt(MAX_SCORE);
  return typeof score === "number" && Number.isInteger(score) && score >= MIN_SCORE && score <= MAX_SCORE;
}

/** Return score unchanged if it is a valid C3L score, else throw C3LError. */
export function validate(score) {
  if (!isValid(score)) {
    throw new C3LError(`not a valid C3L score (integer 1 to 350): ${String(score)}`);
  }
  return score;
}

/** Name of the band a score falls in. */
export function band(score) {
  const n = Number(validate(score));
  return BANDS[Math.ceil(n / BAND_WIDTH) - 1];
}

/** Lowest and highest score of a band, both inclusive. */
export function bandRange(name) {
  const index = BANDS.indexOf(name);
  if (index < 0) throw new C3LError(`not a band: ${JSON.stringify(name)}`);
  return [index * BAND_WIDTH + 1, (index + 1) * BAND_WIDTH];
}

/** Serialize a score as "<score>/350". */
export function serialize(score) {
  return `${validate(score)}/${MAX_SCORE}`;
}

/** Parse a serialized C3L score, step by step as the spec's algorithm does. Returns a Number. */
export function parse(text) {
  if (typeof text !== "string") throw new C3LError(`not a string: ${String(text)}`);
  const parts = text.split("/");
  if (parts.length !== 2) throw new C3LError(`expected exactly one '/': ${JSON.stringify(text)}`);
  const [numerator, denominator] = parts;
  if (denominator !== "350") throw new C3LError(`denominator must be exactly '350': ${JSON.stringify(text)}`);
  if (numerator === "" || !/^[0-9]+$/.test(numerator)) {
    throw new C3LError(`numerator must be ASCII digits only: ${JSON.stringify(text)}`);
  }
  if (numerator[0] === "0") throw new C3LError(`numerator must not be 0 or start with 0: ${JSON.stringify(text)}`);
  if (numerator.length > 3) throw new C3LError(`numerator is too long: ${JSON.stringify(text)}`);
  const value = Number(numerator);
  if (value > MAX_SCORE) throw new C3LError(`numerator is over 350: ${JSON.stringify(text)}`);
  return value;
}

/** Mean of one or more scores, rounded half up to a whole C3L score. */
export function aggregate(scores) {
  const list = Array.from(scores, validate);
  if (list.length === 0) throw new C3LError("cannot aggregate an empty list of scores");
  const sum = list.reduce((acc, s) => acc + BigInt(s), 0n);
  return Number(new Rational(sum, BigInt(list.length)).roundHalfUp());
}

function maximum(max) {
  const m = Rational.from(max);
  if (m.num <= 0n) throw new C3LError(`scale maximum must be greater than 0: ${String(max)}`);
  return m;
}

/** Convert a score to a scale with the given maximum. Exact, not rounded. Returns a Rational. */
export function toScale(score, max) {
  const m = maximum(max);
  return new Rational(BigInt(validate(score)), BigInt(MAX_SCORE)).times(m);
}

/**
 * Convert a value S on a scale with maximum M to a C3L score: W = 350 * (S / M), rounded half up,
 * with a floor of 1. Pass decimal strings so that no binary float is involved.
 */
export function fromScale(value, max) {
  const m = maximum(max);
  const s = Rational.from(value);
  if (s.num < 0n || s.compare(m) > 0) {
    throw new C3LError(`value ${String(value)} is outside 0 to ${String(max)}`);
  }
  const w = Number(s.times(BigInt(MAX_SCORE)).dividedBy(m).roundHalfUp());
  return Math.max(MIN_SCORE, w);
}

/** 5-star value in half-star steps (0, 0.5, ... 5.0). Returns a Rational. */
export function halfStars(score) {
  return new Rational(toScale(score, 5).times(2n).roundHalfUp(), 2n);
}

/** 5-star value in quarter-star steps, clamped to 0.25 through 5.00. Returns a Rational. */
export function quarterStars(score) {
  const rounded = new Rational(toScale(score, 5).times(4n).roundHalfUp(), 4n);
  const low = new Rational(1n, 4n);
  const high = new Rational(5n);
  return rounded.compare(low) < 0 ? low : rounded.compare(high) > 0 ? high : rounded;
}

/** 10-point value with one decimal, such as 7.6. Returns a Rational. */
export function tenPoint(score) {
  return new Rational(toScale(score, 10).times(10n).roundHalfUp(), 10n);
}

/** 100-point value as an integer, such as 76. Returns a Number. */
export function hundredPoint(score) {
  return Number(toScale(score, 100).roundHalfUp());
}
