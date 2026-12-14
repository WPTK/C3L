// Replays every case in vectors/c3l-vectors.json against c3l.js.
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";

import * as c3l from "../c3l.js";

const url = new URL("../../../vectors/c3l-vectors.json", import.meta.url);
const DATA = JSON.parse(readFileSync(url, "utf8"));

let replayed = 0;

function expectError(fn, label) {
  assert.throws(fn, c3l.C3LError, label);
}

function check(section, fn) {
  test(section, () => {
    for (const c of DATA[section]) {
      fn(c, JSON.stringify(c));
      replayed += 1;
    }
  });
}

check("validate", (c, label) => {
  assert.equal(c3l.isValid(c.input), c.valid, label);
  if (c.valid) assert.equal(c3l.validate(c.input), c.input, label);
  else expectError(() => c3l.validate(c.input), label);
});

check("band", (c, label) => assert.equal(c3l.band(c.score), c.band, label));

check("parse", (c, label) => {
  if (c.error) expectError(() => c3l.parse(c.input), label);
  else assert.equal(c3l.parse(c.input), c.score, label);
});

check("serialize", (c, label) => {
  if (c.error) expectError(() => c3l.serialize(c.score), label);
  else assert.equal(c3l.serialize(c.score), c.text, label);
});

check("aggregate", (c, label) => {
  if (c.error) expectError(() => c3l.aggregate(c.scores), label);
  else assert.equal(c3l.aggregate(c.scores), c.score, label);
});

check("to_scale", (c, label) => {
  if (c.error) {
    expectError(() => c3l.toScale(c.score, c.max), label);
    return;
  }
  const r = c3l.toScale(c.score, c.max);
  assert.equal(r.toString(), c.exact, label);
  assert.equal(r.toFixed(2), c.fixed2, label);
});

check("from_scale", (c, label) => {
  if (c.error) expectError(() => c3l.fromScale(c.value, c.max), label);
  else assert.equal(c3l.fromScale(c.value, c.max), c.score, label);
});

check("rounded", (c, label) => {
  const w = c.score;
  assert.equal(c3l.halfStars(w).toFixed(1), c.half_stars, label);
  assert.equal(c3l.quarterStars(w).toFixed(2), c.quarter_stars, label);
  assert.equal(c3l.tenPoint(w).toFixed(1), c.ten_point, label);
  assert.equal(String(c3l.hundredPoint(w)), c.hundred_point, label);
});

test("every case was replayed", () => {
  const total = Object.values(DATA).reduce((n, v) => n + (Array.isArray(v) ? v.length : 0), 0);
  assert.equal(replayed, total);
  console.log(`replayed ${replayed} vectors`);
});

test("rounding is exact and half up", () => {
  assert.equal(c3l.roundHalfUp("2.5"), 3);
  assert.equal(c3l.roundHalfUp("-2.5"), -2);
  assert.equal(c3l.roundHalfUp("0.49999999999999999999"), 0);
  assert.equal(c3l.toFixed("0.125", 2), "0.13");
  assert.equal(c3l.toFixed("-0.125", 2), "-0.12");
  assert.equal(c3l.toFixed(0.1, 1), "0.1");
  assert.equal(c3l.fromScale("262.5", "350"), 263);
  assert.equal(c3l.fromScale("0.0001", "5"), 1);
  assert.equal(c3l.fromScale("1.7e1", "35"), 170);
});

test("bigint and Rational inputs", () => {
  assert.equal(c3l.serialize(267n), "267/350");
  assert.equal(c3l.toScale(350n, 5n).toString(), "5/1");
  assert.equal(c3l.toScale(1, c3l.Rational.from("5")).toString(), "1/70");
  assert.deepEqual(c3l.bandRange("Good"), [211, 280]);
  expectError(() => c3l.bandRange("Great"));
  expectError(() => c3l.toFixed("1", -1));
  expectError(() => c3l.fromScale("1e5000", "5"));
});
