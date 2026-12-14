! Replay the flat C3L vectors.
!   test_c3l [vector-directory]        default: impl/_vectors
! Prints the number of vectors replayed and failed. Exit status 1 on a mismatch.
program test_c3l
  use c3l
  implicit none

  integer, parameter :: line_len = 4096
  integer :: total, failed
  character(len=line_len) :: dir

  total = 0
  failed = 0
  call get_command_argument(1, dir)
  if (len_trim(dir) == 0) dir = 'impl/_vectors'

  call replay('validate')
  call replay('band')
  call replay('parse')
  call replay('serialize')
  call replay('aggregate')
  call replay('from_scale')
  call replay('rounded')

  write (*, '(A,I0,A,I0,A)') 'c3l fortran: replayed ', total, ' vectors, ', failed, ' failed'
  if (failed > 0) stop 1

contains

  ! Field k (from 1) of a tab-separated line, possibly empty.
  function field(line, k) result(s)
    character(len=*), intent(in) :: line
    integer, intent(in) :: k
    character(len=:), allocatable :: s
    integer :: i, start, seen, n
    n = len_trim(line)
    start = 1
    seen = 1
    do i = 1, n
      if (line(i:i) == achar(9)) then
        if (seen == k) then
          s = line(start:i - 1)
          return
        end if
        seen = seen + 1
        start = i + 1
      end if
    end do
    if (seen == k) then
      s = line(start:n)
    else
      s = ''
    end if
  end function field

  subroutine check(op, got, want, shown)
    character(len=*), intent(in) :: op, got, want, shown
    total = total + 1
    if (trim(got) /= trim(want)) then
      failed = failed + 1
      write (*, '(A)') 'FAIL ' // op // ': ' // shown // ': got ' // trim(got) // ', want ' // want
    end if
  end subroutine check

  function to_int(text) result(n)
    character(len=*), intent(in) :: text
    integer(ik) :: n
    integer :: i
    n = 0_ik
    do i = 1, len(text)
      n = n * 10_ik + (iachar(text(i:i)) - iachar('0'))
    end do
  end function to_int

  subroutine replay(op)
    character(len=*), intent(in) :: op
    character(len=line_len) :: line
    integer :: unit, ios
    integer(ik) :: w
    open (newunit=unit, file=trim(dir) // '/' // op // '.tsv', status='old', action='read', iostat=ios)
    if (ios /= 0) then
      write (*, '(A)') 'cannot open ' // trim(dir) // '/' // op // '.tsv'
      stop 2
    end if
    do
      read (unit, '(A)', iostat=ios) line
      if (ios /= 0) exit
      select case (op)
      case ('validate')
        if (c3l_score_of_json(field(line, 1)) /= 0_ik) then
          call check(op, '1', field(line, 2), field(line, 1))
        else
          call check(op, '0', field(line, 2), field(line, 1))
        end if
      case ('band')
        call check(op, c3l_band(to_int(field(line, 1))), field(line, 2), field(line, 1))
      case ('parse')
        call check(op, c3l_parse_hex(field(line, 1)), field(line, 2), field(line, 3))
      case ('serialize')
        call check(op, c3l_serialize(field(line, 1)), field(line, 2), field(line, 1))
      case ('aggregate')
        call check(op, c3l_aggregate(field(line, 1)), field(line, 2), 'case ' // field(line, 2))
      case ('from_scale')
        call check(op, c3l_from_scale(field(line, 1), field(line, 2)), field(line, 3), &
                   field(line, 1) // ' of ' // field(line, 2))
      case ('rounded')
        w = to_int(field(line, 1))
        call check('rounded.half_stars', c3l_half_stars(w), field(line, 2), field(line, 1))
        call check('rounded.quarter_stars', c3l_quarter_stars(w), field(line, 3), field(line, 1))
        call check('rounded.ten_point', c3l_ten_point(w), field(line, 4), field(line, 1))
        call check('rounded.hundred_point', c3l_hundred_point(w), field(line, 5), field(line, 1))
      end select
    end do
    close (unit)
  end subroutine replay

end program test_c3l
