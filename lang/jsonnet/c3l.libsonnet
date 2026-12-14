// C3L, a 350-point rating scale, in Jsonnet. Maintained by WPTK, MIT license.
// Spec: https://wptk.github.io/C3L/spec/
//
// All arithmetic is integer arithmetic. "Round" is round half up,
// round(a/b) = floor((2a + b) / (2b)). A function that rejects its input
// returns null. assertScore and assertSerialized stop evaluation instead.
local minScore = 1;
local maxScore = 350;

// Each band and the scores in it, both ends included.
local bandRanges = [
  { name: 'Poor', min: 1, max: 70 },
  { name: 'Fair', min: 71, max: 140 },
  { name: 'Average', min: 141, max: 210 },
  { name: 'Good', min: 211, max: 280 },
  { name: 'Excellent', min: 281, max: 350 },
];

// Whole-number quotient of two positive integers.
local idiv(a, b) = (a - (a % b)) / b;

// Round half up: floor((2a + b) / (2b)).
local roundHalfUp(a, b) = idiv(2 * a + b, 2 * b);

// True if x is an integer from 1 to 350. Any other value, of any type, is false.
local isValid(x) =
  std.type(x) == 'number' && x == std.floor(x) && x >= minScore && x <= maxScore;

// True if text is "N/350" with N from 1 to 350, no whitespace. Jsonnet has no
// regular expressions, so this follows the parse algorithm of the spec: one
// "/", the denominator exactly "350", a numerator of 1 to 3 ASCII digits that
// does not start with 0, and a value of at most 350.
local digits = std.stringChars('0123456789');
local isSerialized(text) =
  std.type(text) == 'string'
  && std.length(std.findSubstr('/', text)) == 1
  && local parts = std.split(text, '/');
     local numerator = parts[0];
     parts[1] == std.toString(maxScore)
     && std.length(numerator) >= 1
     && std.length(numerator) <= 3
     && numerator[0] != '0'
     && std.all([std.member(digits, c) for c in std.stringChars(numerator)])
     && std.parseInt(numerator) <= maxScore;

local pad2(n) = if n < 10 then '0' + n else '' + n;

{
  minScore: minScore,
  maxScore: maxScore,
  bandRanges: bandRanges,

  isValid: isValid,
  isSerialized: isSerialized,

  // Returns the score, or stops evaluation with an error.
  assertScore(x):: assert isValid(x) : 'not a C3L score (integer 1 to 350): ' + std.toString(x); x,

  // Returns the text, or stops evaluation with an error.
  assertSerialized(text)::
    assert isSerialized(text) : 'not a serialized C3L score: ' + std.toString(text); text,

  // The band of a score, or null.
  band(x):: if isValid(x) then [r.name for r in bandRanges if x >= r.min && x <= r.max][0] else null,

  // "<score>/350", or null.
  serialize(x):: if isValid(x) then '%d/%d' % [x, maxScore] else null,

  // The score in a serialized score, or null.
  parse(text):: if isSerialized(text) then std.parseInt(std.split(text, '/')[0]) else null,

  // Mean of one or more scores, rounded half up, or null.
  aggregate(scores)::
    if std.type(scores) == 'array' && std.length(scores) > 0 && std.all([isValid(s) for s in scores])
    then roundHalfUp(std.foldl(function(a, b) a + b, scores, 0), std.length(scores))
    else null,

  // 5-star value in half-star steps, one decimal.
  halfStars(score)::
    local units = roundHalfUp(10 * score, maxScore);
    '%d.%d' % [idiv(units * 5, 10), (units * 5) % 10],

  // 5-star value in quarter-star steps, from 0.25 to 5.00, two decimals.
  quarterStars(score)::
    local units = std.min(20, std.max(1, roundHalfUp(20 * score, maxScore)));
    '%d.%s' % [idiv(units * 25, 100), pad2((units * 25) % 100)],

  // 10-point value, one decimal.
  tenPoint(score)::
    local tenths = roundHalfUp(100 * score, maxScore);
    '%d.%d' % [idiv(tenths, 10), tenths % 10],

  // 100-point value, a whole number.
  hundredPoint(score):: '%d' % roundHalfUp(100 * score, maxScore),
}
