NB. Replay the flat C3L vectors.
NB.   jconsole impl/j/test_c3l.ijs
NB. The vector directory is impl/_vectors, or the value of the environment
NB. variable C3L_VECTORS. Prints the number of vectors replayed and failed.
NB. Exit status 1 on a mismatch.

TAB =: 9 { a.
total =: 0
failed =: 0
opname =: ''

NB. The directory of this script, with a trailing slash, from ARGV.
here =: 3 : 0
a =. ('test_c3l.ijs' +./@:E. ]) &> ARGV
p =. > {. a # ARGV
p =. '/' (I. p = '\') } p
(>: p i: '/') {. p
)

NB. y is (got ; want ; shown)
check =: 3 : 0
'g w s' =. y
total =: total + 1
if. -. g -: w do.
  failed =: failed + 1
  echo 'FAIL ', opname, ': ', s, ': got ', g, ', want ', w
end.
)

NB. field x of the boxed fields y, or empty
fld =: 4 : 0
if. x < # y do. > x { y else. '' end.
)

NB. Replay one line, given as boxed fields.
dispatch =: 3 : 0
f =. y
select. opname
case. 'validate' do.
  check (validate 0 fld f) ; (1 fld f) ; 0 fld f
case. 'band' do.
  check (band ". 0 fld f) ; (1 fld f) ; 0 fld f
case. 'parse' do.
  check (parse 0 fld f) ; (1 fld f) ; 2 fld f
case. 'serialize' do.
  check (serialize 0 fld f) ; (1 fld f) ; 0 fld f
case. 'aggregate' do.
  check (aggregate 0 fld f) ; (1 fld f) ; 'list'
case. 'from_scale' do.
  check ((0 fld f) from_scale (1 fld f)) ; (2 fld f) ; (0 fld f) , ' of ' , 1 fld f
case. 'rounded' do.
  w =. ". 0 fld f
  check (half_stars w) ; (1 fld f) ; 0 fld f
  check (quarter_stars w) ; (2 fld f) ; 0 fld f
  check (ten_point w) ; (3 fld f) ; 0 fld f
  check (hundred_point w) ; (4 fld f) ; 0 fld f
end.
)

NB. Replay the vector file for operation y.
run =: 3 : 0
opname =: y
dir =. 2!:5 'C3L_VECTORS'
if. (2 ~: 3!:0 dir) +. 0 = # dir do. dir =. 'impl/_vectors' end.
t =. fread dir , '/' , y , '.tsv'
if. _1 -: t do.
  echo 'cannot read ', dir, '/', y, '.tsv'
  exit 2
end.
for_l. <;._2 t do.
  dispatch <;._1 TAB , > l
end.
''
)

main =: 3 : 0
0!:0 < (here '') , 'c3l.ijs'
run &> 'validate';'band';'parse';'serialize';'aggregate';'from_scale';'rounded'
echo 'c3l j: replayed ', (": total), ' vectors, ', (": failed), ' failed'
exit * failed
)

guarded =: 3 : 0
try.
  main ''
catch.
  echo 'c3l j: error: ', 13!:12 ''
  exit 3
end.
)

guarded ''
