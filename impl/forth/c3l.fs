\ C3L in Gforth. Single-cell integers only; 64-bit cells are assumed.
\
\ Each operation that can fail returns the text ERR. Round half up of a/b is
\ floor((2a + b) / 2b), computed with the floored division `/` on positive operands.

decimal

350 constant max-score

: ascii-digit? ( c -- f ) [char] 0 [char] : within ;
: err$ ( -- c-addr u ) s" ERR" ;
: range$ ( -- c-addr u ) s" RANGE" ;

: rhu ( a b -- r ) dup 2* >r swap 2* + r> / ;

\ A buffer that results are built in.
create rbuf 64 allot
variable rlen
: r-reset ( -- ) 0 rlen ! ;
: r-add ( c-addr u -- ) tuck rbuf rlen @ + swap move rlen +! ;
: r-char ( c -- ) rbuf rlen @ + c! 1 rlen +! ;
: r-num ( n -- ) 0 <# #s #> r-add ;
: r-get ( -- c-addr u ) rbuf rlen @ ;

\ validate: the score of the JSON text of a value, or 0. Valid only for a JSON
\ integer from 1 to 350.
: json>score ( c-addr u -- score )
  dup 1 4 within 0= if 2drop 0 exit then
  over c@ [char] 1 [char] : within 0= if 2drop 0 exit then
  0 -rot bounds ?do
    i c@ dup ascii-digit? 0= if 2drop 0 unloop exit then
    [char] 0 - swap 10 * +
  loop
  dup max-score > if drop 0 then ;

: band ( score -- c-addr u )
  69 + 70 /
  case
    1 of s" Poor" endof
    2 of s" Fair" endof
    3 of s" Average" endof
    4 of s" Good" endof
    s" Excellent" rot
  endcase ;

: serialize ( c-addr u -- c-addr u )
  json>score dup 0= if drop err$ exit then
  r-reset r-num s" /350" r-add r-get ;

\ parse: the input arrives as hexadecimal bytes, unpacked into `bytes`.
create bytes 512 allot
variable nbytes
variable nslash
variable at

: hexval ( c -- n ) dup [char] a >= if [char] a - 10 + else [char] 0 - then ;
: b@ ( i -- byte ) bytes + c@ ;

: unhex ( c-addr u -- )
  2/ dup nbytes ! 0 ?do
    dup c@ hexval 16 * over 1+ c@ hexval + bytes i + c!
    2 +
  loop drop ;

: find-slash ( -- )
  0 nslash ! -1 at !
  nbytes @ 0 ?do i b@ 47 = if 1 nslash +! i at ! then loop ;

\ -1 if the bytes are not a serialized score, else the score.
: parse-bytes ( -- score )
  find-slash
  nslash @ 1 <> if -1 exit then
  nbytes @ at @ - 4 <> if -1 exit then
  at @ 1+ b@ 51 = at @ 2 + b@ 53 = and at @ 3 + b@ 48 = and 0= if -1 exit then
  at @ 1 4 within 0= if -1 exit then
  0 b@ 48 = if -1 exit then
  0 at @ 0 do
    i b@ dup ascii-digit? 0= if 2drop -1 unloop exit then
    [char] 0 - swap 10 * +
  loop
  dup max-score > if drop -1 then ;

: parse-text ( c-addr u -- c-addr u )
  unhex parse-bytes dup 0< if drop err$ exit then
  r-reset r-num r-get ;

\ aggregate: the JSON text of each score, joined by commas.
variable asum
variable acnt
variable abad

: agg-elem ( c-addr u -- )
  json>score dup 0= if abad on then asum +! 1 acnt +! ;

: aggregate ( c-addr u -- c-addr u )
  dup 0= if 2drop err$ exit then
  0 asum ! 0 acnt ! 0 abad !
  begin
    2dup [char] , scan 2>r r@ - agg-elem 2r>
    dup while 1 /string repeat
  2drop
  abad @ if err$ exit then
  asum @ acnt @ rhu r-reset r-num r-get ;

\ from_scale, over decimal strings, in integers.
variable dneg
variable dmant
variable dplaces
variable ddig
variable ddot
variable dbad
variable dlast

\ 0 if the text is a decimal, 1 if it is not, 2 if it is out of range for 64 bits.
: decimal-parse ( c-addr u -- code )
  0 dneg ! 0 dmant ! 0 dplaces ! 0 ddig ! 0 ddot ! 0 dbad ! 0 dlast !
  dup 0= if 2drop 1 exit then
  over c@ [char] - = if 1 dneg ! 1 /string then
  bounds ?do
    i c@ dup dlast !
    dup [char] . = if
      drop ddot @ ddig @ 0= or if 1 dbad ! then
      1 ddot !
    else dup ascii-digit? if
      [char] 0 - dmant @ 10 * + dmant !
      1 ddig +! ddot @ if 1 dplaces +! then
    else
      drop 1 dbad !
    then then
  loop
  ddig @ 0= dlast @ [char] . = or dbad @ or if 1 exit then
  ddig @ 12 > dplaces @ 4 > or if 2 exit then
  0 ;

: code>text ( code -- c-addr u ) 2 = if range$ else err$ then ;

: pow10 ( n -- 10^n ) 1 swap 0 ?do 10 * loop ;

variable sneg
variable sm
variable sd
variable mneg
variable mm
variable md

: from-scale ( v-addr u m-addr u -- c-addr u )
  2>r
  decimal-parse ?dup if 2r> 2drop code>text exit then
  dneg @ sneg ! dmant @ sm ! dplaces @ sd !
  2r> decimal-parse ?dup if code>text exit then
  dneg @ mneg ! dmant @ mm ! dplaces @ md !
  mm @ 0= mneg @ or if err$ exit then
  sneg @ sm @ 0<> and if err$ exit then
  sm @ md @ pow10 *  mm @ sd @ pow10 *
  2dup > if 2drop err$ exit then
  swap 350 * swap rhu
  1 max r-reset r-num r-get ;

\ The four rounded variants, as text.
: half-stars ( w -- c-addr u )
  4 * 70 + 140 /
  r-reset dup 2/ r-num [char] . r-char 2 mod 5 * r-num r-get ;

: quarter-stars ( w -- c-addr u )
  8 * 70 + 140 / 1 max 20 min
  r-reset dup 4 / r-num [char] . r-char
  4 mod 25 * dup 10 < if [char] 0 r-char then r-num r-get ;

: ten-point ( w -- c-addr u )
  20 * 35 + 70 /
  r-reset dup 10 / r-num [char] . r-char 10 mod r-num r-get ;

: hundred-point ( w -- c-addr u )
  4 * 7 + 14 / r-reset r-num r-get ;
