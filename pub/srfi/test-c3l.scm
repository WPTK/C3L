;;; Run the shared test vectors against the (c3l) sample implementation.
;;;
;;;   chibi-scheme -I pub/srfi pub/srfi/test-c3l.scm pub/srfi/c3l-vectors.scm
;;;
;;; Exits with 0 if every case passes and with 1 otherwise.

(import (scheme base) (scheme read) (scheme write) (scheme file)
        (scheme process-context) (scheme cxr) (c3l))

(define data
  (call-with-input-file (cadr (command-line)) read))

(define failures 0)
(define total 0)

(define (check name input expected actual)
  (set! total (+ total 1))
  (if (not (equal? expected actual))
      (begin
        (set! failures (+ failures 1))
        (write (list 'FAIL name input 'expected expected 'got actual))
        (newline))))

(define (cases name)
  (cdr (assq name data)))

(for-each (lambda (c) (check 'band (car c) (cadr c) (band (car c))))
          (cases 'band))

(for-each (lambda (c) (check 'parse (car c) (cadr c) (parse (car c))))
          (cases 'parse))

(for-each (lambda (c) (check 'serialize (car c) (cadr c) (serialize (car c))))
          (cases 'serialize))

(for-each (lambda (c) (check 'aggregate (car c) (cadr c) (aggregate (car c))))
          (cases 'aggregate))

(for-each
 (lambda (c)
   (let ((exact (to-scale (car c) (cadr c))))
     (check 'to-scale (list (car c) (cadr c)) (caddr c) exact)
     (check 'to-scale-fixed2 (list (car c) (cadr c)) (cadddr c)
            (and exact (to-fixed exact 2)))))
 (cases 'to-scale))

(for-each
 (lambda (c) (check 'from-scale (list (car c) (cadr c)) (caddr c)
                    (from-scale (car c) (cadr c))))
 (cases 'from-scale))

(for-each
 (lambda (c)
   (let ((w (car c)))
     (check 'half-stars w (list-ref c 1) (to-fixed (half-stars w) 1))
     (check 'quarter-stars w (list-ref c 2) (to-fixed (quarter-stars w) 2))
     (check 'ten-point w (list-ref c 3) (to-fixed (ten-point w) 1))
     (check 'hundred-point w (list-ref c 4) (number->string (hundred-point w)))))
 (cases 'rounded))

;; The band table of the specification.
(check 'band-range "Poor" '(1 . 70) (band-range "Poor"))
(check 'band-range "Excellent" '(281 . 350) (band-range "Excellent"))
(check 'band-range "Terrible" #f (band-range "Terrible"))

;; R7RS ROUND rounds halves to even; round-half-up must not.
(check 'round-half-up 5/2 3 (round-half-up 5/2))
(check 'round-half-up 525/2 263 (round-half-up 525/2))

(display total) (display " checks, ") (display failures) (display " failures")
(newline)
(exit (if (= failures 0) 0 1))
