; C3L fact 6: quarter-star units and the clamp. Author: WPTK. License: MIT.
; q_raw(w) = round(4 w / 70) = (8 w + 70) div 140
; q(w)     = min(20, max(1, q_raw(w)))
(define-fun qraw ((w Int)) Int (div (+ (* 8 w) 70) 140))
(define-fun q ((w Int)) Int
  (let ((r (qraw w))) (ite (< r 1) 1 (ite (> r 20) 20 r))))
(declare-const w Int)

; the clamp changes the result exactly for the scores 1..8
; expect: unsat
(push)
(assert (and (<= 1 w) (<= w 350)
             (not (= (not (= (q w) (qraw w))) (<= w 8)))))
(check-sat)
(pop)

; quarter units are 1..20
; expect: unsat
(push)
(assert (and (<= 1 w) (<= w 350) (or (< (q w) 1) (> (q w) 20))))
(check-sat)
(pop)

; the raw value never exceeds 20, so only the lower clamp is ever active
; expect: unsat
(push)
(assert (and (<= 1 w) (<= w 350) (> (qraw w) 20)))
(check-sat)
(pop)

; the raw value is 0 exactly for the scores 1..8
; expect: unsat
(push)
(assert (and (<= 1 w) (<= w 350)
             (not (= (= (qraw w) 0) (<= w 8)))))
(check-sat)
(pop)

; non-vacuous: score 8 is clamped from 0 to 1
; expect: sat
(push)
(assert (and (= w 8) (= (qraw w) 0) (= (q w) 1)))
(check-sat)
(pop)
