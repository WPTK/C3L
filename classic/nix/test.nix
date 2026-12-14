# Replays every case of vectors/c3l-vectors.json (except to_scale) against c3l.nix.
# Run: nix-instantiate --eval --strict --json classic/nix/test.nix
# Throws, and so exits non-zero, when any vector fails.
let
  c3l = import ./c3l.nix;
  vectors = builtins.fromJSON (builtins.readFile ../../vectors/c3l-vectors.json);

  # { ok = true; value = ...; } or { ok = false; }. deepSeq forces any throw inside the value.
  attempt = f:
    let r = builtins.tryEval (builtins.deepSeq f f); in
    if r.success then { ok = true; value = r.value; } else { ok = false; };

  # Replays one group. `expect` maps a case to its expected value, `run` maps a case to the result.
  check = name: cases: run: expect:
    let
      failed = builtins.filter
        (case:
          let got = attempt (run case); in
          if case ? error then got.ok else !got.ok || got.value != expect case)
        cases;
    in
    { inherit name; replayed = builtins.length cases; failures = builtins.length failed; };

  groups = [
    (check "validate" vectors.validate (c: c3l.isValid c.input) (c: c.valid))
    (check "band" vectors.band (c: c3l.band c.score) (c: c.band))
    (check "parse" vectors.parse (c: c3l.parse c.input) (c: c.score))
    (check "serialize" vectors.serialize (c: c3l.serialize c.score) (c: c.text))
    (check "aggregate" vectors.aggregate (c: c3l.aggregate c.scores) (c: c.score))
    (check "from_scale" vectors.from_scale (c: c3l.fromScale c.value c.max) (c: c.score))
    (check "half_stars" vectors.rounded (c: c3l.halfText (c3l.halfSteps c.score)) (c: c.half_stars))
    (check "quarter_stars" vectors.rounded (c: c3l.quarterText (c3l.quarterSteps c.score)) (c: c.quarter_stars))
    (check "ten_point" vectors.rounded (c: c3l.tenText (c3l.tenths c.score)) (c: c.ten_point))
    (check "hundred_point" vectors.rounded (c: toString (c3l.hundredPoint c.score)) (c: c.hundred_point))
  ];

  replayed = builtins.foldl' (a: g: a + g.replayed) 0 groups;
  failures = builtins.foldl' (a: g: a + g.failures) 0 groups;
  summary = "c3l nix: ${toString replayed} vectors replayed, ${toString failures} failed";
in
if failures == 0 then { inherit summary groups; } else throw "${summary}: ${builtins.toJSON groups}"
