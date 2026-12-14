;; C3L, the 350-point rating scale, as WebAssembly text.
;;
;; Integer operations only. Every rounding is round half up in integer arithmetic:
;; round_half_up(a / b) = (2a + b) / (2b) for a >= 0 and b > 0.
;; An invalid input returns -1 (-1 is never a valid result of any operation).
;; Parsing and serializing text are not included.
(module
  ;; Round half up of (k * x) / d, for x >= 0, as an i32.
  (func $steps (param $x i32) (param $k i32) (param $d i32) (result i32)
    (i32.div_u
      (i32.add (i32.mul (i32.mul (i32.const 2) (local.get $k)) (local.get $x)) (local.get $d))
      (i32.mul (i32.const 2) (local.get $d))))

  ;; 1 if x is an integer from 1 to 350, else 0.
  (func $valid (export "valid") (param $x i32) (result i32)
    (i32.and
      (i32.ge_s (local.get $x) (i32.const 1))
      (i32.le_s (local.get $x) (i32.const 350))))

  ;; Band number, ceil(w / 70): 1 for Poor to 5 for Excellent.
  (func (export "band") (param $w i32) (result i32)
    (if (result i32) (call $valid (local.get $w))
      (then (i32.div_u (i32.add (local.get $w) (i32.const 69)) (i32.const 70)))
      (else (i32.const -1))))

  ;; Half-star steps (0.5 star each): round_half_up(2w / 70).
  (func (export "half_steps") (param $w i32) (result i32)
    (if (result i32) (call $valid (local.get $w))
      (then (call $steps (local.get $w) (i32.const 2) (i32.const 70)))
      (else (i32.const -1))))

  ;; Quarter-star steps (0.25 star each): round_half_up(4w / 70), clamped to 1 through 20.
  (func (export "quarter_steps") (param $w i32) (result i32)
    (local $q i32)
    (if (result i32) (call $valid (local.get $w))
      (then
        (local.set $q (call $steps (local.get $w) (i32.const 4) (i32.const 70)))
        (if (i32.lt_u (local.get $q) (i32.const 1)) (then (local.set $q (i32.const 1))))
        (if (i32.gt_u (local.get $q) (i32.const 20)) (then (local.set $q (i32.const 20))))
        (local.get $q))
      (else (i32.const -1))))

  ;; Tenths on the 10-point scale: round_half_up(10w / 35).
  (func (export "tenths") (param $w i32) (result i32)
    (if (result i32) (call $valid (local.get $w))
      (then (call $steps (local.get $w) (i32.const 10) (i32.const 35)))
      (else (i32.const -1))))

  ;; Integer 100-point value: round_half_up(2w / 7).
  (func (export "hundred_point") (param $w i32) (result i32)
    (if (result i32) (call $valid (local.get $w))
      (then (call $steps (local.get $w) (i32.const 2) (i32.const 7)))
      (else (i32.const -1))))

  ;; Mean of two scores, rounded half up: (a + b + 1) / 2.
  (func (export "mean2") (param $a i32) (param $b i32) (result i32)
    (if (result i32)
      (i32.and (call $valid (local.get $a)) (call $valid (local.get $b)))
      (then
        (i32.div_u
          (i32.add (i32.add (local.get $a) (local.get $b)) (i32.const 1))
          (i32.const 2)))
      (else (i32.const -1))))

  ;; Score for the value s on a scale 0 to m, both integers:
  ;; max(1, round_half_up(350 * s / m)), for m > 0 and 0 <= s <= m.
  ;; Values with decimals are not included.
  (func (export "from_scale") (param $s i64) (param $m i64) (result i32)
    (local $w i64)
    (if (result i32)
      (i32.or
        (i64.le_s (local.get $m) (i64.const 0))
        (i32.or (i64.lt_s (local.get $s) (i64.const 0)) (i64.gt_s (local.get $s) (local.get $m))))
      (then (i32.const -1))
      (else
        (local.set $w
          (i64.div_u
            (i64.add (i64.mul (i64.const 700) (local.get $s)) (local.get $m))
            (i64.mul (i64.const 2) (local.get $m))))
        (if (i64.lt_u (local.get $w) (i64.const 1)) (then (local.set $w (i64.const 1))))
        (i32.wrap_i64 (local.get $w)))))
)
