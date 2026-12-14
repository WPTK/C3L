// Type declarations for c3l.js. Copyright (c) WPTK. MIT license.

export const MIN_SCORE: 1;
export const MAX_SCORE: 350;
export const BAND_WIDTH: 70;
export const BANDS: readonly ["Poor", "Fair", "Average", "Good", "Excellent"];

export type BandName = (typeof BANDS)[number];

/** A score or other whole value: a Number or a BigInt. */
export type Integer = number | bigint;

/**
 * An input number: a decimal string such as "7.5" (preferred, always exact), a BigInt, a Number
 * (read through its shortest decimal form, so 0.1 means 1/10) or a Rational.
 */
export type NumberInput = string | number | bigint | Rational;

/** Raised for anything that is not a valid C3L score, string or input. */
export class C3LError extends Error {
  constructor(message: string);
  readonly name: "C3LError";
}

/** An exact rational number num/den, in lowest terms, with den > 0. */
export class Rational {
  constructor(num: bigint, den?: bigint);
  static from(value: NumberInput): Rational;
  readonly num: bigint;
  readonly den: bigint;
  plus(other: NumberInput): Rational;
  times(other: NumberInput): Rational;
  dividedBy(other: NumberInput): Rational;
  /** -1, 0 or 1. */
  compare(other: NumberInput): -1 | 0 | 1;
  equals(other: NumberInput): boolean;
  /** Round to the nearest integer, with exact halves going up. */
  roundHalfUp(): bigint;
  /** Format with a fixed count of decimals, rounding half up. */
  toFixed(places: number): string;
  /** "numerator/denominator", always with a denominator, so 5 is "5/1". */
  toString(): string;
}

export function roundHalfUp(value: NumberInput): number;
export function toFixed(value: NumberInput, places: number): string;
export function isValid(score: unknown): score is Integer;
export function validate<T extends Integer>(score: T): T;
export function validate(score: unknown): never;
export function band(score: Integer): BandName;
export function bandRange(name: string): [number, number];
export function serialize(score: Integer): string;
export function parse(text: string): number;
export function aggregate(scores: Iterable<Integer>): number;
export function toScale(score: Integer, max: NumberInput): Rational;
export function fromScale(value: NumberInput, max: NumberInput): number;
export function halfStars(score: Integer): Rational;
export function quarterStars(score: Integer): Rational;
export function tenPoint(score: Integer): Rational;
export function hundredPoint(score: Integer): number;
