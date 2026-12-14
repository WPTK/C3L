#!/bin/sh
# Replay the shared vectors through the implementations under impl/ for older and
# unusual languages.
#
#   scripts/test_impl_vintage.sh [language ...]
#
# Languages: awk fortran cobol prolog forth sed postscript j spreadsheet.
# With no argument all of them run. Each one must print a summary line of the form
# "replayed N vectors, ... 0 failed" with N above zero, and exit with status 0 where
# the tool supports an exit status; otherwise the language is reported as failed.
# Commands can be overridden with environment variables: GAWK, MAWK, GFORTRAN,
# COBC, SWIPL, GFORTH, GS, JCONSOLE, SOFFICE, PYTHON.
#
# J is not packaged for Ubuntu; when jconsole is not on the PATH the official 9.4
# release is downloaded into a temporary directory.

cd "$(dirname "$0")/.." || exit 2
root=$(pwd)
tmp=$(mktemp -d) || exit 2
trap 'rm -rf "$tmp"' EXIT

PYTHON=${PYTHON:-python3}
command -v "$PYTHON" > /dev/null 2>&1 || PYTHON=python
vectors=impl/_vectors
failed_langs=""

# verdict NAME STATUS FILE: print the output and judge it.
verdict() {
    cat "$3"
    if [ "$2" -eq 0 ] && grep -Eq 'replayed [1-9][0-9]* vectors.*, 0 failed$' "$3"; then
        echo "ok   $1"
    else
        echo "FAIL $1 (status $2)"
        failed_langs="$failed_langs $1"
    fi
}

missing() {
    echo "FAIL $1: $2 not found"
    failed_langs="$failed_langs $1"
}

run_awk() {
    for tool in "${GAWK:-gawk}" "${MAWK:-mawk}"; do
        if command -v "$tool" > /dev/null 2>&1; then
            "$tool" -v dir="$vectors" -f impl/awk/c3l.awk -f impl/awk/test.awk > "$tmp/awk.out" 2>&1
            verdict "awk($tool)" $? "$tmp/awk.out"
        else
            missing "awk($tool)" "$tool"
        fi
    done
}

run_fortran() {
    gf=${GFORTRAN:-gfortran}
    command -v "$gf" > /dev/null 2>&1 || { missing fortran "$gf"; return; }
    "$gf" -std=f2008 -Wall -Wextra -fcheck=all -o "$tmp/c3l_f" impl/fortran/c3l.f90 impl/fortran/test_c3l.f90 \
        > "$tmp/fortran.out" 2>&1 \
        && "$tmp/c3l_f" "$vectors" >> "$tmp/fortran.out" 2>&1
    verdict fortran $? "$tmp/fortran.out"
}

run_cobol() {
    cb=${COBC:-cobc}
    command -v "$cb" > /dev/null 2>&1 || { missing cobol "$cb"; return; }
    "$cb" -x -free -debug -o "$tmp/c3l_cob" impl/cobol/c3l.cob > "$tmp/cobol.out" 2>&1 \
        && "$tmp/c3l_cob" "$vectors" >> "$tmp/cobol.out" 2>&1
    verdict cobol $? "$tmp/cobol.out"
}

run_prolog() {
    sw=${SWIPL:-swipl}
    command -v "$sw" > /dev/null 2>&1 || { missing prolog "$sw"; return; }
    "$sw" -q -g main -t halt impl/prolog/test_c3l.pl -- "$vectors" > "$tmp/prolog.out" 2>&1
    verdict prolog $? "$tmp/prolog.out"
}

run_forth() {
    gh=${GFORTH:-gforth}
    command -v "$gh" > /dev/null 2>&1 || { missing forth "$gh"; return; }
    # Gforth 0.7 ignores the exit code given to (bye); the summary line decides.
    "$gh" impl/forth/test_c3l.fs > "$tmp/forth.out" 2>&1 < /dev/null
    verdict forth 0 "$tmp/forth.out"
}

run_sed() {
    sh impl/sed/test_c3l.sh "$vectors" > "$tmp/sed.out" 2>&1
    verdict sed $? "$tmp/sed.out"
}

run_postscript() {
    g=${GS:-gs}
    command -v "$g" > /dev/null 2>&1 || { missing postscript "$g"; return; }
    for op in validate band parse serialize aggregate from_scale rounded; do
        echo "@@$op"
        cat "$vectors/$op.tsv"
    done | "$g" -q -dNODISPLAY -dBATCH impl/postscript/c3l.ps impl/postscript/test_c3l.ps > "$tmp/ps.out" 2>&1
    s=$?
    # The chart: a PDF is produced and its text holds the serialization and the band.
    "$g" -q -dBATCH -dNOPAUSE -sDEVICE=pdfwrite -sOutputFile="$tmp/chart.pdf" -dC3LSCORE=267 \
        impl/postscript/c3l.ps impl/postscript/chart.ps >> "$tmp/ps.out" 2>&1 || s=1
    "$g" -q -dBATCH -dNOPAUSE -sDEVICE=txtwrite -sOutputFile="$tmp/chart.txt" "$tmp/chart.pdf" \
        >> "$tmp/ps.out" 2>&1 || s=1
    for want in "267/350" "Good band, 211 to 280" "3.75 of 5" "7.6 of 10" "76 of 100"; do
        grep -q "$want" "$tmp/chart.txt" 2> /dev/null || { echo "chart is missing: $want" >> "$tmp/ps.out"; s=1; }
    done
    verdict postscript $s "$tmp/ps.out"
}

run_j() {
    jc=${JCONSOLE:-jconsole}
    if ! command -v "$jc" > /dev/null 2>&1; then
        mkdir -p "$tmp/j"
        if curl -fsSL https://www.jsoftware.com/download/j9.4/install/j9.4_linux64.tar.gz | tar xz -C "$tmp/j"; then
            jc=$(find "$tmp/j" -name jconsole -type f | head -n 1)
        fi
    fi
    command -v "$jc" > /dev/null 2>&1 || [ -x "$jc" ] || { missing j jconsole; return; }
    timeout 120 "$jc" impl/j/test_c3l.ijs > "$tmp/j.out" 2>&1 < /dev/null
    s=$?
    if [ $s -ne 0 ]; then
        echo "--- jconsole diagnostics"
        ls -la "$(dirname "$jc")" | head -20
        echo "echo 'hello'
exit 0" > "$tmp/hello.ijs"
        timeout 20 "$jc" "$tmp/hello.ijs" < /dev/null 2>&1 | head -5
        echo "script form status: $?"
        printf "echo 'hello stdin'\nexit 0\n" | timeout 20 "$jc" 2>&1 | head -5
    fi
    verdict j $s "$tmp/j.out"
}

run_spreadsheet() {
    "$PYTHON" impl/spreadsheet/verify_workbook.py > "$tmp/sheet.out" 2>&1
    verdict spreadsheet $? "$tmp/sheet.out"
}

[ $# -eq 0 ] && set -- awk fortran cobol prolog forth sed postscript j spreadsheet
for lang in "$@"; do
    case "$lang" in
        awk|fortran|cobol|prolog|forth|sed|postscript|j|spreadsheet) "run_$lang" ;;
        *) echo "unknown language: $lang"; exit 2 ;;
    esac
done

if [ -n "$failed_langs" ]; then
    echo "failed:$failed_langs"
    exit 1
fi
echo "all passed"
