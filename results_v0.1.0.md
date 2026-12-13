<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Results v0.1.0 — Hot/cold membrane collision

Date: 2026-12-11. Code: `collision.py`, run `run_v010.py`, tests
`test_collision.py` (8 passed). Preregistration: `prereg_v0.1.0.md`
(frozen BEFORE measuring). Public on GitHub.

**Score: 12/13 claims PASS** (scored seed 101, 500 trials/point).
Robustness seed 202: also 12/13, same single FAIL (C11).
Deterministic re-run reproduces `results_v0.1.0.json` byte-for-byte
(md5 6a80d3d56f2fb0de1715a8e64503fcf7).

Model recap: rings of N=48, a=0.25, kappa=0.1, g=1, T_coll=10,
T_settle=2, cold jitter 0.1, hot uniform + noise eta during the
window. Viable = fidelity >= 0.90. Cold values pooled over both
cold membranes unless stated.

## Arm A — temperature sweep (2 cold, blocky, same code)

| eta | cold fidelity | cold viable | hot imprint | hot C |
|-----|---------------|-------------|-------------|-------|
| 0.00 | 1.000 | 1.000 | 1.000 | 1.000 |
| 0.50 | 1.000 | 1.000 | 1.000 | 0.987 |
| 0.75 | 0.999 | 1.000 | 0.999 | 0.958 |
| 1.00 | 0.995 | 1.000 | 0.989 | 0.889 |
| 1.25 | 0.981 | 0.996 | 0.944 | 0.763 |
| 1.50 | 0.956 | 0.910 | 0.864 | 0.640 |
| 1.75 | 0.941 | 0.838 | 0.796 | 0.573 |
| 2.00 | 0.939 | 0.815 | 0.738 | 0.528 |
| 2.50 | 0.969 | 0.974 | 0.671 | 0.485 |
| 3.00 | 0.989 | 1.000 | 0.620 | 0.472 |
| 4.00 | 0.999 | 1.000 | 0.567 | 0.455 |

There is no melt threshold step. There is a melt BAND: cold viable
dips to a minimum 0.815 at eta=2.0 and recovers to 1.000 by
eta=3.0. The hottest membrane is nearly harmless to the cold code
— its phases diffuse too fast to pull coherently (motional
narrowing) — while it also cannot be imprinted (imprint 0.567 at
eta=4, approaching the 0.5 chance level). Imprint melts
monotonically with eta even where cold damage does not: the two
directions of order transfer have different temperature laws.

- C1 PASS: band minimum 0.815 <= 0.92; viable(4.0)=1.000 >=
  0.815+0.08; viable(0.5)=1.000 >= 0.98.
- C2 PASS: imprint(0.5)=1.000 >= 0.95; imprint(3.0)=0.620 <= 0.75;
  drop 0.380 >= 0.25.
- C3 PASS (order transfer, eta=1.0): cold viable 1.000 >= 0.95,
  imprint 0.989 >= 0.90, hot D vs cold code 0.953 >= 0.75. Below
  the band, order flows both ways at once: cold survives intact
  AND the melted membrane crystallizes into the cold code.

## Arm C — collective shielding (eta=1.5, blocky)

| arm | cold fidelity | cold viable | imprint |
|-----|---------------|-------------|---------|
| 2 cold, same code | 0.956 | 0.910 | 0.864 |
| 1 cold, g=1 | 0.806 | 0.062 | 0.659 |
| 1 cold, g=2 | 0.644 | 0.000 | 0.615 |
| 2 cold, different codes | 0.708 | 0.019 | 0.719 |

- C4 PASS: two colds beat one by 0.848 viable (bar 0.40).
- C5 PASS: fidelity(1 cold g=1) - fidelity(1 cold g=2) = 0.162
  (bar 0.08); viable(2 cold) - viable(1 cold g=2) = 0.910
  (bar 0.50). Doubling the coupling on one membrane makes things
  WORSE, not equal: shielding is not total coupling. Two
  membranes hold the hot one ordered with 2g of restoring pull
  while each bears only g of transmitted noise.
- C6 PASS: different codes destroy the shielding — viable falls
  0.910 -> 0.019 (bar: drop >= 0.30). Coherence is the mechanism:
  two colds pulling toward different codes leave the hot membrane
  frustrated and each cold exposed.

## Arm D — pattern dependence (eta=1.5, 2 cold, same code)

| code | walls | cold fidelity | cold viable | imprint |
|------|-------|---------------|-------------|---------|
| blocky | 2 | 0.956 | 0.910 | 0.864 |
| stripes (w=8) | 6 | 0.936 | 0.792 | 0.844 |
| random | ~24 | 0.830 | 0.042 | 0.751 |

- C7 PASS: blocky-random = 0.868 (bar 0.40); stripes-random =
  0.750 (bar 0.30); blocky-stripes = 0.118 (bar 0.02). Survival
  is ordered by wall count, composing with the DNA arc's
  blocky-vs-random result (1.000 vs 0.184 at its boundary): the
  pattern, not the content, carries the code through a collision.
- C8 PASS (risky, no pilot data): stripes flip rate at
  wall-adjacent sites 0.147 vs interior 0.037 — ratio 4.0x
  (bar 1.5x). Debris is born at domain walls, where neighbour
  support is weakest.

## Arm E — controls

- C9 PASS: no collision (g=0, eta=1.5): cold viable 1.000 for
  blocky and random; imprint 0.497 (chance). Codes are stable
  alone; no imprint without coupling.
- C10 PASS: cold-cold same code (eta=0): viable 1.000, imprint
  1.000. Coupling to an ordered identical membrane is harmless —
  damage comes from disorder/noise, not from coupling per se.

## Arm F — luminosity (eta=1.5, matched g*T = 10)

| arm | cold fidelity | cold viable | imprint |
|-----|---------------|-------------|---------|
| g=0.5, T=20 | 0.997 | 1.000 | 0.781 |
| g=1, T=10 | 0.956 | 0.910 | 0.864 |
| g=2, T=5 | 0.962 | 0.936 | 0.936 |

- C11 FAIL (risky, no pilot data): viable(g=0.5,T=20) -
  viable(g=2,T=5) = 1.000 - 0.936 = 0.064, short of the frozen
  0.08 bar (robustness seed: 0.040, also FAIL). Direction as
  guessed — long-and-weak is gentlest, and notably the BASELINE
  (g=1,T=10) is the most damaging of the three — but the
  long-vs-short gap is smaller than the bar. Fluence g*T alone
  does not determine damage (viable spans 0.910-1.000 at matched
  fluence); strength and duration matter separately, with an
  interior worst case. The bar was not moved.

## Arm G — glancing (eta=1.5, patch = 12 of 48 sites)

- C12 PASS: flip rate inside patch 0.0412, outside patch 0.0000
  (494 flips inside, 0 outside in 500 trials x 2 colds) — damage
  is perfectly localized to the contact patch; viable 1.000 vs
  head-on 0.910 (bar: +0.05). Note on scoring: the frozen bar was
  flip_in >= 3 * flip_out; with flip_out exactly 0 the bar is
  satisfied trivially. An implementation guard initially scored
  this FAIL; it was removed to match the prereg text (bar
  unchanged) and the run repeated deterministically.

## Arm H — repeated collisions (eta=1.5, fresh hot x5)

| round | cold fidelity | cold viable | imprint |
|-------|---------------|-------------|---------|
| 1 | 0.957 | 0.934 | 0.867 |
| 2 | 0.921 | 0.666 | 0.836 |
| 3 | 0.890 | 0.420 | 0.813 |
| 4 | 0.858 | 0.248 | 0.791 |
| 5 | 0.833 | 0.178 | 0.770 |

- C13 PASS (risky, no pilot data): fidelity falls 0.957 -> 0.833
  (bar: drop >= 0.03). Fatigue, not annealing: each settle
  crystallizes that round's damage into the code, and viability
  collapses 0.934 -> 0.178 over five sub-band collisions that
  individually look survivable. Imprint also decays round over
  round as the cold code itself degrades.

## Robustness (seed 202, kept out of package)

12/13, same FAIL (C11, gap 0.040). Key values: band minimum
viable 0.790 at eta=2.0, recovery to 1.000 at eta=3.0; 2-cold
viable 0.926 vs 1-cold 0.058 vs 1-cold-2g 0.000 vs diff-codes
0.027 at eta=1.5; random-code viable 0.056 vs blocky 0.926;
stripes wall flip ratio 0.146/0.037 = 3.9x; glancing flips
0.0400 inside, 0.0000 outside; repeated fidelity 0.955 -> 0.838.
Every verdict survives the fresh seed.

## Reading

- Temperature damage is a band, not a threshold: worst at
  eta ~ 2, harmless at eta = 4. Any "how hot can it survive"
  question in this toy must specify which side of the band.
- Two cold membranes are not twice one cold membrane. Shielding
  is collective and coherence-gated: same code 0.910 viable,
  different codes 0.019, one membrane at double coupling 0.000.
- Order transfer is real below the band (imprint 0.989 at eta=1
  with cold intact) and dies monotonically with eta, unlike cold
  damage — crystallization of the hot membrane is the more
  temperature-sensitive direction.
- Pattern is armour: survival ordered by wall count; debris
  concentrates 4x at walls; glancing damage never leaves the
  contact patch.
- Repetition is the quiet killer: five survivable collisions
  collapse viability to 0.178.

## Honest limits

Classical phase-oscillator toy. "Hot", "cold", "collision",
"CERN", "luminosity", "debris" are metaphors for noise level, a
coupling window, coupling x duration, and flipped oscillators.
No claims about particle physics, real colliders, thermodynamics,
DNA, brains, or living systems. Values are specific to
N=48, a=0.25, kappa=0.1, g=1, T_coll=10, sigma_cold=0.1. The hot
membrane's noise acts only during the window; a permanently hot
bath and asymmetric pinning (deep cold wells) are different
designs, untested here.

## Next (by value)

1. **Three-or-more cold scaling**: does shielding saturate at 2,
   or does viable keep rising with n_cold at fixed per-cold g —
   and where is the melt band for n=3, 4? The collective law's
   shape is now the sharpest open curve.
2. **Band-edge law**: melt-band centre/width vs g and T_coll —
   does the worst-case eta scale with coupling (resonance-like)
   or sit fixed? C11's interior worst case suggests a
   strength-duration resonance worth mapping.
3. **Code repair between collisions**: insert a recalibration
   settle (stronger pinning pulse) between repeated hits — does
   fatigue reverse, and at what pinning dose?
4. **Hot with its own code**: hot prepared as jittered code
   (sigma_hot sweep) instead of uniform+noise — code-vs-code
   collision, winner-takes-all or hybrid imprint?
