--  C3L, the 350-point rating scale.
--
--  Every rounding is round half up in integer arithmetic:
--  round_half_up (A / B) = (2 * A + B) / (2 * B) for A >= 0 and B > 0.
--  A Score cannot hold a value outside 1 .. 350, so an operation that takes a Score
--  has no invalid input left to reject. The operations that start from untyped
--  numbers or text raise Invalid_Input instead.

package C3L is

   subtype Score is Integer range 1 .. 350;

   type Band_Name is (Poor, Fair, Average, Good, Excellent);

   subtype Band_Index is Integer range 1 .. 5;

   Invalid_Input : exception;

   type Score_Array is array (Positive range <>) of Score;

   --  Is Value an integer from 1 to 350?
   function Is_Valid (Value : Long_Long_Integer) return Boolean;

   --  Value as a Score, or Invalid_Input.
   function To_Score (Value : Long_Long_Integer) return Score;

   --  ceil (W / 70): 1 for Poor to 5 for Excellent.
   function Band_Number (W : Score) return Band_Index;

   function Band (W : Score) return Band_Name;

   --  "267/350".
   function Serialize (W : Score) return String;

   --  Strict parser: exactly one "/", denominator exactly "350", numerator of 1 to 3
   --  ASCII digits without a leading zero, 1 to 350. Anything else is Invalid_Input.
   function Parse (Text : String) return Score;

   --  Mean of one or more scores, rounded half up. An empty array is Invalid_Input.
   function Aggregate (Scores : Score_Array) return Score;

   --  Value S = Value_Units / 10 ** Value_Places on a scale with maximum
   --  M = Max_Units / 10 ** Max_Places.
   --  W = max (1, round_half_up (350 * S / M)), for M > 0 and 0 <= S <= M;
   --  otherwise Invalid_Input.
   function From_Scale
     (Value_Units  : Long_Long_Integer;
      Value_Places : Natural;
      Max_Units    : Long_Long_Integer;
      Max_Places   : Natural) return Score;

   --  The four rounded variants, in whole steps.
   subtype Half_Step_Count is Integer range 0 .. 10;       --  steps of 0.5 star
   subtype Quarter_Step_Count is Integer range 1 .. 20;    --  steps of 0.25 star
   subtype Tenth_Count is Integer range 0 .. 100;          --  steps of 0.1 on the 10-point scale
   subtype Hundred_Count is Integer range 0 .. 100;        --  the 100-point integer value

   function Half_Steps (W : Score) return Half_Step_Count;
   function Quarter_Steps (W : Score) return Quarter_Step_Count;
   function Tenths (W : Score) return Tenth_Count;
   function Hundred_Point (W : Score) return Hundred_Count;

   --  Steps as text: 5 half steps is "2.5", 17 quarter steps is "4.25", 76 tenths is "7.6".
   function Half_Text (Steps : Half_Step_Count) return String;
   function Quarter_Text (Steps : Quarter_Step_Count) return String;
   function Ten_Text (Steps : Tenth_Count) return String;

end C3L;
