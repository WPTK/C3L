; C3L fact 5: no rounded display variant lands exactly on a half.
; Author: WPTK. License: MIT.
; A fraction a / b is exactly on a half when 2 a = 2 b k + b for some integer k.
; The four variants of a score w, as a / b:
;   quarter-star           4 w / 70
;   half-star              2 w / 70
;   10-point, one decimal  10 w / 35
;   100-point, integer     w / 3.5 = 2 w / 7
; Each equation is linear in w and k and has no integer solution at all, so these
; checks do not even need the range 1..350.
(declare-const w Int)
(declare-const k Int)
(define-fun on-half ((a Int) (b Int) (k Int)) Bool (= (* 2 a) (+ (* 2 b k) b)))

; expect: unsat
(push)
(assert (and (<= 1 w) (<= w 350) (on-half (* 4 w) 70 k)))
(check-sat)
(pop)

; expect: unsat
(push)
(assert (and (<= 1 w) (<= w 350) (on-half (* 2 w) 70 k)))
(check-sat)
(pop)

; expect: unsat
(push)
(assert (and (<= 1 w) (<= w 350) (on-half (* 10 w) 35 k)))
(check-sat)
(pop)

; expect: unsat
(push)
(assert (and (<= 1 w) (<= w 350) (on-half (* 2 w) 7 k)))
(check-sat)
(pop)

; non-vacuous: the predicate does fire on a real half, 3 / 2 = 1 + 1/2
; expect: sat
(push)
(assert (on-half 3 2 k))
(check-sat)
(pop)
