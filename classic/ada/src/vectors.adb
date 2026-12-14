--  Replays the tab-separated vector files of classic/_vectors against C3L.
--  Usage: vectors <vectors directory>
--  Prints the count of vectors replayed and exits with status 1 on any mismatch.
--  Cases whose input is not an integer (JSON 267.5, "267", null, ...) cannot be written
--  as a Score or Long_Long_Integer; they are counted as not representable, not replayed.

with Ada.Command_Line;
with Ada.Exceptions;
with Ada.Text_IO;
with C3L;

procedure Vectors is
   use C3L;

   HT : constant Character := Character'Val (9);

   Replayed          : Natural := 0;
   Failed            : Natural := 0;
   Not_Representable : Natural := 0;

   --  The Nth tab-separated field of Line.
   function Field (Line : String; N : Positive) return String is
      First : Natural := Line'First;
      Count : Positive := 1;
   begin
      for I in Line'Range loop
         if Line (I) = HT then
            if Count = N then
               return Line (First .. I - 1);
            end if;
            Count := Count + 1;
            First := I + 1;
         end if;
      end loop;
      if Count = N then
         return Line (First .. Line'Last);
      end if;
      raise Program_Error with "missing field " & N'Image;
   end Field;

   function Is_Integer_Text (Text : String) return Boolean is
      Start : Positive := Text'First;
   begin
      if Text'Length = 0 then
         return False;
      end if;
      if Text (Start) = '-' then
         Start := Start + 1;
      end if;
      if Start > Text'Last then
         return False;
      end if;
      return (for all I in Start .. Text'Last => Text (I) in '0' .. '9');
   end Is_Integer_Text;

   function Int (Text : String) return Long_Long_Integer is
     (Long_Long_Integer'Value (Text));

   function Hex_Value (C : Character) return Natural is
     (if C in '0' .. '9' then Character'Pos (C) - Character'Pos ('0')
      else Character'Pos (C) - Character'Pos ('a') + 10);

   --  Decode "x" followed by hex digits into the bytes they stand for.
   function Decode_Hex (Text : String) return String is
      Digits_Only : constant String := Text (Text'First + 1 .. Text'Last);
      Result      : String (1 .. Digits_Only'Length / 2);
   begin
      for I in Result'Range loop
         Result (I) :=
           Character'Val
             (Hex_Value (Digits_Only (Digits_Only'First + 2 * (I - 1))) * 16
              + Hex_Value (Digits_Only (Digits_Only'First + 2 * (I - 1) + 1)));
      end loop;
      return Result;
   end Decode_Hex;

   --  Does Expected hold the score Got, or is it ERR and the operation raised?
   function Same (Got : Integer; Expected : String) return Boolean is
     (Expected /= "ERR" and then Integer'Image (Got) = " " & Expected);

   --  Compare an operation that returns an integer with the expected column.
   --  Run returns the value or raises Invalid_Input.
   generic
      with function Run return Integer;
   function Outcome_Matches (Expected : String) return Boolean;

   function Outcome_Matches (Expected : String) return Boolean is
   begin
      return Same (Run, Expected);
   exception
      when Invalid_Input => return Expected = "ERR";
   end Outcome_Matches;

   --  Reports the first mismatches of a file and keeps the counts.
   procedure Replay (Name : String) is
      File    : Ada.Text_IO.File_Type;
      Bad     : Natural := 0;
      Count   : Natural := 0;
      Skipped : Natural := 0;

      procedure Fail (Line : String; Why : String) is
      begin
         Bad := Bad + 1;
         if Bad <= 10 then
            Ada.Text_IO.Put_Line ("FAIL " & Name & ": " & Line & " " & Why);
         end if;
      end Fail;

      function Check (Line : String) return Boolean;
      --  True if the row was replayed, False if not representable; sets Bad on a mismatch.

      function Check (Line : String) return Boolean is
         F1 : constant String := Field (Line, 1);
         F2 : constant String := Field (Line, 2);
      begin
         if Name = "validate" then
            if F1 = "other" then
               return False;
            end if;
            if Is_Valid (Int (F2)) /= (Field (Line, 3) = "1") then
               Fail (Line, "");
            end if;

         elsif Name = "band" then
            if Band (To_Score (Int (F1))) /= Band_Name'Value (F2) then
               Fail (Line, "");
            end if;

         elsif Name = "parse" then
            declare
               function Run return Integer is (Parse (Decode_Hex (F1)));
               function Matches is new Outcome_Matches (Run);
            begin
               if not Matches (F2) then
                  Fail (Line, "");
               end if;
            end;

         elsif Name = "serialize" then
            if F1 = "other" then
               return False;
            end if;
            declare
               Expected : constant String := Field (Line, 3);
            begin
               if Serialize (To_Score (Int (F2))) /= Expected then
                  Fail (Line, "");
               end if;
            exception
               when Invalid_Input =>
                  if Expected /= "ERR" then
                     Fail (Line, "rejected");
                  end if;
            end;

         elsif Name = "aggregate" then
            declare
               Tokens   : constant String := F1;
               Values   : array (1 .. Tokens'Length) of Long_Long_Integer := (others => 0);
               Count_In : Natural := 0;
               First    : Positive := Tokens'First;
               Integers : Boolean := True;

               procedure Take (Token : String) is
               begin
                  if Is_Integer_Text (Token) then
                     Count_In := Count_In + 1;
                     Values (Count_In) := Int (Token);
                  else
                     Integers := False;
                  end if;
               end Take;
            begin
               if Tokens /= "-" then
                  for I in Tokens'Range loop
                     if Tokens (I) = ',' then
                        Take (Tokens (First .. I - 1));
                        First := I + 1;
                     end if;
                  end loop;
                  Take (Tokens (First .. Tokens'Last));
               end if;
               if not Integers then
                  return False;
               end if;
               declare
                  function Run return Integer is
                     List : Score_Array (1 .. Count_In);
                  begin
                     for I in List'Range loop
                        List (I) := To_Score (Values (I));
                     end loop;
                     return Aggregate (List);
                  end Run;
                  function Matches is new Outcome_Matches (Run);
               begin
                  if not Matches (F2) then
                     Fail (Line, "");
                  end if;
               end;
            end;

         elsif Name = "from_scale" then
            declare
               Expected : constant String := Field (Line, 7);
               function Run return Integer is
                 (From_Scale
                    (Int (Field (Line, 3)), Natural'Value (Field (Line, 4)),
                     Int (Field (Line, 5)), Natural'Value (Field (Line, 6))));
               function Matches is new Outcome_Matches (Run);
            begin
               if not Matches (Expected) then
                  Fail (Line, "");
               end if;
            end;

         elsif Name = "rounded" then
            declare
               W : constant Score := To_Score (Int (F1));
            begin
               if Half_Steps (W) /= Integer'Value (F2)
                 or else Quarter_Steps (W) /= Integer'Value (Field (Line, 3))
                 or else Tenths (W) /= Integer'Value (Field (Line, 4))
                 or else Hundred_Point (W) /= Integer'Value (Field (Line, 5))
                 or else Half_Text (Half_Steps (W)) /= Field (Line, 6)
                 or else Quarter_Text (Quarter_Steps (W)) /= Field (Line, 7)
                 or else Ten_Text (Tenths (W)) /= Field (Line, 8)
               then
                  Fail (Line, "");
               end if;
            end;
         end if;
         return True;
      exception
         when E : others =>
            Fail (Line, "raised " & Ada.Exceptions.Exception_Name (E));
            return True;
      end Check;

   begin
      Ada.Text_IO.Open
        (File, Ada.Text_IO.In_File, Ada.Command_Line.Argument (1) & "/" & Name & ".tsv");
      while not Ada.Text_IO.End_Of_File (File) loop
         declare
            Line : constant String := Ada.Text_IO.Get_Line (File);
         begin
            if Line'Length > 0 then
               if Check (Line) then
                  Count := Count + 1;
               else
                  Skipped := Skipped + 1;
               end if;
            end if;
         end;
      end loop;
      Ada.Text_IO.Close (File);
      Ada.Text_IO.Put_Line
        (Name & ":" & Natural'Image (Count - Bad) & "/" & Natural'Image (Count) & " passed"
         & (if Skipped > 0 then "," & Natural'Image (Skipped) & " not representable" else ""));
      Replayed := Replayed + Count;
      Failed := Failed + Bad;
      Not_Representable := Not_Representable + Skipped;
   end Replay;

begin
   if Ada.Command_Line.Argument_Count /= 1 then
      Ada.Text_IO.Put_Line ("usage: vectors <vectors directory>");
      Ada.Command_Line.Set_Exit_Status (2);
      return;
   end if;
   Replay ("validate");
   Replay ("band");
   Replay ("parse");
   Replay ("serialize");
   Replay ("aggregate");
   Replay ("from_scale");
   Replay ("rounded");
   Ada.Text_IO.Put_Line
     ("c3l ada:" & Natural'Image (Replayed) & " vectors replayed," & Natural'Image (Failed)
      & " failed," & Natural'Image (Not_Representable) & " not representable");
   if Failed > 0 then
      Ada.Command_Line.Set_Exit_Status (1);
   end if;
end Vectors;
