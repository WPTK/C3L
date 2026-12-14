with Ada.Strings;
with Ada.Strings.Fixed;

package body C3L is

   subtype Wide is Long_Long_Integer;

   --  Round half up of A / B for A >= 0 and B > 0.
   function Round_Half_Up (A, B : Wide) return Wide is
     ((2 * A + B) / (2 * B));

   function Image (N : Integer) return String is
     (Ada.Strings.Fixed.Trim (Integer'Image (N), Ada.Strings.Left));

   function Is_Valid (Value : Long_Long_Integer) return Boolean is
     (Value in 1 .. 350);

   function To_Score (Value : Long_Long_Integer) return Score is
   begin
      if not Is_Valid (Value) then
         raise Invalid_Input;
      end if;
      return Score (Value);
   end To_Score;

   function Band_Number (W : Score) return Band_Index is
     ((W + 69) / 70);

   function Band (W : Score) return Band_Name is
     (Band_Name'Val (Band_Number (W) - 1));

   function Serialize (W : Score) return String is
     (Image (W) & "/350");

   function Parse (Text : String) return Score is
      Slash : Natural := 0;
   begin
      for I in Text'Range loop
         if Text (I) = '/' then
            if Slash /= 0 then
               raise Invalid_Input;
            end if;
            Slash := I;
         end if;
      end loop;

      if Slash = 0 or else Text (Slash + 1 .. Text'Last) /= "350" then
         raise Invalid_Input;
      end if;

      declare
         Numerator : constant String := Text (Text'First .. Slash - 1);
         Value     : Natural := 0;
      begin
         if Numerator'Length not in 1 .. 3 or else Numerator (Numerator'First) not in '1' .. '9' then
            raise Invalid_Input;
         end if;
         for C of Numerator loop
            if C not in '0' .. '9' then
               raise Invalid_Input;
            end if;
            Value := Value * 10 + (Character'Pos (C) - Character'Pos ('0'));
         end loop;
         if Value > 350 then
            raise Invalid_Input;
         end if;
         return Value;
      end;
   end Parse;

   function Aggregate (Scores : Score_Array) return Score is
      Sum : Wide := 0;
   begin
      if Scores'Length = 0 then
         raise Invalid_Input;
      end if;
      for S of Scores loop
         Sum := Sum + Wide (S);
      end loop;
      return Score (Round_Half_Up (Sum, Wide (Scores'Length)));
   end Aggregate;

   function Power_Of_Ten (Places : Natural) return Wide is
      Result : Wide := 1;
   begin
      for I in 1 .. Places loop
         Result := Result * 10;
      end loop;
      return Result;
   end Power_Of_Ten;

   function From_Scale
     (Value_Units  : Long_Long_Integer;
      Value_Places : Natural;
      Max_Units    : Long_Long_Integer;
      Max_Places   : Natural) return Score
   is
   begin
      if Max_Units <= 0 or else Value_Units < 0 then
         raise Invalid_Input;
      end if;
      declare
         S : constant Wide := Value_Units * Power_Of_Ten (Max_Places);
         M : constant Wide := Max_Units * Power_Of_Ten (Value_Places);
      begin
         if S > M then
            raise Invalid_Input;
         end if;
         return Score (Wide'Max (1, Round_Half_Up (350 * S, M)));
      end;
   end From_Scale;

   function Half_Steps (W : Score) return Half_Step_Count is
     (Half_Step_Count (Round_Half_Up (2 * Wide (W), 70)));

   function Quarter_Steps (W : Score) return Quarter_Step_Count is
     (Quarter_Step_Count (Wide'Min (20, Wide'Max (1, Round_Half_Up (4 * Wide (W), 70)))));

   function Tenths (W : Score) return Tenth_Count is
     (Tenth_Count (Round_Half_Up (10 * Wide (W), 35)));

   function Hundred_Point (W : Score) return Hundred_Count is
     (Hundred_Count (Round_Half_Up (2 * Wide (W), 7)));

   function Half_Text (Steps : Half_Step_Count) return String is
     (Image (Steps / 2) & "." & Image ((Steps rem 2) * 5));

   function Quarter_Text (Steps : Quarter_Step_Count) return String is
      Fraction : constant Natural := (Steps rem 4) * 25;
   begin
      return Image (Steps / 4) & "." & (if Fraction < 10 then "0" else "") & Image (Fraction);
   end Quarter_Text;

   function Ten_Text (Steps : Tenth_Count) return String is
     (Image (Steps / 10) & "." & Image (Steps rem 10));

end C3L;
