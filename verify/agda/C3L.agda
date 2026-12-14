{-# OPTIONS --safe --without-K #-}

-- C3L over the natural numbers. Only Agda.Builtin modules are used, so the file needs no
-- library. Round half up of a/b is (2a + b) div (2b).
--
-- Each finite fact is a Bool-valued predicate P. "T (allUpTo P n)" is checked by the type
-- checker (the proof term is `tt`, accepted only if the expression computes to true), and
-- `soundUpTo` turns it into the statement "for every w, 1 <= w <= n, T (P w)". The facts
-- that quantify over all numbers (none in this file) would need induction; here every
-- quantifier is over a finite range, so the proofs are exhaustive checks by computation,
-- with the soundness of the checker itself proved once, for every n.

module C3L where

open import Agda.Builtin.Nat using (Nat; zero; suc; _+_; _*_; _-_; div-helper; mod-helper)
open import Agda.Builtin.Nat using () renaming (_<_ to _<ᵇ_; _==_ to _≡ᵇ_)
open import Agda.Builtin.Bool using (Bool; true; false)
open import Agda.Builtin.Equality using (_≡_; refl)
open import Agda.Builtin.Unit using (⊤; tt)

------------------------------------------------------------------------
-- Booleans, truth, order

data ⊥ : Set where

T : Bool → Set
T true  = ⊤
T false = ⊥

infixr 6 _∧_
infixr 5 _∨_

_∧_ : Bool → Bool → Bool
true  ∧ b = b
false ∧ b = false

_∨_ : Bool → Bool → Bool
true  ∨ b = true
false ∨ b = b

not : Bool → Bool
not true  = false
not false = true

ite : {A : Set} → Bool → A → A → A
ite true  x y = x
ite false x y = y

-- equivalence of two Booleans
_↔_ : Bool → Bool → Bool
a ↔ b = (a ∧ b) ∨ (not a ∧ not b)

b2n : Bool → Nat
b2n true  = 1
b2n false = 0

data _≤_ : Nat → Nat → Set where
  z≤n : ∀ {n} → zero ≤ n
  s≤s : ∀ {m n} → m ≤ n → suc m ≤ suc n

data _⊎_ (A B : Set) : Set where
  inj₁ : A → A ⊎ B
  inj₂ : B → A ⊎ B

andL : ∀ a b → T (a ∧ b) → T a
andL true  b p = tt
andL false b ()

andR : ∀ a b → T (a ∧ b) → T b
andR true  b p = p
andR false b ()

le-case : ∀ {w n} → w ≤ suc n → (w ≡ suc n) ⊎ (w ≤ n)
le-case {zero}  {n}     z≤n       = inj₂ z≤n
le-case {suc w} {zero}  (s≤s z≤n) = inj₁ refl
le-case {suc w} {suc n} (s≤s p) with le-case p
... | inj₁ refl = inj₁ refl
... | inj₂ q    = inj₂ (s≤s q)

------------------------------------------------------------------------
-- The finite-range checker and its soundness (proved for every f and n)

allUpTo : (Nat → Bool) → Nat → Bool
allUpTo f zero    = true
allUpTo f (suc n) = f (suc n) ∧ allUpTo f n

soundUpTo : ∀ f n → T (allUpTo f n) → ∀ w → 1 ≤ w → w ≤ n → T (f w)
soundUpTo f zero    p zero    () w≤n
soundUpTo f zero    p (suc w) 1≤w ()
soundUpTo f (suc n) p w 1≤w w≤sn with le-case w≤sn
... | inj₁ refl = andL (f (suc n)) (allUpTo f n) p
... | inj₂ w≤n  = soundUpTo f n (andR (f (suc n)) (allUpTo f n) p) w 1≤w w≤n

sound2 : ∀ (P : Nat → Nat → Bool) m n →
         T (allUpTo (λ a → allUpTo (λ b → P a b) n) m) →
         ∀ a b → 1 ≤ a → a ≤ m → 1 ≤ b → b ≤ n → T (P a b)
sound2 P m n p a b 1≤a a≤m 1≤b b≤n =
  soundUpTo (λ b → P a b) n (soundUpTo (λ a → allUpTo (λ b → P a b) n) m p a 1≤a a≤m) b 1≤b b≤n

------------------------------------------------------------------------
-- Definitions (round half up, bands, quarter units, round trip)

div : Nat → Nat → Nat
div n zero    = 0
div n (suc m) = div-helper 0 m n m

mod : Nat → Nat → Nat
mod n zero    = 0
mod n (suc m) = mod-helper 0 m n m

-- round half up of a / b
rdiv : Nat → Nat → Nat
rdiv a b = div (2 * a + b) (2 * b)

-- 1 <= w <= 350
valid : Nat → Bool
valid w = (0 <ᵇ w) ∧ (w <ᵇ 351)

-- band number 1..5 = ceil (w / 70)
band : Nat → Nat
band w = div (w + 69) 70

-- the five bands as ranges, independent of the formula
inBand : Nat → Nat → Bool
inBand w b = (70 * (b - 1) <ᵇ w) ∧ (w <ᵇ 70 * b + 1)

bandCount : Nat → Nat
bandCount w = b2n (inBand w 1) + b2n (inBand w 2) + b2n (inBand w 3)
            + b2n (inBand w 4) + b2n (inBand w 5)

qraw : Nat → Nat
qraw w = rdiv (4 * w) 70

-- quarter units, clamped to 1..20
q : Nat → Nat
q w = ite (qraw w <ᵇ 1) 1 (ite (20 <ᵇ qraw w) 20 (qraw w))

back : Nat → Nat
back u = ite (rdiv (350 * u) 20 <ᵇ 1) 1 (rdiv (350 * u) 20)

rt : Nat → Nat
rt w = back (q w)

fromScale : Nat → Nat → Nat
fromScale s m = ite (rdiv (350 * s) m <ᵇ 1) 1 (rdiv (350 * s) m)

changedBand : Nat → Bool
changedBand w = not (band (rt w) ≡ᵇ band w)

inSet : Nat → Bool
inSet w = ((70 <ᵇ w) ∧ (w <ᵇ 79)) ∨ ((140 <ᵇ w) ∧ (w <ᵇ 149))
        ∨ ((210 <ᵇ w) ∧ (w <ᵇ 219)) ∨ ((280 <ᵇ w) ∧ (w <ᵇ 289))

-- a rounded variant round (k*w/b) lands exactly on a half
onHalf : Nat → Nat → Nat → Bool
onHalf k b w = mod (2 * k * w) (2 * b) ≡ᵇ b

-- serialization as a digit string: len digits, no leading zero; "/350" is constant
record Numeral : Set where
  constructor numeral
  field
    len d2 d1 d0 : Nat

dlen : Nat → Nat
dlen w = ite (w <ᵇ 10) 1 (ite (w <ᵇ 100) 2 3)

serialize : Nat → Numeral
serialize w = numeral (dlen w) (div w 100) (mod (div w 10) 10) (mod w 10)

-- the score, or 0 when the digit string is rejected
parse : Numeral → Nat
parse (numeral l a b c) = ite reject 0 v
  where
    v    = 100 * a + 10 * b + c
    lead = ite (l ≡ᵇ 3) a (ite (l ≡ᵇ 2) b c)
    reject = (l <ᵇ 1) ∨ (3 <ᵇ l) ∨ (lead ≡ᵇ 0) ∨ (350 <ᵇ v)

------------------------------------------------------------------------
-- P1: every score is in exactly one band, and band names it

oneBand : Nat → Bool
oneBand w = (bandCount w ≡ᵇ 1) ∧ inBand w (band w) ∧ (0 <ᵇ band w) ∧ (band w <ᵇ 6)

p1 : ∀ w → 1 ≤ w → w ≤ 350 → T (oneBand w)
p1 = soundUpTo oneBand 350 tt

------------------------------------------------------------------------
-- P2: boundaries 70/71, 140/141, 210/211, 280/281 and the ends; 0 and 351 are not scores

p2-1   : band 1   ≡ 1
p2-1   = refl
p2-70  : band 70  ≡ 1
p2-70  = refl
p2-71  : band 71  ≡ 2
p2-71  = refl
p2-140 : band 140 ≡ 2
p2-140 = refl
p2-141 : band 141 ≡ 3
p2-141 = refl
p2-210 : band 210 ≡ 3
p2-210 = refl
p2-211 : band 211 ≡ 4
p2-211 = refl
p2-280 : band 280 ≡ 4
p2-280 = refl
p2-281 : band 281 ≡ 5
p2-281 = refl
p2-350 : band 350 ≡ 5
p2-350 = refl

p2-invalid-0 : valid 0 ≡ false
p2-invalid-0 = refl
p2-invalid-351 : valid 351 ≡ false
p2-invalid-351 = refl

------------------------------------------------------------------------
-- P3: parse (serialize w) = w for every score; parse returns 0 or a score for every
-- digit string of length 0..3 (indices 1..4 stand for length 0..3, 1..10 for digits 0..9)

roundTrip3 : Nat → Bool
roundTrip3 w = parse (serialize w) ≡ᵇ w

p3 : ∀ w → 1 ≤ w → w ≤ 350 → T (roundTrip3 w)
p3 = soundUpTo roundTrip3 350 tt

parseRange : Nat → Nat → Nat → Nat → Bool
parseRange l a b c = (parse (numeral l a b c) ≡ᵇ 0) ∨ valid (parse (numeral l a b c))

p3b : T (allUpTo (λ l → allUpTo (λ a → allUpTo (λ b → allUpTo (λ c →
        parseRange (l - 1) (a - 1) (b - 1) (c - 1)) 10) 10) 10) 4)
p3b = tt

------------------------------------------------------------------------
-- P4: the rounded mean of two scores is a score (every pair); and of n scores for
-- n = 1..20 and every sum s with n <= s <= 350 n

meanPair : Nat → Nat → Bool
meanPair a b = valid (rdiv (a + b) 2)

p4-pairs : ∀ a b → 1 ≤ a → a ≤ 350 → 1 ≤ b → b ≤ 350 → T (meanPair a b)
p4-pairs = sound2 meanPair 350 350 tt

meanN : Nat → Nat → Bool
meanN n s = (s <ᵇ n) ∨ (350 * n <ᵇ s) ∨ valid (rdiv s n)

p4-n : ∀ n s → 1 ≤ n → n ≤ 20 → 1 ≤ s → s ≤ 7000 → T (meanN n s)
p4-n = sound2 meanN 20 7000 tt

------------------------------------------------------------------------
-- P5: from_scale is a score for every maximum m = 1..100 and value s = 0..m
-- (s' = s + 1 ranges over 1..101)

fromScaleOk : Nat → Nat → Bool
fromScaleOk m s' = (m <ᵇ s' - 1) ∨ valid (fromScale (s' - 1) m)

p5 : ∀ m s' → 1 ≤ m → m ≤ 100 → 1 ≤ s' → s' ≤ 101 → T (fromScaleOk m s')
p5 = sound2 fromScaleOk 100 101 tt

------------------------------------------------------------------------
-- P6: none of the four rounded variants lands exactly on a half

noHalf : Nat → Bool
noHalf w = not (onHalf 2 70 w) ∧ not (onHalf 4 70 w) ∧ not (onHalf 10 35 w) ∧ not (onHalf 2 7 w)

p6 : ∀ w → 1 ≤ w → w ≤ 350 → T (noHalf w)
p6 = soundUpTo noHalf 350 tt

------------------------------------------------------------------------
-- P7: the quarter-star clamp changes the result exactly for scores 1..8; units are 1..20

clampFact : Nat → Bool
clampFact w = (not (q w ≡ᵇ qraw w) ↔ (w <ᵇ 9)) ∧ (0 <ᵇ q w) ∧ (q w <ᵇ 21) ∧ (qraw w <ᵇ 21)

p7 : ∀ w → 1 ≤ w → w ≤ 350 → T (clampFact w)
p7 = soundUpTo clampFact 350 tt

------------------------------------------------------------------------
-- P8: the round trip is a score; the band changes exactly for 71-78, 141-148, 211-218,
-- 281-288, always to the band below; and exactly 32 scores change band

roundTripFact : Nat → Bool
roundTripFact w = valid (rt w) ∧ (changedBand w ↔ inSet w)
                ∧ (not (changedBand w) ∨ ((band (rt w) + 1) ≡ᵇ band w))

p8 : ∀ w → 1 ≤ w → w ≤ 350 → T (roundTripFact w)
p8 = soundUpTo roundTripFact 350 tt

countChanged : Nat → Nat
countChanged zero    = 0
countChanged (suc n) = b2n (changedBand (suc n)) + countChanged n

p8-count : countChanged 350 ≡ 32
p8-count = refl

-- the naive claim is false: 71 returns 70, which is in the band below
p8-naive : rt 71 ≡ 70
p8-naive = refl
