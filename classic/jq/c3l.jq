# C3L, the 350-point rating scale, as a jq library.
# Every rounding is round half up in integer arithmetic: round_half_up(a/b) = floor((2a + b) / (2b)).
# jq numbers are IEEE doubles; every intermediate value here is an integer far below 2^53.
# An invalid input stops the filter with error(); wrap a call in try to catch it.

def bands: ["Poor", "Fair", "Average", "Good", "Excellent"];

def rhu($a; $b): ((2 * $a + $b) / (2 * $b)) | floor;

def digits_value: reduce explode[] as $c (0; . * 10 + $c - 48);

def is_valid: type == "number" and . == floor and . >= 1 and . <= 350;

def validate:
  if is_valid then . else error("not a valid C3L score: \(tojson)") end;

def band_number: validate | ((. + 69) / 70 | floor);

def band: bands[band_number - 1];

def serialize: validate | "\(.)/350";

# Strict parser: exactly one "/", denominator exactly "350", numerator 1 to 3 ASCII digits,
# no leading zero, 1 to 350.
def parse:
  if type != "string" then error("not a string")
  else
    split("/") as $parts
    | if ($parts | length) != 2 then error("expected exactly one /")
      elif $parts[1] != "350" then error("denominator must be 350")
      else
        ($parts[0] | explode) as $n
        | if ($n | length) < 1 or ($n | length) > 3 then error("numerator needs 1 to 3 digits")
          elif $n[0] == 48 then error("numerator must not start with 0")
          elif $n | any(. < 48 or . > 57) then error("numerator must be ASCII digits")
          else ($parts[0] | digits_value) | if . > 350 then error("numerator over 350") else . end
          end
      end
  end;

# Mean of an array of scores, rounded half up.
def aggregate:
  if type != "array" or length == 0 then error("need at least one score")
  else (map(validate) | add) as $sum | rhu($sum; length)
  end;

# "-0.25" -> {units: -25, places: 2}
def decimal:
  startswith("-") as $negative
  | ltrimstr("-") | split(".") as $p
  | ($p[1] // "") as $fraction
  | {units: (($p[0] + $fraction | digits_value) * (if $negative then -1 else 1 end)),
     places: ($fraction | length)};

def pow10: . as $n | reduce range(0; $n) as $i (1; . * 10);

# Value S = value_units / 10^value_places on a scale with maximum M = max_units / 10^max_places.
# W = max(1, round_half_up(350 * S / M)), for M > 0 and 0 <= S <= M.
def from_scale_units($vu; $vp; $mu; $mp):
  if $mu <= 0 then error("scale maximum must be greater than 0")
  else
    ($vu * ($mp | pow10)) as $s
    | ($mu * ($vp | pow10)) as $m
    | if $vu < 0 or $s > $m then error("value outside the scale")
      else [1, rhu(350 * $s; $m)] | max
      end
  end;

# Value and maximum as decimal strings, such as from_scale("7.5"; "10").
def from_scale($value; $max):
  ($value | decimal) as $v | ($max | decimal) as $m
  | from_scale_units($v.units; $v.places; $m.units; $m.places);

# The four rounded variants, in whole steps.
def half_steps: validate | rhu(2 * .; 70);
def quarter_steps: validate | rhu(4 * .; 70) | [1, ., 20] | sort | .[1];
def tenths: validate | rhu(10 * .; 35);
def hundred_point: validate | rhu(2 * .; 7);

def pad2: tostring | if length < 2 then "0" + . else . end;

# Steps as text: 5 half steps is "2.5", 17 quarter steps is "4.25", 76 tenths is "7.6".
def half_text: "\(. / 2 | floor).\(. % 2 * 5)";
def quarter_text: "\(. / 4 | floor).\(. % 4 * 25 | pad2)";
def ten_text: "\(. / 10 | floor).\(. % 10)";
