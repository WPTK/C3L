! C3L in Fortran 2008. Integer kinds only: no REAL or DOUBLE PRECISION anywhere.
!
! Every function that can fail returns the text 'ERR'. Round half up of a/b is
! floor((2a + b) / 2b); for a >= 0 and b > 0 Fortran integer division
! truncates toward zero, which is the same as floor.
module c3l
  use, intrinsic :: iso_fortran_env, only: int64
  implicit none
  private

  integer, parameter, public :: ik = int64
  integer, parameter, public :: result_len = 16

  public :: c3l_score_of_json, c3l_band, c3l_parse_hex, c3l_serialize, c3l_aggregate
  public :: c3l_from_scale, c3l_half_stars, c3l_quarter_stars, c3l_ten_point
  public :: c3l_hundred_point

contains

  pure function itoa(n) result(s)
    integer(ik), intent(in) :: n
    character(len=result_len) :: s
    character(len=result_len) :: buffer
    write (buffer, '(I0)') n
    s = buffer
  end function itoa

  pure function rhu(a, b) result(r)
    integer(ik), intent(in) :: a, b
    integer(ik) :: r
    r = (2_ik * a + b) / (2_ik * b)
  end function rhu

  ! Score from the JSON text of a value, or 0 if the text is not a JSON
  ! integer from 1 to 350.
  pure function c3l_score_of_json(text) result(score)
    character(len=*), intent(in) :: text
    integer(ik) :: score
    integer :: i, n
    score = 0_ik
    n = len(text)
    if (n < 1 .or. n > 3) return
    if (text(1:1) < '1' .or. text(1:1) > '9') return
    do i = 2, n
      if (text(i:i) < '0' .or. text(i:i) > '9') return
    end do
    do i = 1, n
      score = score * 10_ik + (iachar(text(i:i)) - iachar('0'))
    end do
    if (score > 350_ik) score = 0_ik
  end function c3l_score_of_json

  pure function c3l_band(score) result(name)
    integer(ik), intent(in) :: score
    character(len=result_len) :: name
    character(len=9), parameter :: names(5) = &
      [character(len=9) :: 'Poor', 'Fair', 'Average', 'Good', 'Excellent']
    if (score < 1_ik .or. score > 350_ik) then
      name = 'ERR'
    else
      name = names(int((score + 69_ik) / 70_ik))
    end if
  end function c3l_band

  pure function c3l_serialize(json) result(text)
    character(len=*), intent(in) :: json
    character(len=result_len) :: text
    integer(ik) :: score
    score = c3l_score_of_json(json)
    if (score == 0_ik) then
      text = 'ERR'
    else
      text = trim(itoa(score)) // '/350'
    end if
  end function c3l_serialize

  pure function hex_value(ch) result(v)
    character(len=1), intent(in) :: ch
    integer :: v
    v = index('0123456789abcdef', ch) - 1
  end function hex_value

  ! Parse a serialized score given as hexadecimal bytes. Follows the spec step by step.
  pure function c3l_parse_hex(hex) result(text)
    character(len=*), intent(in) :: hex
    character(len=result_len) :: text
    integer :: n, i, slashes, at
    integer :: b(len(hex) / 2 + 1)
    integer(ik) :: value
    text = 'ERR'
    n = len(hex) / 2
    slashes = 0
    at = 0
    do i = 1, n
      b(i) = hex_value(hex(2 * i - 1:2 * i - 1)) * 16 + hex_value(hex(2 * i:2 * i))
      if (b(i) == 47) then
        slashes = slashes + 1
        at = i
      end if
    end do
    if (slashes /= 1) return
    if (n - at /= 3) return
    if (b(at + 1) /= 51 .or. b(at + 2) /= 53 .or. b(at + 3) /= 48) return
    if (at - 1 < 1 .or. at - 1 > 3) return
    if (b(1) == 48) return
    value = 0_ik
    do i = 1, at - 1
      if (b(i) < 48 .or. b(i) > 57) return
      value = value * 10_ik + (b(i) - 48)
    end do
    if (value > 350_ik) return
    text = itoa(value)
  end function c3l_parse_hex

  ! Mean of comma-separated JSON values, rounded half up.
  pure function c3l_aggregate(list) result(text)
    character(len=*), intent(in) :: list
    character(len=result_len) :: text
    integer :: start, comma
    integer(ik) :: total, score, count
    text = 'ERR'
    if (len(list) == 0) return
    total = 0_ik
    count = 0_ik
    start = 1
    do
      comma = index(list(start:), ',')
      if (comma == 0) then
        score = c3l_score_of_json(list(start:))
      else
        score = c3l_score_of_json(list(start:start + comma - 2))
      end if
      if (score == 0_ik) return
      total = total + score
      count = count + 1_ik
      if (comma == 0) exit
      start = start + comma
    end do
    text = itoa(rhu(total, count))
  end function c3l_aggregate

  ! Split a decimal string into sign, mantissa and decimal places. ok is false
  ! if the text is not a decimal; big is true if it has more than 12 digits.
  pure subroutine decimal(text, ok, big, neg, mant, places)
    character(len=*), intent(in) :: text
    logical, intent(out) :: ok, big, neg
    integer(ik), intent(out) :: mant, places
    integer :: i, first, digits, dot
    ok = .false.
    big = .false.
    neg = .false.
    mant = 0_ik
    places = 0_ik
    first = 1
    if (len(text) > 0) then
      if (text(1:1) == '-') then
        neg = .true.
        first = 2
      end if
    end if
    dot = 0
    digits = 0
    do i = first, len(text)
      if (text(i:i) == '.') then
        if (dot /= 0 .or. digits == 0) return
        dot = i
      else if (text(i:i) >= '0' .and. text(i:i) <= '9') then
        digits = digits + 1
        if (digits <= 12) mant = mant * 10_ik + (iachar(text(i:i)) - iachar('0'))
        if (dot /= 0) places = places + 1_ik
      else
        return
      end if
    end do
    if (digits == 0) return
    if (dot /= 0 .and. dot == len(text)) return
    big = digits > 12
    ok = .true.
  end subroutine decimal

  pure function pow10(k) result(r)
    integer(ik), intent(in) :: k
    integer(ik) :: r
    integer(ik) :: i
    r = 1_ik
    do i = 1_ik, k
      r = r * 10_ik
    end do
  end function pow10

  ! W = max(1, round_half_up(350 * S / M)) with 0 <= S <= M and M > 0.
  pure function c3l_from_scale(value, maximum) result(text)
    character(len=*), intent(in) :: value, maximum
    character(len=result_len) :: text
    logical :: ok, big, sneg, mneg
    integer(ik) :: sm, sd, mm, md, num, den, w
    text = 'ERR'
    call decimal(value, ok, big, sneg, sm, sd)
    if (.not. ok) return
    if (big .or. sd > 4_ik) then
      text = 'RANGE'
      return
    end if
    call decimal(maximum, ok, big, mneg, mm, md)
    if (.not. ok) return
    if (big .or. sd > 4_ik .or. md > 4_ik) then
      text = 'RANGE'
      return
    end if
    if (mm == 0_ik .or. mneg) return
    if (sneg .and. sm /= 0_ik) return
    num = sm * pow10(md)
    den = mm * pow10(sd)
    if (num > den) return
    w = rhu(350_ik * num, den)
    if (w < 1_ik) w = 1_ik
    text = itoa(w)
  end function c3l_from_scale

  pure function fixed(whole, frac, places) result(s)
    integer(ik), intent(in) :: whole, frac
    integer, intent(in) :: places
    character(len=result_len) :: s
    character(len=result_len) :: f
    if (places == 1) then
      write (f, '(I1)') frac
    else
      write (f, '(I2.2)') frac
    end if
    s = trim(itoa(whole)) // '.' // trim(f)
  end function fixed

  pure function c3l_half_stars(w) result(s)
    integer(ik), intent(in) :: w
    character(len=result_len) :: s
    integer(ik) :: k
    k = (4_ik * w + 70_ik) / 140_ik
    s = fixed(k / 2_ik, mod(k, 2_ik) * 5_ik, 1)
  end function c3l_half_stars

  pure function c3l_quarter_stars(w) result(s)
    integer(ik), intent(in) :: w
    character(len=result_len) :: s
    integer(ik) :: k
    k = (8_ik * w + 70_ik) / 140_ik
    k = max(1_ik, min(20_ik, k))
    s = fixed(k / 4_ik, mod(k, 4_ik) * 25_ik, 2)
  end function c3l_quarter_stars

  pure function c3l_ten_point(w) result(s)
    integer(ik), intent(in) :: w
    character(len=result_len) :: s
    integer(ik) :: k
    k = (20_ik * w + 35_ik) / 70_ik
    s = fixed(k / 10_ik, mod(k, 10_ik), 1)
  end function c3l_ten_point

  pure function c3l_hundred_point(w) result(s)
    integer(ik), intent(in) :: w
    character(len=result_len) :: s
    s = itoa((4_ik * w + 7_ik) / 14_ik)
  end function c3l_hundred_point

end module c3l
