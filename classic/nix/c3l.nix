# C3L, the 350-point rating scale, as pure Nix functions.
# Every rounding is round half up in integer arithmetic: round_half_up(a/b) = (2a + b) / (2b),
# where Nix integer division truncates and every operand is non-negative.
# An invalid input is a throw; test with builtins.tryEval.
let
  bands = [ "Poor" "Fair" "Average" "Good" "Excellent" ];

  rhu = a: b: (2 * a + b) / (2 * b);

  isValid = x: builtins.isInt x && x >= 1 && x <= 350;

  validate = x: if isValid x then x else throw "not a valid C3L score";

  bandNumber = x: (validate x + 69) / 70;

  band = x: builtins.elemAt bands (bandNumber x - 1);

  serialize = x: "${toString (validate x)}/350";

  # Strict parser: exactly one "/", denominator exactly "350", numerator 1 to 3 ASCII digits,
  # no leading zero, 1 to 350.
  parse = text:
    let
      parts = if builtins.isString text then builtins.split "/" text else throw "not a string";
      numerator = builtins.elemAt parts 0;
      digits = builtins.stringLength numerator;
      value = builtins.fromJSON numerator;
    in
    if builtins.length parts != 3 then throw "expected exactly one /"
    else if builtins.elemAt parts 2 != "350" then throw "denominator must be 350"
    else if digits < 1 || digits > 3 then throw "numerator needs 1 to 3 digits"
    else if builtins.match "[0-9]+" numerator == null then throw "numerator must be ASCII digits"
    else if builtins.substring 0 1 numerator == "0" then throw "numerator must not start with 0"
    else if value > 350 then throw "numerator over 350"
    else value;

  # Mean of a list of scores, rounded half up.
  aggregate = scores:
    if !builtins.isList scores || scores == [ ] then throw "need at least one score"
    else rhu (builtins.foldl' (a: b: a + b) 0 (map validate scores)) (builtins.length scores);

  digitValue = c: builtins.fromJSON c;

  # "-0.25" -> { units = -25; places = 2; }
  decimal = text:
    let
      negative = builtins.substring 0 1 text == "-";
      body = if negative then builtins.substring 1 (builtins.stringLength text) text else text;
      m = builtins.match "([0-9]*)\\.?([0-9]*)" body;
      whole = builtins.elemAt m 0;
      fraction = builtins.elemAt m 1;
      digits = whole + fraction;
      units = builtins.foldl' (acc: c: acc * 10 + digitValue c) 0
        (builtins.genList (i: builtins.substring i 1 digits) (builtins.stringLength digits));
    in
    { units = if negative then -units else units; places = builtins.stringLength fraction; };

  pow10 = n: if n == 0 then 1 else 10 * pow10 (n - 1);

  # Value S = valueUnits / 10^valuePlaces on a scale with maximum M = maxUnits / 10^maxPlaces.
  # W = max(1, round_half_up(350 * S / M)), for M > 0 and 0 <= S <= M.
  fromScaleUnits = valueUnits: valuePlaces: maxUnits: maxPlaces:
    let
      s = valueUnits * pow10 maxPlaces;
      m = maxUnits * pow10 valuePlaces;
    in
    if maxUnits <= 0 then throw "scale maximum must be greater than 0"
    else if valueUnits < 0 || s > m then throw "value outside the scale"
    else
      let w = rhu (350 * s) m; in if w < 1 then 1 else w;

  # Value and maximum as decimal strings, such as fromScale "7.5" "10".
  fromScale = value: max:
    let v = decimal value; m = decimal max; in
    fromScaleUnits v.units v.places m.units m.places;

  # The four rounded variants, in whole steps.
  halfSteps = w: rhu (2 * validate w) 70;
  quarterSteps = w:
    let q = rhu (4 * validate w) 70; in if q < 1 then 1 else if q > 20 then 20 else q;
  tenths = w: rhu (10 * validate w) 35;
  hundredPoint = w: rhu (2 * validate w) 7;

  pad2 = n: if n < 10 then "0${toString n}" else toString n;
in
{
  inherit bands rhu isValid validate bandNumber band serialize parse aggregate decimal
    fromScaleUnits fromScale halfSteps quarterSteps tenths hundredPoint;

  # Steps as text: 5 half steps is "2.5", 17 quarter steps is "4.25", 76 tenths is "7.6".
  halfText = n: "${toString (n / 2)}.${toString ((n - n / 2 * 2) * 5)}";
  quarterText = n: "${toString (n / 4)}.${pad2 ((n - n / 4 * 4) * 25)}";
  tenText = n: "${toString (n / 10)}.${toString (n - n / 10 * 10)}";
}
