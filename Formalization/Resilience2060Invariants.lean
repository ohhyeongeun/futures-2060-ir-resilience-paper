/-
  Resilience2060Invariants.lean
  =============================
  Pure core Lean 4 formalization of the National Self-Sufficiency Index (SSI)
  normalization, composite weighting, and 2060 fiscal debt-trajectory
  shock-order invariants in `simulations/verify_model.py`.

  Design fidelity:
  - Exact integer / basis-point arithmetic — zero floating-point approximations,
    zero Mathlib dependency, zero `sorry`, zero custom `axiom`.
  - Mirrors `normalize_food`, `normalize_energy`, `compute_self_sufficiency_table`,
    `compute_sensitivity_ranges`, and `simulate_korea_debt_trajectory`.

  Author: Hyeon-Geun Oh (오현근)
  Affiliation: Department of Land Management, College of Humanities and Social Sciences, Cheongju University
  ORCID: https://orcid.org/0009-0007-6327-2520
  License: MIT
-/

namespace Resilience2060

/-! ### 1. Integer Clamping & SSI Component Normalization -/

def clampInt (lo hi x : Int) : Int :=
  if x ≤ lo then lo
  else if x ≥ hi then hi
  else x

theorem clampInt_bounds {lo hi : Int} (h : lo ≤ hi) (x : Int) :
    lo ≤ clampInt lo hi x ∧ clampInt lo hi x ≤ hi := by
  unfold clampInt
  split
  · exact ⟨Int.le_refl lo, h⟩
  · split
    · exact ⟨h, Int.le_refl hi⟩
    · constructor <;> omega

theorem clampInt_mono {lo hi x y : Int} (hlo : lo ≤ hi) (hxy : x ≤ y) :
    clampInt lo hi x ≤ clampInt lo hi y := by
  unfold clampInt
  split
  · split
    · omega
    · split <;> omega
  · split
    · split <;> (try split) <;> omega
    · split <;> (try split) <;> omega

/-- Exact integer version of `normalize_food(ssr_pct) = clip((ssr / 150) * 100, 0, 100)`. -/
def normalizeFood (ssr : Int) : Int :=
  clampInt 0 100 ((ssr * 100) / 150)

/-- Exact integer version of `normalize_energy(net_import_pct)`. -/
def normalizeEnergy (netImport : Int) : Int :=
  if netImport ≤ -100 then 100
  else if netImport ≤ 0 then clampInt 0 100 (65 + ((-netImport) * 35) / 100)
  else clampInt 0 100 (65 - (netImport * 60) / 100)

/-- Food SSI component always lies in `[0, 100]`. -/
theorem normalizeFood_bounds (ssr : Int) :
    0 ≤ normalizeFood ssr ∧ normalizeFood ssr ≤ 100 :=
  clampInt_bounds (by omega) _

/-- Higher food self-sufficiency ratio weakly increases normalized food score. -/
theorem normalizeFood_mono {s1 s2 : Int} (h : s1 ≤ s2) :
    normalizeFood s1 ≤ normalizeFood s2 := by
  unfold normalizeFood
  apply clampInt_mono (by omega)
  omega

/-- Energy SSI component always lies in `[0, 100]`. -/
theorem normalizeEnergy_bounds (netImport : Int) :
    0 ≤ normalizeEnergy netImport ∧ normalizeEnergy netImport ≤ 100 := by
  unfold normalizeEnergy
  split
  · omega
  · split
    · exact clampInt_bounds (by omega) _
    · exact clampInt_bounds (by omega) _

/-- Higher net energy import dependency weakly decreases normalized energy score. -/
theorem normalizeEnergy_antitone {e1 e2 : Int} (h : e1 ≤ e2) :
    normalizeEnergy e2 ≤ normalizeEnergy e1 := by
  have hb : ∀ e : Int, 0 ≤ normalizeEnergy e ∧ normalizeEnergy e ≤ 100 :=
    normalizeEnergy_bounds
  by_cases h1 : e1 ≤ -100
  · have : normalizeEnergy e1 = 100 := by simp [normalizeEnergy, h1]
    rw [this]; exact (hb e2).2
  · by_cases h2 : e2 ≤ -100
    · omega
    · by_cases h10 : e1 ≤ 0
      · by_cases h20 : e2 ≤ 0
        · simp only [normalizeEnergy, h1, h2, h10, h20, ↓reduceIte]
          apply clampInt_mono (by omega)
          omega
        · simp only [normalizeEnergy, h1, h2, h10, h20, ↓reduceIte]
          apply clampInt_mono (by omega)
          omega
      · have h20 : ¬(e2 ≤ 0) := by omega
        simp only [normalizeEnergy, h1, h2, h10, h20, ↓reduceIte]
        apply clampInt_mono (by omega)
        omega

/-! ### 2. Composite SSI Normalization, Bounds & Sensitivity Regimes -/

def sumList : List Nat → Nat
  | []      => 0
  | x :: xs => x + sumList xs

def dot : List Nat → List Nat → Nat
  | [],      _       => 0
  | _,       []      => 0
  | w :: ws, s :: ss => w * s + dot ws ss

def AllLe (M : Nat) : List Nat → Prop
  | []      => True
  | x :: xs => x ≤ M ∧ AllLe M xs

def PointwiseLe : List Nat → List Nat → Prop
  | [],      []      => True
  | x :: xs, y :: ys => x ≤ y ∧ PointwiseLe xs ys
  | _,       _       => False

/-- Weight regimes from `compute_sensitivity_ranges()`, scaled by 1,000. -/
def weightsEqual          : List Nat := [200, 200, 200, 200, 200]
def weightsSurvival       : List Nat := [350, 250, 250,  75,  75]
def weightsTechIndustrial : List Nat := [100, 150, 100, 300, 350]

/-- All three sensitivity weight regimes sum exactly to 1.000 (`1000`). -/
theorem sensitivity_weight_regimes_normalized :
    sumList weightsEqual = 1000 ∧
    sumList weightsSurvival = 1000 ∧
    sumList weightsTechIndustrial = 1000 := by
  decide

/-- Composite SSI is bounded in `[0, 100 * W]` whenever component scores are in `[0, 100]`. -/
theorem compositeSSI_le_bound : ∀ (w s : List Nat),
    AllLe 100 s → dot w s ≤ 100 * sumList w
  | [],      _,       _ => by simp [dot, sumList]
  | _ :: _,  [],      _ => by simp [dot, sumList]
  | w :: ws, s :: ss, ⟨hs, hss⟩ => by
    simp only [dot, sumList]
    have hhead : w * s ≤ 100 * w := by
      have := Nat.mul_le_mul_left w hs
      rw [Nat.mul_comm w 100] at this
      exact this
    have htail := compositeSSI_le_bound ws ss hss
    rw [Nat.mul_add]
    omega

/-- Pointwise improvement in any SSI component weakly increases composite SSI. -/
theorem compositeSSI_mono : ∀ (w s1 s2 : List Nat),
    PointwiseLe s1 s2 → dot w s1 ≤ dot w s2
  | [],      _,       _,       _ => by simp [dot]
  | _ :: _,  [],      [],      _ => by simp [dot]
  | _ :: _,  _ :: _,  [],      h => False.elim h
  | _ :: _,  [],      _ :: _,  h => False.elim h
  | w :: ws, x :: xs, y :: ys, ⟨hxy, htail⟩ => by
    simp only [dot]
    have hhead : w * x ≤ w * y := Nat.mul_le_mul_left w hxy
    have hrest := compositeSSI_mono ws xs ys htail
    omega

/-! ### 3. Fiscal Debt-Trajectory Shock-Order Invariants -/

/-- Exact integer-scaled one-year debt transition matching `run_path`:
    `d_next = (scale + rg) * d + scale * pb`. -/
def debtStep (scale rg pb d : Nat) : Nat :=
  (scale + rg) * d + scale * pb

/-- Single-step monotonicity in `(r - g)`, primary deficit `pb`, and prior debt `d`. -/
theorem debtStep_mono {scale rg1 rg2 pb1 pb2 d1 d2 : Nat}
    (hrg : rg1 ≤ rg2) (hpb : pb1 ≤ pb2) (hd : d1 ≤ d2) :
    debtStep scale rg1 pb1 d1 ≤ debtStep scale rg2 pb2 d2 := by
  unfold debtStep
  have h1 : (scale + rg1) * d1 ≤ (scale + rg2) * d2 :=
    Nat.mul_le_mul (Nat.add_le_add_left hrg scale) hd
  have h2 : scale * pb1 ≤ scale * pb2 :=
    Nat.mul_le_mul_left scale hpb
  exact Nat.add_le_add h1 h2

/-- Multi-year debt path driven by time-indexed `(r - g)` and primary-deficit schedules. -/
def debtPath (scale d0 : Nat) (rg pb : Nat → Nat) : Nat → Nat
  | 0     => d0
  | t + 1 => debtStep scale (rg (t + 1)) (pb (t + 1)) (debtPath scale d0 rg pb t)

/-- Shock-order invariant (induction on year `t`):
    if scenario B has weakly higher `(r - g)` and primary deficit than scenario A
    at every year from an equal starting debt `d0`, then `d_A(t) ≤ d_B(t)` for all `t`. -/
theorem debtPath_shock_order (scale d0 : Nat)
    {rgA rgB pbA pbB : Nat → Nat}
    (hrg : ∀ t, rgA t ≤ rgB t)
    (hpb : ∀ t, pbA t ≤ pbB t)
    (t : Nat) :
    debtPath scale d0 rgA pbA t ≤ debtPath scale d0 rgB pbB t := by
  induction t with
  | zero => exact Nat.le_refl d0
  | succ k ih =>
    simp only [debtPath]
    exact debtStep_mono (hrg (k + 1)) (hpb (k + 1)) ih

end Resilience2060
