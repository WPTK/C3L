--  C3L over integers, as a SPARK package with contracts.
--  Round half up of a/b is (2a + b) / (2b); every operand is non-negative, so Ada's
--  integer division (truncation) is floor division.
--  Each Lemma_* procedure is a ghost procedure with an empty body: GNATprove proves its
--  postcondition for every value of the parameter, and with -gnata the same postcondition
--  is checked at run time for the values check_all.adb passes.

package C3L with SPARK_Mode is

   subtype Score is Integer range 1 .. 350;
   subtype Band_Number is Integer range 1 .. 5;
   subtype Units is Integer range 1 .. 20;
   subtype Numeral_Digit is Integer range 0 .. 9;

   --  ---- arithmetic ----

   function Round_Div (A : Natural; B : Positive) return Natural is
     ((2 * A + B) / (2 * B))
   with Pre => A <= 500_000_000 and then B <= 500_000_000;

   function Band (W : Score) return Band_Number is ((W + 69) / 70);

   function In_Band (W : Score; B : Band_Number) return Boolean is
     (W in 70 * (B - 1) + 1 .. 70 * B);

   function Band_Count (W : Score) return Natural is
     (Boolean'Pos (In_Band (W, 1)) + Boolean'Pos (In_Band (W, 2))
      + Boolean'Pos (In_Band (W, 3)) + Boolean'Pos (In_Band (W, 4))
      + Boolean'Pos (In_Band (W, 5)));

   function Q_Raw (W : Score) return Natural is (Round_Div (4 * W, 70));

   function Q_Units (W : Score) return Units is
     (Integer'Max (1, Integer'Min (20, Q_Raw (W))));

   function Back (Q : Units) return Score is
     (Integer'Max (1, Round_Div (350 * Q, 20)));

   function Round_Trip (W : Score) return Score is (Back (Q_Units (W)));

   function Changes_Band (W : Score) return Boolean is
     (Band (Round_Trip (W)) /= Band (W));

   function In_Change_Set (W : Score) return Boolean is
     (W in 71 .. 78 | 141 .. 148 | 211 .. 218 | 281 .. 288);

   function From_Scale (S : Natural; M : Positive) return Score is
     (Integer'Max (1, Round_Div (350 * S, M)))
   with Pre => M <= 1_000_000 and then S <= M;

   --  The rounded mean of N scores whose sum is Sum.
   function Mean (Sum : Natural; N : Positive) return Score is
     (Round_Div (Sum, N))
   with Pre => N <= 1_000_000 and then Sum >= N and then Sum <= 350 * N;

   --  A rounded variant round (K * W / B) lands exactly on a half.
   function On_Half (K : Positive; B : Positive; W : Score) return Boolean is
     ((2 * K * W) mod (2 * B) = B)
   with Pre => K <= 10 and then B <= 70;

   --  ---- serialization as a digit string ("/350" is a constant, not modelled) ----

   type Numeral is record
      Len : Integer range 0 .. 3;
      D2  : Numeral_Digit;
      D1  : Numeral_Digit;
      D0  : Numeral_Digit;
   end record;

   function Serialize (W : Score) return Numeral is
     (Len => (if W < 10 then 1 elsif W < 100 then 2 else 3),
      D2  => W / 100,
      D1  => (W / 10) mod 10,
      D0  => W mod 10);

   --  Returns the score, or 0 when the digit string is rejected: empty, a leading zero, or
   --  a value over 350.
   function Parse (N : Numeral) return Natural is
     (if N.Len = 0
        or else (N.Len = 3 and then N.D2 = 0)
        or else (N.Len = 2 and then N.D1 = 0)
        or else (N.Len = 1 and then N.D0 = 0)
        or else 100 * N.D2 + 10 * N.D1 + N.D0 > 350
      then 0
      else 100 * N.D2 + 10 * N.D1 + N.D0);

   --  ---- the facts ----

   --  P1: every score is in exactly one band, and Band names it.
   procedure Lemma_One_Band (W : Score)
   with Ghost, Global => null,
        Post => Band_Count (W) = 1 and then In_Band (W, Band (W));

   --  P2: the boundaries.
   procedure Lemma_Boundaries
   with Ghost, Global => null,
        Post => Band (1) = 1 and Band (70) = 1 and Band (71) = 2
                and Band (140) = 2 and Band (141) = 3 and Band (210) = 3
                and Band (211) = 4 and Band (280) = 4 and Band (281) = 5
                and Band (350) = 5;

   --  P3: parse (serialize (W)) = W, and parse never returns a non-score.
   procedure Lemma_Parse_Serialize (W : Score)
   with Ghost, Global => null,
        Post => Parse (Serialize (W)) = W;

   procedure Lemma_Parse_Range (N : Numeral)
   with Ghost, Global => null,
        Post => Parse (N) = 0 or else Parse (N) in Score;

   --  P6: no rounded variant lands exactly on a half.
   procedure Lemma_No_Half (W : Score)
   with Ghost, Global => null,
        Post => not On_Half (2, 70, W) and then not On_Half (4, 70, W)
                and then not On_Half (10, 35, W) and then not On_Half (2, 7, W);

   --  P7: the clamp changes the result exactly for scores 1 .. 8; the raw value never
   --  passes 20.
   procedure Lemma_Clamp (W : Score)
   with Ghost, Global => null,
        Post => (Q_Units (W) /= Q_Raw (W)) = (W <= 8) and then Q_Raw (W) <= 20;

   --  P8: the band changes exactly on the 32-score change set, always to the band below.
   procedure Lemma_Round_Trip (W : Score)
   with Ghost, Global => null,
        Post => Changes_Band (W) = In_Change_Set (W)
                and then (if Changes_Band (W)
                          then Band (Round_Trip (W)) = Band (W) - 1);

end C3L;
