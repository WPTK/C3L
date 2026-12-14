; C3L fact 7: the quarter-star round trip. Author: WPTK. License: MIT.
; q(w)    = min(20, max(1, round(4 w / 70)))   round(a / b) = (2 a + b) div (2 b)
; back(q) = max(1, round(350 q / 20))          = max(1, (700 q + 20) div 40)
; rt(w)   = back(q(w))
; band(x) = (x + 69) div 70
(define-fun qraw ((w Int)) Int (div (+ (* 8 w) 70) 140))
(define-fun q ((w Int)) Int
  (let ((r (qraw w))) (ite (< r 1) 1 (ite (> r 20) 20 r))))
(define-fun back ((q Int)) Int
  (let ((r (div (+ (* 700 q) 20) 40))) (ite (< r 1) 1 r)))
(define-fun rt ((w Int)) Int (back (q w)))
(define-fun band ((x Int)) Int (div (+ x 69) 70))
(define-fun changed-set ((w Int)) Bool
  (or (and (<= 71 w) (<= w 78)) (and (<= 141 w) (<= w 148))
      (and (<= 211 w) (<= w 218)) (and (<= 281 w) (<= w 288))))
(declare-const w Int)

; the round trip returns a valid score
; expect: unsat
(push)
(assert (and (<= 1 w) (<= w 350) (or (< (rt w) 1) (> (rt w) 350))))
(check-sat)
(pop)

; the band changes exactly for 71-78, 141-148, 211-218, 281-288 (32 scores)
; expect: unsat
(push)
(assert (and (<= 1 w) (<= w 350)
             (not (= (not (= (band (rt w)) (band w))) (changed-set w)))))
(check-sat)
(pop)

; whenever the band changes, it moves to the band below
; expect: unsat
(push)
(assert (and (<= 1 w) (<= w 350)
             (not (= (band (rt w)) (band w)))
             (not (= (band (rt w)) (- (band w) 1)))))
(check-sat)
(pop)

; the band never moves by more than one
; expect: unsat
(push)
(assert (and (<= 1 w) (<= w 350)
             (or (> (- (band (rt w)) (band w)) 1) (< (- (band (rt w)) (band w)) (- 1)))))
(check-sat)
(pop)

; the quarter units are kept: q(rt(w)) = q(w)
; expect: unsat
(push)
(assert (and (<= 1 w) (<= w 350) (not (= (q (rt w)) (q w)))))
(check-sat)
(pop)

; the naive claim "the round trip keeps the band" has a counterexample
; expect: sat
(push)
(assert (and (<= 1 w) (<= w 350) (not (= (band (rt w)) (band w)))))
(check-sat)
(pop)

; the counterexample 71 returns 70, which is one band lower
; expect: unsat
(push)
(assert (not (and (= (rt 71) 70) (= (band 71) 2) (= (band 70) 1))))
(check-sat)
(pop)
