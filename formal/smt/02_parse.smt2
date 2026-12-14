; C3L fact 2: parse after serialize is the identity. Author: WPTK. License: MIT.
; The text "<score>/350" is modelled by its numerator digits, most significant
; first, as (len, h, t, u): len = 1 means the digit u, len = 2 means t u, len = 3
; means h t u. The constant "/350" is the same for every score, so it is left out.
(define-fun slen ((w Int)) Int (ite (< w 10) 1 (ite (< w 100) 2 3)))
(define-fun sh ((w Int)) Int (div w 100))
(define-fun st ((w Int)) Int (mod (div w 10) 10))
(define-fun su ((w Int)) Int (mod w 10))
(define-fun pvalue ((len Int) (h Int) (t Int) (u Int)) Int
  (ite (= len 1) u (ite (= len 2) (+ (* 10 t) u) (+ (* 100 h) (* 10 t) u))))
(define-fun plead ((len Int) (h Int) (t Int) (u Int)) Int
  (ite (= len 1) u (ite (= len 2) t h)))
; parse rules: 1 to 3 digits, each 0..9, no leading zero, value 1..350
(define-fun pvalid ((len Int) (h Int) (t Int) (u Int)) Bool
  (and (<= 1 len) (<= len 3)
       (<= 0 h) (<= h 9) (<= 0 t) (<= t 9) (<= 0 u) (<= u 9)
       (not (= (plead len h t u) 0))
       (<= 1 (pvalue len h t u)) (<= (pvalue len h t u) 350)))
; the parsed value, or -1 when the digits are rejected
(define-fun parse ((len Int) (h Int) (t Int) (u Int)) Int
  (ite (pvalid len h t u) (pvalue len h t u) (- 1)))
(declare-const w Int)

; parse(serialize(w)) = w for every valid score
; expect: unsat
(push)
(assert (and (<= 1 w) (<= w 350)
             (not (= (parse (slen w) (sh w) (st w) (su w)) w))))
(check-sat)
(pop)

; serialize never writes a leading zero
; expect: unsat
(push)
(assert (and (<= 1 w) (<= w 350)
             (= (plead (slen w) (sh w) (st w) (su w)) 0)))
(check-sat)
(pop)

; rejected inputs: leading zero, value 0, value 351, four digits
; expect: unsat
(push)
(assert (not (and (= (parse 2 0 0 5) (- 1)) (= (parse 3 0 5 5) (- 1))
                  (= (parse 3 3 5 1) (- 1)) (= (parse 4 1 0 0) (- 1))
                  (= (parse 1 0 0 0) (- 1)))))
(check-sat)
(pop)

; non-vacuous: the digits 3 5 0 parse to 350
; expect: sat
(push)
(assert (= (parse 3 3 5 0) 350))
(check-sat)
(pop)
