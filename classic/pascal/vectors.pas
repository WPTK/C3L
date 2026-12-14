{ Replays the tab-separated vector files of classic/_vectors against the C3L unit.
  Usage: vectors <vectors directory>
  Prints the count of vectors replayed and exits with status 1 on any mismatch.
  Cases whose input is not an integer (JSON 267.5, "267", null, ...) cannot be written as a
  TScore or Int64; they are counted as not representable, not replayed. }
program Vectors;

{$mode objfpc}{$H+}

uses
  SysUtils, Classes, C3L;

var
  Dir: string;
  Replayed, Failed, NotRepresentable: Integer;

{ The Nth (1-based) tab-separated field of Line. }
function Field(const Line: string; N: Integer): string;
var
  I, First, Count: Integer;
begin
  First := 1;
  Count := 1;
  for I := 1 to Length(Line) do
    if Line[I] = #9 then
    begin
      if Count = N then
        Exit(Copy(Line, First, I - First));
      Inc(Count);
      First := I + 1;
    end;
  if Count = N then
    Exit(Copy(Line, First, Length(Line)));
  raise Exception.Create('missing field');
end;

function IsIntegerText(const Text: string): Boolean;
var
  I, Start: Integer;
begin
  Start := 1;
  if (Length(Text) > 0) and (Text[1] = '-') then
    Start := 2;
  Result := Length(Text) >= Start;
  for I := Start to Length(Text) do
    if not (Text[I] in ['0'..'9']) then
      Result := False;
end;

function DecodeHex(const Text: string): RawByteString;
var
  I: Integer;
begin
  { Text is 'x' followed by hex digits. }
  SetLength(Result, (Length(Text) - 1) div 2);
  for I := 1 to Length(Result) do
    Result[I] := Chr(StrToInt('$' + Copy(Text, 2 * I, 2)));
end;

{ Replays one file. Check returns False when a row is not representable; it calls Fail on a mismatch. }
procedure Replay(const Name: string);
var
  Lines: TStringList;
  Line: string;
  Bad, Count, Skipped, K: Integer;

  procedure Fail(const Why: string);
  begin
    Inc(Bad);
    if Bad <= 10 then
      WriteLn('FAIL ', Name, ': ', Line, ' ', Why);
  end;

  { Run the operation and compare with Expected: ERR means EInvalidInput. }
  procedure CheckValue(Got: Integer; const Expected: string);
  begin
    if (Expected = 'ERR') or (IntToStr(Got) <> Expected) then
      Fail('got ' + IntToStr(Got));
  end;

  function Check: Boolean;
  var
    Expected, Tokens, Token: string;
    Values: array of Int64;
    List: TScoreArray;
    I, First: Integer;
    W: TScore;
  begin
    Result := True;
    try
      if Name = 'validate' then
      begin
        if Field(Line, 1) = 'other' then
          Exit(False);
        if IsValid(StrToInt64(Field(Line, 2))) <> (Field(Line, 3) = '1') then
          Fail('');
      end
      else if Name = 'band' then
      begin
        if BandName(ToScore(StrToInt(Field(Line, 1)))) <> Field(Line, 2) then
          Fail('');
      end
      else if Name = 'parse' then
      begin
        Expected := Field(Line, 2);
        try
          CheckValue(Parse(DecodeHex(Field(Line, 1))), Expected);
        except
          on EInvalidInput do
            if Expected <> 'ERR' then
              Fail('rejected');
        end;
      end
      else if Name = 'serialize' then
      begin
        if Field(Line, 1) = 'other' then
          Exit(False);
        Expected := Field(Line, 3);
        try
          if Serialize(ToScore(StrToInt64(Field(Line, 2)))) <> Expected then
            Fail('');
        except
          on EInvalidInput do
            if Expected <> 'ERR' then
              Fail('rejected');
        end;
      end
      else if Name = 'aggregate' then
      begin
        Tokens := Field(Line, 1);
        Expected := Field(Line, 2);
        SetLength(Values, 0);
        if Tokens <> '-' then
        begin
          First := 1;
          for I := 1 to Length(Tokens) + 1 do
            if (I > Length(Tokens)) or (Tokens[I] = ',') then
            begin
              Token := Copy(Tokens, First, I - First);
              if not IsIntegerText(Token) then
                Exit(False);
              SetLength(Values, Length(Values) + 1);
              Values[High(Values)] := StrToInt64(Token);
              First := I + 1;
            end;
        end;
        try
          SetLength(List, Length(Values));
          for I := 0 to High(Values) do
            List[I] := ToScore(Values[I]);
          CheckValue(Aggregate(List), Expected);
        except
          on EInvalidInput do
            if Expected <> 'ERR' then
              Fail('rejected');
        end;
      end
      else if Name = 'from_scale' then
      begin
        Expected := Field(Line, 7);
        try
          CheckValue(FromScale(StrToInt64(Field(Line, 3)), StrToInt(Field(Line, 4)),
            StrToInt64(Field(Line, 5)), StrToInt(Field(Line, 6))), Expected);
        except
          on EInvalidInput do
            if Expected <> 'ERR' then
              Fail('rejected');
        end;
      end
      else if Name = 'rounded' then
      begin
        W := ToScore(StrToInt(Field(Line, 1)));
        if (HalfSteps(W) <> StrToInt(Field(Line, 2))) or
          (QuarterSteps(W) <> StrToInt(Field(Line, 3))) or
          (Tenths(W) <> StrToInt(Field(Line, 4))) or
          (HundredPoint(W) <> StrToInt(Field(Line, 5))) or
          (HalfText(HalfSteps(W)) <> Field(Line, 6)) or
          (QuarterText(QuarterSteps(W)) <> Field(Line, 7)) or
          (TenText(Tenths(W)) <> Field(Line, 8)) then
          Fail('');
      end;
    except
      on E: Exception do
        Fail('raised ' + E.ClassName + ': ' + E.Message);
    end;
  end;

begin
  Lines := TStringList.Create;
  try
    Lines.LoadFromFile(Dir + '/' + Name + '.tsv');
    Bad := 0;
    Count := 0;
    Skipped := 0;
    for K := 0 to Lines.Count - 1 do
    begin
      Line := Lines[K];
      if Line = '' then
        Continue;
      if Check then
        Inc(Count)
      else
        Inc(Skipped);
    end;
  finally
    Lines.Free;
  end;
  Write(Name, ': ', Count - Bad, '/', Count, ' passed');
  if Skipped > 0 then
    Write(', ', Skipped, ' not representable');
  WriteLn;
  Replayed := Replayed + Count;
  Failed := Failed + Bad;
  NotRepresentable := NotRepresentable + Skipped;
end;

begin
  if ParamCount <> 1 then
  begin
    WriteLn('usage: vectors <vectors directory>');
    Halt(2);
  end;
  Dir := ParamStr(1);
  Replayed := 0;
  Failed := 0;
  NotRepresentable := 0;
  Replay('validate');
  Replay('band');
  Replay('parse');
  Replay('serialize');
  Replay('aggregate');
  Replay('from_scale');
  Replay('rounded');
  WriteLn('c3l pascal: ', Replayed, ' vectors replayed, ', Failed, ' failed, ',
    NotRepresentable, ' not representable');
  if Failed > 0 then
    Halt(1);
end.
