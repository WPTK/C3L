{ C3L, the 350-point rating scale, as a Free Pascal unit.

  Every rounding is round half up in integer arithmetic:
  round_half_up(A / B) = (2 * A + B) div (2 * B) for A >= 0 and B > 0.
  A TScore cannot hold a value outside 1..350, so an operation that takes a TScore has no
  invalid input left to reject. The operations that start from untyped numbers or text raise
  EInvalidInput instead. }
unit C3L;

{$mode objfpc}{$H+}

interface

uses
  SysUtils;

type
  TScore = 1..350;
  TBandIndex = 1..5;
  THalfSteps = 0..10;      { steps of 0.5 star }
  TQuarterSteps = 1..20;   { steps of 0.25 star }
  TTenths = 0..100;        { steps of 0.1 on the 10-point scale }
  THundred = 0..100;       { the 100-point integer value }
  TScoreArray = array of TScore;

  EInvalidInput = class(Exception);

const
  BandNames: array[TBandIndex] of string = ('Poor', 'Fair', 'Average', 'Good', 'Excellent');

{ Is Value an integer from 1 to 350? }
function IsValid(Value: Int64): Boolean;

{ Value as a TScore, or EInvalidInput. }
function ToScore(Value: Int64): TScore;

{ ceil(W / 70): 1 for Poor to 5 for Excellent. }
function BandNumber(W: TScore): TBandIndex;
function BandName(W: TScore): string;

{ '267/350'. }
function Serialize(W: TScore): string;

{ Strict parser: exactly one '/', denominator exactly '350', numerator of 1 to 3 ASCII digits
  without a leading zero, 1 to 350. Anything else is EInvalidInput. }
function Parse(const Text: RawByteString): TScore;

{ Mean of one or more scores, rounded half up. An empty array is EInvalidInput. }
function Aggregate(const Scores: TScoreArray): TScore;

{ Value S = ValueUnits / 10^ValuePlaces on a scale with maximum M = MaxUnits / 10^MaxPlaces.
  W = max(1, round_half_up(350 * S / M)), for M > 0 and 0 <= S <= M; otherwise EInvalidInput. }
function FromScale(ValueUnits: Int64; ValuePlaces: Integer; MaxUnits: Int64;
  MaxPlaces: Integer): TScore;

{ The four rounded variants, in whole steps. }
function HalfSteps(W: TScore): THalfSteps;
function QuarterSteps(W: TScore): TQuarterSteps;
function Tenths(W: TScore): TTenths;
function HundredPoint(W: TScore): THundred;

{ Steps as text: 5 half steps is '2.5', 17 quarter steps is '4.25', 76 tenths is '7.6'. }
function HalfText(Steps: THalfSteps): string;
function QuarterText(Steps: TQuarterSteps): string;
function TenText(Steps: TTenths): string;

implementation

function RoundHalfUp(A, B: Int64): Int64;
begin
  Result := (2 * A + B) div (2 * B);
end;

function IsValid(Value: Int64): Boolean;
begin
  Result := (Value >= Low(TScore)) and (Value <= High(TScore));
end;

function ToScore(Value: Int64): TScore;
begin
  if not IsValid(Value) then
    raise EInvalidInput.Create('not a valid C3L score');
  Result := Value;
end;

function BandNumber(W: TScore): TBandIndex;
begin
  Result := (W + 69) div 70;
end;

function BandName(W: TScore): string;
begin
  Result := BandNames[BandNumber(W)];
end;

function Serialize(W: TScore): string;
begin
  Result := IntToStr(W) + '/350';
end;

function Parse(const Text: RawByteString): TScore;
var
  Slash, I, Count, Value: Integer;
  Numerator: RawByteString;
begin
  Slash := 0;
  for I := 1 to Length(Text) do
    if Text[I] = '/' then
    begin
      if Slash <> 0 then
        raise EInvalidInput.Create('more than one /');
      Slash := I;
    end;
  if (Slash = 0) or (Copy(Text, Slash + 1, Length(Text)) <> '350') then
    raise EInvalidInput.Create('denominator must be exactly 350');
  Numerator := Copy(Text, 1, Slash - 1);
  Count := Length(Numerator);
  if (Count < 1) or (Count > 3) or not (Numerator[1] in ['1'..'9']) then
    raise EInvalidInput.Create('numerator needs 1 to 3 digits and no leading zero');
  Value := 0;
  for I := 1 to Count do
  begin
    if not (Numerator[I] in ['0'..'9']) then
      raise EInvalidInput.Create('numerator must be ASCII digits');
    Value := Value * 10 + (Ord(Numerator[I]) - Ord('0'));
  end;
  if Value > 350 then
    raise EInvalidInput.Create('numerator over 350');
  Result := Value;
end;

function Aggregate(const Scores: TScoreArray): TScore;
var
  Sum: Int64;
  I: Integer;
begin
  if Length(Scores) = 0 then
    raise EInvalidInput.Create('no scores');
  Sum := 0;
  for I := 0 to High(Scores) do
    Sum := Sum + Scores[I];
  Result := RoundHalfUp(Sum, Length(Scores));
end;

function PowerOfTen(Places: Integer): Int64;
var
  I: Integer;
begin
  Result := 1;
  for I := 1 to Places do
    Result := Result * 10;
end;

function FromScale(ValueUnits: Int64; ValuePlaces: Integer; MaxUnits: Int64;
  MaxPlaces: Integer): TScore;
var
  S, M, W: Int64;
begin
  if (MaxUnits <= 0) or (ValueUnits < 0) then
    raise EInvalidInput.Create('bad scale');
  S := ValueUnits * PowerOfTen(MaxPlaces);
  M := MaxUnits * PowerOfTen(ValuePlaces);
  if S > M then
    raise EInvalidInput.Create('value outside the scale');
  W := RoundHalfUp(350 * S, M);
  if W < 1 then
    W := 1;
  Result := W;
end;

function HalfSteps(W: TScore): THalfSteps;
begin
  Result := RoundHalfUp(2 * W, 70);
end;

function QuarterSteps(W: TScore): TQuarterSteps;
var
  Q: Int64;
begin
  Q := RoundHalfUp(4 * W, 70);
  if Q < 1 then
    Q := 1;
  if Q > 20 then
    Q := 20;
  Result := Q;
end;

function Tenths(W: TScore): TTenths;
begin
  Result := RoundHalfUp(10 * W, 35);
end;

function HundredPoint(W: TScore): THundred;
begin
  Result := RoundHalfUp(2 * W, 7);
end;

function HalfText(Steps: THalfSteps): string;
begin
  Result := IntToStr(Steps div 2) + '.' + IntToStr((Steps mod 2) * 5);
end;

function QuarterText(Steps: TQuarterSteps): string;
begin
  Result := IntToStr(Steps div 4) + '.' + Format('%.2d', [(Steps mod 4) * 25]);
end;

function TenText(Steps: TTenths): string;
begin
  Result := IntToStr(Steps div 10) + '.' + IntToStr(Steps mod 10);
end;

end.
