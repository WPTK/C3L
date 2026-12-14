--  Executable statement of the facts: compiled with -gnata, so every contract and every
--  ghost lemma postcondition in C3L is checked at run time for all inputs below.
--  This is not a proof; it is the fallback and the cross-check for the proofs.

pragma SPARK_Mode (Off);

with Ada.Text_IO; use Ada.Text_IO;
with C3L;         use C3L;

procedure Check_All is
   Changed : Natural := 0;
begin
   Lemma_Boundaries;

   for W in Score loop
      Lemma_One_Band (W);
      Lemma_Parse_Serialize (W);
      Lemma_No_Half (W);
      Lemma_Clamp (W);
      Lemma_Round_Trip (W);
      if Changes_Band (W) then
         Changed := Changed + 1;
      end if;
   end loop;

   --  P3: every numeral of up to three digits parses to 0 or a score.
   for Len in 0 .. 3 loop
      for D2 in Numeral_Digit loop
         for D1 in Numeral_Digit loop
            for D0 in Numeral_Digit loop
               Lemma_Parse_Range ((Len => Len, D2 => D2, D1 => D1, D0 => D0));
            end loop;
         end loop;
      end loop;
   end loop;

   --  P4: the mean of every pair of scores, and of n scores for every sum, n up to 20.
   for A in Score loop
      for B in Score loop
         declare
            M : constant Score := Mean (A + B, 2);
         begin
            null;
         end;
      end loop;
   end loop;
   for N in 1 .. 20 loop
      for Sum in N .. 350 * N loop
         declare
            M : constant Score := Mean (Sum, N);
         begin
            null;
         end;
      end loop;
   end loop;

   --  P5: from_scale for every maximum 1 .. 1000 and value 0 .. maximum.
   for M in 1 .. 1_000 loop
      for S in 0 .. M loop
         declare
            R : constant Score := From_Scale (S, M);
         begin
            null;
         end;
      end loop;
   end loop;

   if Changed /= 32 then
      Put_Line ("FAIL: expected 32 scores to change band, got" & Natural'Image (Changed));
      raise Program_Error;
   end if;
   Put_Line ("ok: all contracts hold for every score; 32 scores change band");
end Check_All;
