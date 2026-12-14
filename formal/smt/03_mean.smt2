; C3L fact 3: the rounded mean of valid scores is a valid score.
; Author: WPTK. License: MIT.
; The mean of n scores is s / n, where n >= 1 and every score is 1..350, so
; n <= s <= 350 n. Round half up of s / n is the integer r with
; 2 n r <= 2 s + n < 2 n (r + 1). The claim is for EVERY n >= 1 and every s in
; that range, so it covers a list of any length (the sum of a list is such an s).
(declare-const s Int)
(declare-const n Int)
(declare-const r Int)
(define-fun is-rdiv ((s Int) (n Int) (r Int)) Bool
  (and (<= (* 2 n r) (+ (* 2 s) n)) (< (+ (* 2 s) n) (* 2 n (+ r 1)))))

; expect: unsat
(push)
(assert (and (>= n 1) (<= n s) (<= s (* 350 n)) (is-rdiv s n r)
             (or (< r 1) (> r 350))))
(check-sat)
(pop)

; the same, written with div: (2 s + n) div (2 n) is between 1 and 350
; expect: unsat
(push)
(assert (and (>= n 1) (<= n s) (<= s (* 350 n))
             (or (< (div (+ (* 2 s) n) (* 2 n)) 1)
                 (> (div (+ (* 2 s) n) (* 2 n)) 350))))
(check-sat)
(pop)

; two scores: the mean is (a + b + 1) div 2, in 1..350
; expect: unsat
(push)
(declare-const a Int)
(declare-const b Int)
(assert (and (<= 1 a) (<= a 350) (<= 1 b) (<= b 350)
             (or (< (div (+ a b 1) 2) 1) (> (div (+ a b 1) 2) 350))))
(check-sat)
(pop)

; examples: the mean of 1 and 350 rounds up to 176, the mean of 350 and 350 is 350
; expect: unsat
(push)
(assert (not (and (= (div (+ 1 350 1) 2) 176) (= (div (+ 350 350 1) 2) 350))))
(check-sat)
(pop)

; non-vacuous: three scores of 350 give a mean of 350
; expect: sat
(push)
(assert (and (= n 3) (= s 1050) (is-rdiv s n r) (= r 350)))
(check-sat)
(pop)
