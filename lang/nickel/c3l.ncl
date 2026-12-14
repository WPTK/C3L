# C3L, a 350-point rating scale, in Nickel. Maintained by WPTK, MIT license.
# Spec: https://wptk.github.io/C3L/spec/
#
# All arithmetic is exact (Nickel numbers are rationals). "Round" is round half
# up, round(a/b) = floor((2a + b) / (2b)). A function that rejects its input
# returns null.
{
  min_score = 1,
  max_score = 350,
  serialized_pattern = "^([1-9]|[1-9][0-9]|[12][0-9][0-9]|3[0-4][0-9]|350)/350$",

  # Each band and the scores in it, both ends included.
  band_ranges = [
    { name = "Poor", min = 1, max = 70 },
    { name = "Fair", min = 71, max = 140 },
    { name = "Average", min = 141, max = 210 },
    { name = "Good", min = 211, max = 280 },
    { name = "Excellent", min = 281, max = 350 },
  ],

  # True if x is an integer from 1 to 350. Any other value, of any type, is false.
  is_valid = fun x =>
    std.is_number x && std.number.is_integer x && x >= min_score && x <= max_score,

  round_half_up = fun a b => std.number.floor ((2 * a + b) / (2 * b)),

  digits = fun n => std.to_string n,
  two_digits = fun n => if n < 10 then "0%{digits n}" else digits n,

  Score = std.contract.from_predicate is_valid,
  Serialized =
    std.contract.from_predicate (fun s => std.is_string s && std.string.is_match serialized_pattern s),
  Band = [| 'Poor, 'Fair, 'Average, 'Good, 'Excellent |],

  band = fun x =>
    if is_valid x then
      (std.array.filter (fun r => x >= r.min && x <= r.max) band_ranges |> std.array.first).name
    else
      null,

  serialize = fun x => if is_valid x then "%{digits x}/%{digits max_score}" else null,

  parse = fun text =>
    if std.is_string text && std.string.is_match serialized_pattern text then
      std.string.to_number (std.array.first (std.string.split "/" text))
    else
      null,

  # Mean of one or more scores, rounded half up.
  aggregate = fun scores =>
    if std.is_array scores && std.array.length scores > 0 && std.array.all is_valid scores then
      round_half_up (std.array.fold_left (fun a b => a + b) 0 scores) (std.array.length scores)
    else
      null,

  # 5-star value in half-star steps, one decimal.
  half_stars = fun score =>
    let units = round_half_up (10 * score) max_score in
    "%{digits (std.number.floor (units * 5 / 10))}.%{digits (units * 5 % 10)}",

  # 5-star value in quarter-star steps, from 0.25 to 5.00, two decimals.
  quarter_stars = fun score =>
    let units = round_half_up (20 * score) max_score in
    let units = if units < 1 then 1 else if units > 20 then 20 else units in
    "%{digits (std.number.floor (units * 25 / 100))}.%{two_digits (units * 25 % 100)}",

  # 10-point value, one decimal.
  ten_point = fun score =>
    let tenths = round_half_up (100 * score) max_score in
    "%{digits (std.number.floor (tenths / 10))}.%{digits (tenths % 10)}",

  # 100-point value, a whole number.
  hundred_point = fun score => digits (round_half_up (100 * score) max_score),
}
