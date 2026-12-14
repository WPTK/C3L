; C3L fact 1: bands. Author: WPTK. License: MIT.
; Each check asserts the NEGATION of a claim over the scores 1..350, so the
; expected answer is unsat. The final check (sat) shows the model is not vacuous.
; band(w) = ceil(w / 70) = (w + 69) div 70
(define-fun band ((w Int)) Int (div (+ w 69) 70))
; band b holds the scores (b - 1) * 70 + 1 up to b * 70
(define-fun inband ((w Int) (b Int)) Bool
  (and (<= 1 b) (<= b 5) (< (* (- b 1) 70) w) (<= w (* b 70))))
(define-fun count-bands ((w Int)) Int
  (+ (ite (inband w 1) 1 0) (ite (inband w 2) 1 0) (ite (inband w 3) 1 0)
     (ite (inband w 4) 1 0) (ite (inband w 5) 1 0)))
(declare-const w Int)

; every score is in exactly one band
; expect: unsat
(push)
(assert (and (<= 1 w) (<= w 350) (not (= (count-bands w) 1))))
(check-sat)
(pop)

; and band(w) names that band
; expect: unsat
(push)
(assert (and (<= 1 w) (<= w 350) (not (inband w (band w)))))
(check-sat)
(pop)

; the band number is always 1..5
; expect: unsat
(push)
(assert (and (<= 1 w) (<= w 350) (or (< (band w) 1) (> (band w) 5))))
(check-sat)
(pop)

; boundaries 70/71, 140/141, 210/211, 280/281
; expect: unsat
(push)
(assert (not (and (= (band 1) 1) (= (band 70) 1) (= (band 71) 2) (= (band 140) 2)
                  (= (band 141) 3) (= (band 210) 3) (= (band 211) 4)
                  (= (band 280) 4) (= (band 281) 5) (= (band 350) 5))))
(check-sat)
(pop)

; 0 and 351 are in no band
; expect: unsat
(push)
(assert (or (= (count-bands 0) 1) (= (count-bands 351) 1)))
(check-sat)
(pop)

; non-vacuous: a score in band 3 exists
; expect: sat
(push)
(assert (and (<= 1 w) (<= w 350) (= (band w) 3)))
(check-sat)
(pop)
