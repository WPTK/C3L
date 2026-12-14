>>SOURCE FORMAT IS FREE
*> C3L in GnuCOBOL, free format. One program: the operations are paragraphs and
*> the driver replays the flat vectors in impl/_vectors.
*>
*>   cobc -x -free -o c3l impl/cobol/c3l.cob
*>   ./c3l impl/_vectors
*>
*> Arithmetic is whole numbers only. Round half up of A / B is
*> floor((2A + B) / 2B); DIVIDE ... GIVING into a whole-number item truncates,
*> which is floor for the non-negative operands used here.
IDENTIFICATION DIVISION.
PROGRAM-ID. C3L-VECTORS.

ENVIRONMENT DIVISION.
INPUT-OUTPUT SECTION.
FILE-CONTROL.
    SELECT VFILE ASSIGN TO WS-PATH
        ORGANIZATION IS LINE SEQUENTIAL
        FILE STATUS IS WS-FS.

DATA DIVISION.
FILE SECTION.
FD VFILE.
01 V-REC                     PIC X(4096).

WORKING-STORAGE SECTION.
01 WS-DIR                    PIC X(256).
01 WS-PATH                   PIC X(300).
01 WS-FS                     PIC XX.
01 WS-OP                     PIC 9 COMP-5.
01 WS-OP-NAME                PIC X(12).
01 WS-TOTAL                  PIC S9(9) COMP-5 VALUE 0.
01 WS-FAILED                 PIC S9(9) COMP-5 VALUE 0.
01 WS-EOF                    PIC X VALUE "N".

01 WS-LINE                   PIC X(4096).
01 WS-LINE-LEN               PIC S9(9) COMP-5.
01 F1                        PIC X(2048).
01 F2                        PIC X(64).
01 F3                        PIC X(64).
01 F4                        PIC X(64).
01 F5                        PIC X(64).
01 L1                        PIC S9(9) COMP-5.
01 L2                        PIC S9(9) COMP-5.
01 L3                        PIC S9(9) COMP-5.
01 L4                        PIC S9(9) COMP-5.
01 L5                        PIC S9(9) COMP-5.

01 WS-TXT                    PIC X(2048).
01 WS-TXT-LEN                PIC S9(9) COMP-5.
01 WS-RESULT                 PIC X(64).
01 WS-WANT                   PIC X(64).
01 WS-SHOWN                  PIC X(64).

01 WS-I                      PIC S9(9) COMP-5.
01 WS-J                      PIC S9(9) COMP-5.
01 WS-P                      PIC S9(9) COMP-5.
01 WS-START                  PIC S9(9) COMP-5.
01 WS-SCORE                  PIC S9(18) COMP-5.
01 WS-SUM                    PIC S9(18) COMP-5.
01 WS-CNT                    PIC S9(18) COMP-5.
01 WS-BAD                    PIC X.
01 WS-A                      PIC S9(18) COMP-5.
01 WS-B                      PIC S9(18) COMP-5.
01 WS-NUM                    PIC S9(18) COMP-5.
01 WS-DEN                    PIC S9(18) COMP-5.
01 WS-Q                      PIC S9(18) COMP-5.
01 WS-R                      PIC S9(18) COMP-5.
01 WS-K                      PIC S9(18) COMP-5.
01 WS-W                      PIC S9(18) COMP-5.
01 WS-WHOLE                  PIC S9(18) COMP-5.
01 WS-FRAC                   PIC S9(18) COMP-5.
01 WS-EDIT                   PIC Z(17)9.
01 WS-NTXT                   PIC X(20).
01 WS-WTXT                   PIC X(20).
01 WS-F1D                    PIC 9.
01 WS-F2D                    PIC 99.

01 WS-BYTES.
   05 WS-BYTE                PIC S9(9) COMP-5 OCCURS 1024.
01 WS-NB                     PIC S9(9) COMP-5.
01 WS-NSLASH                 PIC S9(9) COMP-5.
01 WS-AT                     PIC S9(9) COMP-5.
01 WS-CH                     PIC X.
01 WS-ORD                    PIC S9(9) COMP-5.
01 WS-HV                     PIC S9(9) COMP-5.
01 WS-H1                     PIC S9(9) COMP-5.

*> decimal parse
01 WS-DNEG                   PIC X.
01 WS-DMANT                  PIC S9(18) COMP-5.
01 WS-DPLACES                PIC S9(9) COMP-5.
01 WS-DDIG                   PIC S9(9) COMP-5.
01 WS-DDOT                   PIC X.
01 WS-DCODE                  PIC 9.
01 WS-DLAST                  PIC X.
01 WS-SNEG                   PIC X.
01 WS-SM                     PIC S9(18) COMP-5.
01 WS-SD                     PIC S9(9) COMP-5.
01 WS-MNEG                   PIC X.
01 WS-MM                     PIC S9(18) COMP-5.
01 WS-MD                     PIC S9(9) COMP-5.

PROCEDURE DIVISION.
MAIN.
    ACCEPT WS-DIR FROM COMMAND-LINE
    IF WS-DIR = SPACES
        MOVE "impl/_vectors" TO WS-DIR
    END-IF
    PERFORM VARYING WS-OP FROM 1 BY 1 UNTIL WS-OP > 7
        PERFORM REPLAY-FILE
    END-PERFORM
    MOVE WS-TOTAL TO WS-EDIT
    MOVE FUNCTION TRIM(WS-EDIT LEADING) TO WS-NTXT
    MOVE WS-FAILED TO WS-EDIT
    MOVE FUNCTION TRIM(WS-EDIT LEADING) TO WS-WTXT
    DISPLAY "c3l cobol: replayed " FUNCTION TRIM(WS-NTXT) " vectors, "
            FUNCTION TRIM(WS-WTXT) " failed"
    IF WS-FAILED > 0
        MOVE 1 TO RETURN-CODE
    END-IF
    STOP RUN.

REPLAY-FILE.
    EVALUATE WS-OP
        WHEN 1 MOVE "validate"   TO WS-OP-NAME
        WHEN 2 MOVE "band"       TO WS-OP-NAME
        WHEN 3 MOVE "parse"      TO WS-OP-NAME
        WHEN 4 MOVE "serialize"  TO WS-OP-NAME
        WHEN 5 MOVE "aggregate"  TO WS-OP-NAME
        WHEN 6 MOVE "from_scale" TO WS-OP-NAME
        WHEN 7 MOVE "rounded"    TO WS-OP-NAME
    END-EVALUATE
    MOVE SPACES TO WS-PATH
    STRING FUNCTION TRIM(WS-DIR) "/" FUNCTION TRIM(WS-OP-NAME) ".tsv"
        DELIMITED BY SIZE INTO WS-PATH
    OPEN INPUT VFILE
    IF WS-FS NOT = "00"
        DISPLAY "cannot open " FUNCTION TRIM(WS-PATH) " status " WS-FS
        MOVE 2 TO RETURN-CODE
        STOP RUN
    END-IF
    MOVE "N" TO WS-EOF
    PERFORM UNTIL WS-EOF = "Y"
        READ VFILE INTO WS-LINE
            AT END MOVE "Y" TO WS-EOF
            NOT AT END PERFORM REPLAY-LINE
        END-READ
    END-PERFORM
    CLOSE VFILE.

REPLAY-LINE.
    PERFORM SPLIT-LINE
    EVALUATE WS-OP
        WHEN 1 PERFORM OP-VALIDATE
        WHEN 2 PERFORM OP-BAND
        WHEN 3 PERFORM OP-PARSE
        WHEN 4 PERFORM OP-SERIALIZE
        WHEN 5 PERFORM OP-AGGREGATE
        WHEN 6 PERFORM OP-FROM-SCALE
        WHEN 7 PERFORM OP-ROUNDED
    END-EVALUATE.

SPLIT-LINE.
    MOVE SPACES TO F1 F2 F3 F4 F5
    MOVE 0 TO L1 L2 L3 L4 L5
    COMPUTE WS-LINE-LEN = FUNCTION LENGTH(FUNCTION TRIM(WS-LINE TRAILING))
    IF WS-LINE = SPACES
        MOVE 0 TO WS-LINE-LEN
    END-IF
    IF WS-LINE-LEN > 0
        UNSTRING WS-LINE(1:WS-LINE-LEN) DELIMITED BY X"09"
            INTO F1 COUNT IN L1
                 F2 COUNT IN L2
                 F3 COUNT IN L3
                 F4 COUNT IN L4
                 F5 COUNT IN L5
        END-UNSTRING
    END-IF.

*> Compare WS-RESULT with WS-WANT and count the vector.
CHECK-RESULT.
    ADD 1 TO WS-TOTAL
    IF WS-RESULT NOT = WS-WANT
        ADD 1 TO WS-FAILED
        DISPLAY "FAIL " FUNCTION TRIM(WS-OP-NAME) ": " FUNCTION TRIM(WS-SHOWN)
                ": got " FUNCTION TRIM(WS-RESULT) ", want " FUNCTION TRIM(WS-WANT)
    END-IF.

*> Text of WS-A as digits, left-aligned, in WS-NTXT.
NUM-TEXT.
    MOVE WS-A TO WS-EDIT
    MOVE FUNCTION TRIM(WS-EDIT LEADING) TO WS-NTXT.

*> round half up of WS-A / WS-B into WS-Q.
RHU.
    COMPUTE WS-NUM = 2 * WS-A + WS-B
    COMPUTE WS-DEN = 2 * WS-B
    DIVIDE WS-NUM BY WS-DEN GIVING WS-Q.

*> The JSON text in WS-TXT(1:WS-TXT-LEN) gives WS-SCORE: its value if it is a
*> JSON integer from 1 to 350, else 0.
JSON-SCORE.
    MOVE 0 TO WS-SCORE
    IF WS-TXT-LEN < 1 OR WS-TXT-LEN > 3
        EXIT PARAGRAPH
    END-IF
    IF WS-TXT(1:1) < "1" OR WS-TXT(1:1) > "9"
        EXIT PARAGRAPH
    END-IF
    PERFORM VARYING WS-J FROM 2 BY 1 UNTIL WS-J > WS-TXT-LEN
        IF WS-TXT(WS-J:1) < "0" OR WS-TXT(WS-J:1) > "9"
            EXIT PARAGRAPH
        END-IF
    END-PERFORM
    COMPUTE WS-SCORE = FUNCTION NUMVAL(WS-TXT(1:WS-TXT-LEN))
    IF WS-SCORE > 350
        MOVE 0 TO WS-SCORE
    END-IF.

OP-VALIDATE.
    MOVE F1 TO WS-TXT
    MOVE L1 TO WS-TXT-LEN
    PERFORM JSON-SCORE
    IF WS-SCORE = 0
        MOVE "0" TO WS-RESULT
    ELSE
        MOVE "1" TO WS-RESULT
    END-IF
    MOVE F2 TO WS-WANT
    MOVE F1 TO WS-SHOWN
    PERFORM CHECK-RESULT.

BAND-NAME.
    COMPUTE WS-A = (WS-SCORE + 69) / 70
    EVALUATE WS-A
        WHEN 1 MOVE "Poor"      TO WS-RESULT
        WHEN 2 MOVE "Fair"      TO WS-RESULT
        WHEN 3 MOVE "Average"   TO WS-RESULT
        WHEN 4 MOVE "Good"      TO WS-RESULT
        WHEN OTHER MOVE "Excellent" TO WS-RESULT
    END-EVALUATE.

OP-BAND.
    COMPUTE WS-SCORE = FUNCTION NUMVAL(F1(1:L1))
    PERFORM BAND-NAME
    MOVE F2 TO WS-WANT
    MOVE F1 TO WS-SHOWN
    PERFORM CHECK-RESULT.

OP-SERIALIZE.
    MOVE F1 TO WS-TXT
    MOVE L1 TO WS-TXT-LEN
    PERFORM JSON-SCORE
    IF WS-SCORE = 0
        MOVE "ERR" TO WS-RESULT
    ELSE
        MOVE WS-SCORE TO WS-A
        PERFORM NUM-TEXT
        MOVE SPACES TO WS-RESULT
        STRING FUNCTION TRIM(WS-NTXT) "/350" DELIMITED BY SIZE INTO WS-RESULT
    END-IF
    MOVE F2 TO WS-WANT
    MOVE F1 TO WS-SHOWN
    PERFORM CHECK-RESULT.

*> Hexadecimal digit WS-CH to WS-HV.
HEX-VALUE.
    COMPUTE WS-ORD = FUNCTION ORD(WS-CH) - 1
    IF WS-ORD >= 97
        COMPUTE WS-HV = WS-ORD - 87
    ELSE
        COMPUTE WS-HV = WS-ORD - 48
    END-IF.

OP-PARSE.
    MOVE F1 TO WS-TXT
    MOVE L1 TO WS-TXT-LEN
    PERFORM PARSE-HEX
    MOVE F2 TO WS-WANT
    MOVE F3 TO WS-SHOWN
    PERFORM CHECK-RESULT.

*> Parse a serialized score given as hexadecimal bytes in WS-TXT. Follows the
*> spec step by step. The answer is in WS-RESULT.
PARSE-HEX.
    MOVE "ERR" TO WS-RESULT
    COMPUTE WS-NB = WS-TXT-LEN / 2
    MOVE 0 TO WS-NSLASH
    MOVE 0 TO WS-AT
    PERFORM VARYING WS-I FROM 1 BY 1 UNTIL WS-I > WS-NB
        COMPUTE WS-P = 2 * WS-I - 1
        MOVE WS-TXT(WS-P:1) TO WS-CH
        PERFORM HEX-VALUE
        MOVE WS-HV TO WS-H1
        MOVE WS-TXT(WS-P + 1:1) TO WS-CH
        PERFORM HEX-VALUE
        COMPUTE WS-BYTE(WS-I) = WS-H1 * 16 + WS-HV
        IF WS-BYTE(WS-I) = 47
            ADD 1 TO WS-NSLASH
            MOVE WS-I TO WS-AT
        END-IF
    END-PERFORM
    IF WS-NSLASH NOT = 1
        EXIT PARAGRAPH
    END-IF
    IF WS-NB NOT = WS-AT + 3
        EXIT PARAGRAPH
    END-IF
    IF WS-BYTE(WS-AT + 1) NOT = 51 OR WS-BYTE(WS-AT + 2) NOT = 53
       OR WS-BYTE(WS-AT + 3) NOT = 48
        EXIT PARAGRAPH
    END-IF
    IF WS-AT - 1 < 1 OR WS-AT - 1 > 3
        EXIT PARAGRAPH
    END-IF
    IF WS-BYTE(1) = 48
        EXIT PARAGRAPH
    END-IF
    MOVE 0 TO WS-SCORE
    PERFORM VARYING WS-I FROM 1 BY 1 UNTIL WS-I >= WS-AT
        IF WS-BYTE(WS-I) < 48 OR WS-BYTE(WS-I) > 57
            EXIT PARAGRAPH
        END-IF
        COMPUTE WS-SCORE = WS-SCORE * 10 + WS-BYTE(WS-I) - 48
    END-PERFORM
    IF WS-SCORE > 350
        EXIT PARAGRAPH
    END-IF
    MOVE WS-SCORE TO WS-A
    PERFORM NUM-TEXT
    MOVE WS-NTXT TO WS-RESULT.

OP-AGGREGATE.
    MOVE "ERR" TO WS-RESULT
    IF L1 > 0
        PERFORM AGGREGATE-LIST
    END-IF
    MOVE F2 TO WS-WANT
    MOVE "list" TO WS-SHOWN
    PERFORM CHECK-RESULT.

AGGREGATE-LIST.
    MOVE 0 TO WS-SUM
    MOVE 0 TO WS-CNT
    MOVE "N" TO WS-BAD
    MOVE 1 TO WS-START
    PERFORM VARYING WS-I FROM 1 BY 1 UNTIL WS-I > L1 + 1
        IF WS-I > L1
            PERFORM AGGREGATE-ELEMENT
        ELSE
            IF F1(WS-I:1) = ","
                PERFORM AGGREGATE-ELEMENT
            END-IF
        END-IF
    END-PERFORM
    IF WS-BAD = "N"
        MOVE WS-SUM TO WS-A
        MOVE WS-CNT TO WS-B
        PERFORM RHU
        MOVE WS-Q TO WS-A
        PERFORM NUM-TEXT
        MOVE WS-NTXT TO WS-RESULT
    END-IF.

*> The element is F1(WS-START : WS-I - WS-START).
AGGREGATE-ELEMENT.
    COMPUTE WS-TXT-LEN = WS-I - WS-START
    MOVE SPACES TO WS-TXT
    IF WS-TXT-LEN > 0
        MOVE F1(WS-START:WS-TXT-LEN) TO WS-TXT
    END-IF
    PERFORM JSON-SCORE
    IF WS-SCORE = 0
        MOVE "Y" TO WS-BAD
    ELSE
        ADD WS-SCORE TO WS-SUM
        ADD 1 TO WS-CNT
    END-IF
    COMPUTE WS-START = WS-I + 1.

*> Decimal text in WS-TXT(1:WS-TXT-LEN) into WS-DNEG, WS-DMANT and WS-DPLACES.
*> WS-DCODE is 0 for a decimal, 1 if the text is not one, 2 if it is out of
*> range for 64-bit integer arithmetic (more than 12 digits or 4 places).
DECIMAL-PARSE.
    MOVE "N" TO WS-DNEG
    MOVE 0 TO WS-DMANT
    MOVE 0 TO WS-DPLACES
    MOVE 0 TO WS-DDIG
    MOVE "N" TO WS-DDOT
    MOVE SPACE TO WS-DLAST
    MOVE 1 TO WS-DCODE
    MOVE 1 TO WS-START
    IF WS-TXT-LEN < 1
        EXIT PARAGRAPH
    END-IF
    IF WS-TXT(1:1) = "-"
        MOVE "Y" TO WS-DNEG
        MOVE 2 TO WS-START
    END-IF
    PERFORM VARYING WS-I FROM WS-START BY 1 UNTIL WS-I > WS-TXT-LEN
        MOVE WS-TXT(WS-I:1) TO WS-CH
        MOVE WS-CH TO WS-DLAST
        IF WS-CH = "."
            IF WS-DDOT = "Y" OR WS-DDIG = 0
                EXIT PARAGRAPH
            END-IF
            MOVE "Y" TO WS-DDOT
        ELSE
            IF WS-CH < "0" OR WS-CH > "9"
                EXIT PARAGRAPH
            END-IF
            ADD 1 TO WS-DDIG
            IF WS-DDIG <= 12
                COMPUTE WS-DMANT = WS-DMANT * 10 + FUNCTION ORD(WS-CH) - 49
            END-IF
            IF WS-DDOT = "Y"
                ADD 1 TO WS-DPLACES
            END-IF
        END-IF
    END-PERFORM
    IF WS-DDIG = 0 OR WS-DLAST = "."
        EXIT PARAGRAPH
    END-IF
    IF WS-DDIG > 12 OR WS-DPLACES > 4
        MOVE 2 TO WS-DCODE
    ELSE
        MOVE 0 TO WS-DCODE
    END-IF.

OP-FROM-SCALE.
    MOVE "ERR" TO WS-RESULT
    MOVE F1 TO WS-TXT
    MOVE L1 TO WS-TXT-LEN
    PERFORM DECIMAL-PARSE
    EVALUATE WS-DCODE
        WHEN 1 CONTINUE
        WHEN 2 MOVE "RANGE" TO WS-RESULT
        WHEN OTHER
            MOVE WS-DNEG TO WS-SNEG
            MOVE WS-DMANT TO WS-SM
            MOVE WS-DPLACES TO WS-SD
            MOVE F2 TO WS-TXT
            MOVE L2 TO WS-TXT-LEN
            PERFORM DECIMAL-PARSE
            EVALUATE WS-DCODE
                WHEN 1 CONTINUE
                WHEN 2 MOVE "RANGE" TO WS-RESULT
                WHEN OTHER
                    MOVE WS-DNEG TO WS-MNEG
                    MOVE WS-DMANT TO WS-MM
                    MOVE WS-DPLACES TO WS-MD
                    PERFORM SCALE-TO-SCORE
            END-EVALUATE
    END-EVALUATE
    MOVE F3 TO WS-WANT
    MOVE SPACES TO WS-SHOWN
    STRING FUNCTION TRIM(F1) " of " FUNCTION TRIM(F2) DELIMITED BY SIZE INTO WS-SHOWN
    PERFORM CHECK-RESULT.

*> W = max(1, round_half_up(350 * S / M)) with 0 <= S <= M and M > 0.
SCALE-TO-SCORE.
    IF WS-MM = 0 OR WS-MNEG = "Y"
        EXIT PARAGRAPH
    END-IF
    IF WS-SNEG = "Y" AND WS-SM NOT = 0
        EXIT PARAGRAPH
    END-IF
    COMPUTE WS-NUM = WS-SM * 10 ** WS-MD
    COMPUTE WS-DEN = WS-MM * 10 ** WS-SD
    IF WS-NUM > WS-DEN
        EXIT PARAGRAPH
    END-IF
    COMPUTE WS-A = 350 * WS-NUM
    MOVE WS-DEN TO WS-B
    PERFORM RHU
    IF WS-Q < 1
        MOVE 1 TO WS-Q
    END-IF
    MOVE WS-Q TO WS-A
    PERFORM NUM-TEXT
    MOVE WS-NTXT TO WS-RESULT.

OP-ROUNDED.
    COMPUTE WS-W = FUNCTION NUMVAL(F1(1:L1))
    MOVE F1 TO WS-SHOWN
    *> half stars: k = round(2W / 70), shown as k / 2 with one decimal
    COMPUTE WS-NUM = 4 * WS-W + 70
    DIVIDE WS-NUM BY 140 GIVING WS-K
    DIVIDE WS-K BY 2 GIVING WS-WHOLE REMAINDER WS-FRAC
    COMPUTE WS-FRAC = WS-FRAC * 5
    PERFORM ONE-DECIMAL
    MOVE F2 TO WS-WANT
    MOVE "rounded" TO WS-OP-NAME
    PERFORM CHECK-RESULT
    *> quarter stars: k = round(4W / 70) clamped to 1 .. 20, k / 4 with two decimals
    COMPUTE WS-NUM = 8 * WS-W + 70
    DIVIDE WS-NUM BY 140 GIVING WS-K
    IF WS-K < 1
        MOVE 1 TO WS-K
    END-IF
    IF WS-K > 20
        MOVE 20 TO WS-K
    END-IF
    DIVIDE WS-K BY 4 GIVING WS-WHOLE REMAINDER WS-FRAC
    COMPUTE WS-FRAC = WS-FRAC * 25
    PERFORM TWO-DECIMALS
    MOVE F3 TO WS-WANT
    PERFORM CHECK-RESULT
    *> ten point: k = round(10W / 35), shown as k / 10 with one decimal
    COMPUTE WS-NUM = 20 * WS-W + 35
    DIVIDE WS-NUM BY 70 GIVING WS-K
    DIVIDE WS-K BY 10 GIVING WS-WHOLE REMAINDER WS-FRAC
    PERFORM ONE-DECIMAL
    MOVE F4 TO WS-WANT
    PERFORM CHECK-RESULT
    *> hundred point: round(W / 3.5) = round(2W / 7)
    COMPUTE WS-NUM = 4 * WS-W + 7
    DIVIDE WS-NUM BY 14 GIVING WS-A
    PERFORM NUM-TEXT
    MOVE WS-NTXT TO WS-RESULT
    MOVE F5 TO WS-WANT
    PERFORM CHECK-RESULT.

ONE-DECIMAL.
    MOVE WS-WHOLE TO WS-A
    PERFORM NUM-TEXT
    MOVE WS-FRAC TO WS-F1D
    MOVE SPACES TO WS-RESULT
    STRING FUNCTION TRIM(WS-NTXT) "." WS-F1D DELIMITED BY SIZE INTO WS-RESULT.

TWO-DECIMALS.
    MOVE WS-WHOLE TO WS-A
    PERFORM NUM-TEXT
    MOVE WS-FRAC TO WS-F2D
    MOVE SPACES TO WS-RESULT
    STRING FUNCTION TRIM(WS-NTXT) "." WS-F2D DELIMITED BY SIZE INTO WS-RESULT.
