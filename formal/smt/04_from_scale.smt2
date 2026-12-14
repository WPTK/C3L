; C3L fact 4: from_scale always gives a valid score. Author: WPTK. License: MIT.
; W = max(1, round(350 S / M)) for 0 <= S <= M and M > 0, where round(x / y) is
; (2 x + y) div (2 y). The claim is for EVERY M > 0, not a finite range of M.
(declare-const S Int)
(declare-const M Int)
(declare-const r Int)
(define-fun fs ((S Int) (M Int)) Int
  (let ((q (div (+ (* 700 S) M) (* 2 M)))) (ite (< q 1) 1 q)))

; expect: unsat
(push)
(assert (and (> M 0) (<= 0 S) (<= S M)
             (or (< (fs S M) 1) (> (fs S M) 350))))
(check-sat)
(pop)

; the same without div: r is the rounded value
; expect: unsat
(push)
(assert (and (> M 0) (<= 0 S) (<= S M)
             (<= (* 2 M r) (+ (* 700 S) M)) (< (+ (* 700 S) M) (* 2 M (+ r 1)))
             (> r 350)))
(check-sat)
(pop)

; the floor of 1 is needed: S = 0 rounds to 0 before the floor
; expect: sat
(push)
(assert (and (> M 0) (= S 0) (= (div (+ (* 700 S) M) (* 2 M)) 0)))
(check-sat)
(pop)

; S = M gives exactly 350 and S = 0 gives exactly 1
; expect: unsat
(push)
(assert (and (> M 0) (or (not (= (fs M M) 350)) (not (= (fs 0 M) 1)))))
(check-sat)
(pop)
