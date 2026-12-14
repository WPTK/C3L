\ Replay the flat C3L vectors.
\   gforth impl/forth/test_c3l.fs
\ The vector directory is impl/_vectors, or the value of the environment variable
\ C3L_VECTORS. Prints the number of vectors replayed and failed. Exit status 1 on
\ a mismatch.

require c3l.fs

variable total
variable failed

: check ( got-a got-u want-a want-u -- )
  1 total +!
  2over 2over compare if
    1 failed +!
    ." FAIL got " 2swap type ."  want " type cr
  else 2drop 2drop then ;

: vector-dir ( -- c-addr u )
  s" C3L_VECTORS" getenv dup 0= if 2drop s" impl/_vectors" then ;

: vector-path ( name-a name-u -- c-addr u )
  2>r vector-dir s" /" s+ 2r> s+ s" .tsv" s+ ;

\ The current line.
create line-buf 4100 allot
variable line-len

: str>n ( c-addr u -- n ) 0 0 2swap >number 2drop drop ;

\ Field k (from 1) of the current line, possibly empty.
: f ( k -- c-addr u )
  line-buf line-len @ rot
  1 ?do
    9 scan dup if 1 /string then
  loop
  2dup 9 scan nip - ;

: validate-line
  1 f json>score 0<> if s" 1" else s" 0" then 2 f check ;

: band-line     1 f str>n band 2 f check ;

: parse-line    1 f parse-text 2 f check ;

: serialize-line 1 f serialize 2 f check ;

: aggregate-line 1 f aggregate 2 f check ;

: from-scale-line 1 f 2 f from-scale 3 f check ;

: rounded-line
  1 f str>n >r
  r@ half-stars    2 f check
  r@ quarter-stars 3 f check
  r@ ten-point     4 f check
  r> hundred-point 5 f check ;

: replay ( xt name-a name-u -- )
  vector-path r/o open-file throw >r
  begin
    line-buf 4096 r@ read-line throw
  while
    line-len ! dup execute
  repeat
  drop drop r> close-file throw ;

: run-all
  0 total ! 0 failed !
  ['] validate-line   s" validate"   replay
  ['] band-line       s" band"       replay
  ['] parse-line      s" parse"      replay
  ['] serialize-line  s" serialize"  replay
  ['] aggregate-line  s" aggregate"  replay
  ['] from-scale-line s" from_scale" replay
  ['] rounded-line    s" rounded"    replay
  ." c3l forth: replayed " total @ 1 .r ."  vectors, " failed @ 1 .r ."  failed" cr
  failed @ 0= if 0 else 1 then (bye) ;

run-all
