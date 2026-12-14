;;; C3L, the 350-star rating system: sample implementation in R7RS Scheme.
;;;
;;; All arithmetic is exact. A value that can have decimals is an exact rational
;;; number. A function that can fail returns #f. "Round" is round half up, which
;;; is not the same as the R7RS procedure ROUND (that one rounds halves to even).

(define-library (c3l)
  (export valid-score? round-half-up band band-range serialize parse
          aggregate to-scale from-scale to-fixed
          half-stars quarter-stars ten-point hundred-point)
  (import (scheme base))
  (begin

    (define band-names '#("Poor" "Fair" "Average" "Good" "Excellent"))

    ;; A score is an exact integer from 1 to 350.
    (define (valid-score? x)
      (and (exact-integer? x) (<= 1 x 350)))

    ;; The largest integer that is at most x + 1/2.
    (define (round-half-up x)
      (floor (+ x 1/2)))

    ;; Find the band: n is score / 70 rounded up; the band is number n.
    (define (band w)
      (and (valid-score? w)
           (vector-ref band-names (- (ceiling (/ w 70)) 1))))

    ;; Lowest and highest score of a band, as a pair, or #f for an unknown name.
    (define (band-range name)
      (let loop ((i 0))
        (cond ((= i 5) #f)
              ((string=? name (vector-ref band-names i))
               (cons (+ (* i 70) 1) (* (+ i 1) 70)))
              (else (loop (+ i 1))))))

    ;; Serialize a score as "<score>/350".
    (define (serialize w)
      (and (valid-score? w)
           (string-append (number->string w) "/350")))

    ;; Parse a serialized score. Returns the score, or #f for failure.
    (define (parse text)
      (define (digit? c) (and (char>=? c #\0) (char<=? c #\9)))
      (define (all-digits? s)
        (let loop ((i 0))
          (or (= i (string-length s))
              (and (digit? (string-ref s i)) (loop (+ i 1))))))
      (define (slash-positions s)
        (let loop ((i 0) (found '()))
          (cond ((= i (string-length s)) (reverse found))
                ((char=? (string-ref s i) #\/) (loop (+ i 1) (cons i found)))
                (else (loop (+ i 1) found)))))
      (let ((slashes (slash-positions text)))
        (and (= (length slashes) 1)
             (let ((numerator (substring text 0 (car slashes)))
                   (denominator (substring text (+ (car slashes) 1)
                                           (string-length text))))
               (and (string=? denominator "350")
                    (> (string-length numerator) 0)
                    (all-digits? numerator)
                    (not (char=? (string-ref numerator 0) #\0))
                    (<= (string-length numerator) 3)
                    (let ((value (string->number numerator 10)))
                      (and (<= value 350) value)))))))

    ;; The mean of a list of scores, rounded once, after the division.
    (define (aggregate scores)
      (and (list? scores)
           (pair? scores)
           (let loop ((rest scores))
             (or (null? rest)
                 (and (valid-score? (car rest)) (loop (cdr rest)))))
           (round-half-up (/ (apply + scores) (length scores)))))

    ;; Convert a score to a reference scale with maximum m. Not rounded.
    (define (to-scale w m)
      (and (valid-score? w)
           (> m 0)
           (* (/ w 350) m)))

    ;; Convert a value s on a reference scale with maximum m to a score.
    (define (from-scale s m)
      (and (> m 0)
           (<= 0 s m)
           (max 1 (round-half-up (* 350 (/ s m))))))

    ;; Show x with a fixed count of decimals, rounded half up.
    (define (to-fixed x places)
      (let* ((scaled (round-half-up (* x (expt 10 places))))
             (digits (number->string (abs scaled)))
             (short (- (+ places 1) (string-length digits)))
             (padded (if (> short 0)
                         (string-append (make-string short #\0) digits)
                         digits))
             (cut (- (string-length padded) places)))
        (string-append
         (if (< scaled 0) "-" "")
         (if (= places 0)
             padded
             (string-append (substring padded 0 cut) "."
                            (substring padded cut (string-length padded)))))))

    ;; 5-star value in half-star steps.
    (define (half-stars w)
      (/ (round-half-up (* 2 (/ w 70))) 2))

    ;; 5-star value in quarter-star steps, clamped to 1/4 through 5.
    (define (quarter-stars w)
      (min 5 (max 1/4 (/ (round-half-up (* 4 (/ w 70))) 4))))

    ;; 10-point value with one decimal.
    (define (ten-point w)
      (/ (round-half-up (* 10 (/ w 35))) 10))

    ;; 100-point value as an integer.
    (define (hundred-point w)
      (round-half-up (/ w 7/2)))))
