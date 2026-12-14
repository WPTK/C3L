/* c3l.rexx - C3L, the 350-point rating scale, as a REXX function package for Regina.
 *
 * Call it as an external function: c3l('band', 267). The first argument names the operation.
 * Every rounding is round half up in integer arithmetic: round_half_up(a/b) = (2a + b) % (2b).
 * An operation that can fail returns the text ERR instead of a result; all arguments and
 * results are strings, since REXX has no other type.
 *
 *   c3l('VALID', x)                     1 if x is an integer from 1 to 350, else 0
 *   c3l('BAND', w)                      band name, or ERR
 *   c3l('SERIALIZE', w)                 "w/350", or ERR
 *   c3l('PARSE', text)                  score, or ERR
 *   c3l('AGGREGATE', list)              mean of blank-separated scores, rounded half up, or ERR
 *   c3l('FROM_SCALE', vu, vp, mu, mp)   score for value vu/10^vp on a scale with maximum mu/10^mp, or ERR
 *   c3l('HALF', w)  c3l('QUARTER', w)  c3l('TENTHS', w)  c3l('HUNDRED', w)
 *                                       rounded variants in whole steps, or ERR
 *   c3l('HALF_TEXT', n)  c3l('QUARTER_TEXT', n)  c3l('TEN_TEXT', n)
 *                                       steps as text, such as 2.5, 4.25 and 7.6
 */
numeric digits 30
parse arg op, a1, a2, a3, a4

select
  when op = 'VALID' then return valid(a1)
  when op = 'BAND' then do
    if \valid(a1) then return 'ERR'
    return word('Poor Fair Average Good Excellent', (a1 + 69) % 70)
  end
  when op = 'SERIALIZE' then do
    if \valid(a1) then return 'ERR'
    return (a1 + 0) || '/350'
  end
  when op = 'PARSE' then return parsetext(a1)
  when op = 'AGGREGATE' then do
    n = words(a1)
    if n = 0 then return 'ERR'
    sum = 0
    do i = 1 to n
      if \valid(word(a1, i)) then return 'ERR'
      sum = sum + word(a1, i)
    end
    return rhu(sum, n)
  end
  when op = 'FROM_SCALE' then return fromscale(a1, a2, a3, a4)
  when op = 'HALF' then return steps(a1, 2, 70, 0, 0)
  when op = 'QUARTER' then return steps(a1, 4, 70, 1, 20)
  when op = 'TENTHS' then return steps(a1, 10, 35, 0, 0)
  when op = 'HUNDRED' then return steps(a1, 2, 7, 0, 0)
  when op = 'HALF_TEXT' then return (a1 % 2) || '.' || ((a1 // 2) * 5)
  when op = 'QUARTER_TEXT' then return (a1 % 4) || '.' || right((a1 // 4) * 25, 2, '0')
  when op = 'TEN_TEXT' then return (a1 % 10) || '.' || (a1 // 10)
  otherwise return 'ERR'
end

/* Round half up of a/b for a >= 0 and b > 0. */
rhu: procedure
  parse arg a, b
  return (2 * a + b) % (2 * b)

/* An integer from 1 to 350 written with digits and an optional minus sign only. */
valid: procedure
  parse arg x
  if x = '' | verify(x, '-0123456789') > 0 | length(x) > 4 then return 0
  if \datatype(x, 'W') then return 0
  return x >= 1 & x <= 350

/* Strict parser. A template with literal patterns splits the text at the first "/" and the
   rest; comparing the pieces joined again with the original shows no blank was stripped. */
parsetext: procedure
  parse arg text
  parse var text num '/' den
  if num || '/' || den \== text then return 'ERR'
  if den \== '350' then return 'ERR'
  if length(num) < 1 | length(num) > 3 then return 'ERR'
  if verify(num, '0123456789') > 0 then return 'ERR'
  if left(num, 1) = '0' then return 'ERR'
  if num > 350 then return 'ERR'
  return num + 0

/* W = max(1, round_half_up(350 * S / M)), with S = vu/10^vp, M = mu/10^mp, M > 0 and 0 <= S <= M. */
fromscale: procedure
  parse arg vu, vp, mu, mp
  if mu <= 0 | vu < 0 then return 'ERR'
  s = vu * 10 ** mp
  m = mu * 10 ** vp
  if s > m then return 'ERR'
  return max(1, rhu(350 * s, m))

/* Rounded variant of a valid score: round half up of w*k/d, clamped to lo..hi when hi > 0. */
steps: procedure
  parse arg w, k, d, lo, hi
  if \valid(w) then return 'ERR'
  r = rhu(k * w, d)
  if hi > 0 then r = min(hi, max(lo, r))
  return r
