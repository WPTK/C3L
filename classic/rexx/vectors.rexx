/* vectors.rexx - replays the tab-separated vector files of classic/_vectors against c3l.rexx.
 * Usage (from this directory): rexx vectors.rexx <vectors directory>
 * Prints the count of vectors replayed and exits with status 1 on any mismatch.
 */
numeric digits 30
parse arg dir
if dir = '' then do
  say 'usage: rexx vectors.rexx <vectors directory>'
  exit 2
end
tab = '09'x
replayed = 0
failed = 0

call group 'validate'
call group 'band'
call group 'parse'
call group 'serialize'
call group 'aggregate'
call group 'from_scale'
call group 'rounded'

say 'c3l rexx:' replayed 'vectors replayed,' failed 'failed'
if failed > 0 then exit 1
exit 0

/* Replays one file. */
group: procedure expose dir tab replayed failed
  parse arg name
  file = dir || '/' || name || '.tsv'
  count = 0
  bad = 0
  do while lines(file) > 0
    line = linein(file)
    if line = '' then iterate
    parse var line f1 (tab) f2 (tab) f3 (tab) f4 (tab) f5 (tab) f6 (tab) f7 (tab) f8
    count = count + 1
    select
      when name = 'validate' then got = c3l('VALID', f2)
      when name = 'band' then got = c3l('BAND', f1)
      when name = 'parse' then got = c3l('PARSE', x2c(substr(f1, 2)))
      when name = 'serialize' then got = c3l('SERIALIZE', f2)
      when name = 'aggregate' then do
        if f1 = '-' then list = ''
        else list = translate(f1, ' ', ',')
        got = c3l('AGGREGATE', list)
      end
      when name = 'from_scale' then got = c3l('FROM_SCALE', f3, f4, f5, f6)
      when name = 'rounded' then do
        h = c3l('HALF', f1)
        q = c3l('QUARTER', f1)
        t = c3l('TENTHS', f1)
        c = c3l('HUNDRED', f1)
        got = h q t c c3l('HALF_TEXT', h) c3l('QUARTER_TEXT', q) c3l('TEN_TEXT', t)
      end
    end
    select
      when name = 'validate' then want = f3
      when name = 'band' then want = f2
      when name = 'parse' then want = f2
      when name = 'serialize' then want = f3
      when name = 'aggregate' then want = f2
      when name = 'from_scale' then want = f7
      when name = 'rounded' then want = f2 f3 f4 f5 f6 f7 f8
    end
    if got \== want then do
      bad = bad + 1
      if bad <= 10 then say 'FAIL' name':' line '-> got' got
    end
  end
  call lineout file
  say name':' count - bad'/'count 'passed'
  replayed = replayed + count
  failed = failed + bad
  return
