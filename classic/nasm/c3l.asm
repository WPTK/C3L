; C3L, the 350-point rating scale, in x86-64 assembly for NASM (System V AMD64 ABI).
;
; Integer operations only, called from C with int64_t arguments and result. Every rounding is
; round half up in integer arithmetic: round_half_up(a / b) = (2a + b) / (2b) for a >= 0 and b > 0.
; An invalid input returns -1 (-1 is never a valid result of any operation).
; Parsing and serializing text are not included.
;
;   int64_t c3l_valid(int64_t x);                    1 if x is from 1 to 350, else 0
;   int64_t c3l_band(int64_t w);                     ceil(w / 70), 1 (Poor) to 5 (Excellent)
;   int64_t c3l_half_steps(int64_t w);               round_half_up(2w / 70), steps of 0.5 star
;   int64_t c3l_quarter_steps(int64_t w);            round_half_up(4w / 70) clamped to 1..20
;   int64_t c3l_tenths(int64_t w);                   round_half_up(10w / 35)
;   int64_t c3l_hundred_point(int64_t w);            round_half_up(2w / 7)
;   int64_t c3l_aggregate(const int64_t *scores, int64_t n);   mean, rounded half up
;   int64_t c3l_from_scale(int64_t s, int64_t m);    max(1, round_half_up(350 s / m)); needs
;                                                    700 * s < 2^63; values with decimals not included

default rel
bits 64

section .text

global c3l_valid
global c3l_band
global c3l_half_steps
global c3l_quarter_steps
global c3l_tenths
global c3l_hundred_point
global c3l_aggregate
global c3l_from_scale

; (x - 1) as an unsigned number is at most 349 exactly when 1 <= x <= 350.
c3l_valid:
    lea rax, [rdi - 1]
    cmp rax, 349
    setbe al
    movzx eax, al
    ret

c3l_band:
    lea rax, [rdi - 1]
    cmp rax, 349
    ja invalid
    lea rax, [rdi + 69]
    xor edx, edx
    mov ecx, 70
    div rcx
    ret

c3l_half_steps:
    mov esi, 2
    mov edx, 70
    jmp steps

c3l_tenths:
    mov esi, 10
    mov edx, 35
    jmp steps

c3l_hundred_point:
    mov esi, 2
    mov edx, 7
    jmp steps

c3l_quarter_steps:
    mov esi, 4
    mov edx, 70
    call steps
    cmp rax, -1
    je .done
    cmp rax, 1
    jae .not_low
    mov eax, 1
.not_low:
    cmp rax, 20
    jbe .done
    mov eax, 20
.done:
    ret

; rdi = w, rsi = k, rdx = d. Returns round_half_up(k * w / d), or -1 if w is not a score.
steps:
    lea rax, [rdi - 1]
    cmp rax, 349
    ja invalid
    imul rsi, rdi
    mov rcx, rdx
    add rcx, rcx
    lea rax, [rdx + rsi * 2]
    xor edx, edx
    div rcx
    ret

c3l_aggregate:
    test rsi, rsi
    jle invalid
    mov r8, rsi
    xor r9d, r9d
    xor r10d, r10d
.next:
    mov rax, [rdi + r10 * 8]
    lea rdx, [rax - 1]
    cmp rdx, 349
    ja invalid
    add r9, rax
    inc r10
    cmp r10, r8
    jb .next
    lea rax, [r8 + r9 * 2]
    mov rcx, r8
    add rcx, rcx
    xor edx, edx
    div rcx
    ret

c3l_from_scale:
    test rsi, rsi
    jle invalid
    test rdi, rdi
    js invalid
    cmp rdi, rsi
    jg invalid
    imul rax, rdi, 700
    add rax, rsi
    mov rcx, rsi
    add rcx, rcx
    xor edx, edx
    div rcx
    test rax, rax
    jnz .done
    mov eax, 1
.done:
    ret

invalid:
    mov rax, -1
    ret

section .note.GNU-stack noalloc noexec nowrite progbits
