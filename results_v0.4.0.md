<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Results v0.4.0 — Hits-to-failure law + pinning-dose repair

Date: 2026-12-13. Code: `collision.py` / `fatigue.py`
(unchanged) + `hits.py` (fast trig-identity integrator,
equivalence unit-tested; repair doses; failure-time and
scaling readouts), run `run_v040.py`, tests
`test_collision.py` + `test_collision_v020.py` +
`test_collision_v030.py` + `test_collision_v040.py` (30
passed). Preregistration: `prereg_v0.4.0.md` (frozen BEFORE
measuring). Local only — not pushed.

**Score: 14/14 claims PASS** (scored seed 707, 200
trials/point). Robustness seed 808: **14/14** — every claim
replicates, including the held-out scaling prediction
(there by a thinner margin, see C6). Deterministic re-run
reproduces `results_v0.4.0.json` byte-for-byte (md5
c9c797013248277d2b706602f71dd68d).

Model recap: rings of N=48, a=0.25, kappa=0.1, per-cold g=1,
T_coll=10, T_settle=2, cold blocky code + jitter 0.1, hot
uniform + noise eta during the window. Repeated hits: fresh
hot each hit, cold phases carry over, measure after each
settle, before any repair. Viable = fidelity >= 0.90, pooled
over cold membranes. t_via50 / t_fid95 = first hit with
pooled viability < 0.50 / fidelity < 0.95 (censored at 51 in
50-hit races, 21 in 20-hit repair arms). Erosion rate =
(fid[hit1] - fid[hit50]) / 49. Questions: (1) does
hits-to-failure follow a scaling law in n, and of what form?
(2) since rest does not heal (v0.3.0), does an active
pinning dose between hits repair — and must the dose carry
code information?

## Arm A — longer races (50 hits, no repair)

| eta | n | t_via50 | t_fid95 | rate/hit | via50 | fid50 |
|-----|---|---------|---------|----------|-------|-------|
| 1.5 | 3 | 45 | 14 | 0.00219 | 0.430 | 0.888 |
| 1.5 | 4 | 51 | 51 | 0.00051 | 1.000 | 0.974 |
| 1.5 | 6 | 51 | 51 | 0.000006 | 1.000 | 1.000 |
| 1.5 | 8 | 51 | 51 | 0 | 1.000 | 1.000 |
| 2.0 | 3 | 8 | 4 | 0.00618 | 0.015 | 0.680 |
| 2.0 | 4 | 46 | 17 | 0.00193 | 0.470 | 0.900 |
| 2.0 | 6 | 51 | 51 | 0.00031 | 1.000 | 0.984 |
| 2.0 | 8 | 51 | 51 | 0.000013 | 1.000 | 0.999 |

Shielding buys hits at a multiplying rate. At band centre
(eta=2.0) the erosion rate falls 0.00618 -> 0.00193 ->
0.00031 -> 0.000013 as n goes 3 -> 4 -> 6 -> 8: each step
cuts per-hit fidelity loss by ~3.2x, then ~6.2x over two
membranes, then ~24x over two more. Implied hits to the
0.95 fidelity level (0.05/rate) scale ~8 -> 26 -> 160 ->
3900. The observed crossings match where they are inside
the race: t_fid95 = 4 (n=3), 17 (n=4), censored at n=6/8
with fidelity still 0.984/0.999 at hit 50; t_via50 = 8
(n=3), 46 (n=4). At eta=1.5 everything shifts ~3x slower:
n=3 fails fidelity at hit 14 and viability at hit 45
(exactly the frozen window edge — the closest bar in the
version; robustness t_via50 = 37), n=4 is censored with
fidelity 0.974, n=6/8 are flat to three decimals.

Scaling verdict: exponential beats power and linear on the
held-out point. Fitting eta=2.0 rates at n=3,4,6 and
predicting n=8: exp predicts 4.22e-5 vs observed 1.28e-5
(factor 3.3 high, inside the frozen factor-4 tolerance);
power predicts 9.21e-5 (factor 7.2 high); linear predicts
0. Log-errors 1.20 (exp) vs 1.98 (power). Honest reading:
the rate falls at least exponentially in n over this range
— if anything faster than the exp fit at the last step
(observed n=6->8 drop ~24x vs exp-implied ~7x) — and the
factor-4 tolerance is doing real work: on the robustness
seed the exp prediction is a factor 3.9 high, just inside
the bar. The law is "exponential or steeper, order-of-
magnitude predictive at held-out n", not a precision
constant. r(8) itself is near the measurement floor
(fidelity drop 0.0006 over 50 hits).

- C1 PASS: eta=2.0 n=3 t_via50 8 <= 10; t_fid95 4 <= 6.
- C2 PASS: eta=2.0 n=4 t_fid95 17 in [10, 30]; via50
  0.470 >= 0.45 (close bar; robustness via50 0.480,
  t_fid95 16).
- C3 PASS: eta=2.0 n=6/8 t_fid95 = 51 censored; fid50
  0.984 >= 0.98, 0.999 >= 0.995.
- C4 PASS: eta=1.5 n=3 t_via50 45 in [20, 45] (window
  edge; robustness 37); n=4 t_fid95 51, fid50 0.974;
  n=6/8 fid50 1.000.
- C5 PASS: eta=2.0 rates strictly decreasing
  0.00618 > 0.00193 > 0.00031 > 0.000013; eta=1.5
  0.00219 > 0.00051 > 0.000006, rate(8) = 0.
- C6 PASS: exp held-out factor 3.3 <= 4; log-error
  1.20 < power 1.98. Robustness factor 3.9 — inside,
  barely; stated plainly.
- C7 PASS: rate ratios eta=2.0: 3.20 >= 2.5 (n=3->4),
  6.18 >= 5 (n=4->6).
- C8 PASS: rate(eta=2.0)/rate(eta=1.5) = 2.82 (n=3),
  3.81 (n=4), both >= 2.

## Arm B — pinning-dose repair (n=3, eta=2.0, 20 hits)

Repair between hits, T_rep=10 unless stated, measurement
before each repair. Blind arms raise the double-well
pinning a_pin; code arms add -a_code*sin(theta - code*pi)
with a_pin left at 0.25.

| arm | via10 | via20 | fid20 | t_via50 |
|-----|-------|-------|-------|---------|
| none | 0.330 | 0.095 | 0.802 | 8 |
| rest (a_pin=0.25) | 0.455 | 0.165 | 0.830 | 9 |
| pin2 (a_pin=2) | 0.330 | 0.105 | 0.807 | 8 |
| pin4 (a_pin=4) | 0.285 | 0.135 | 0.808 | 8 |
| code025 (a_code=0.25) | 0.705 | 0.545 | 0.903 | 21 |
| code1 (a_code=1) | 1.000 | 1.000 | 0.980 | 21 |
| code025T2 (T_rep=2) | 0.535 | 0.345 | 0.870 | 13 |

Code-blind pinning dose does not repair — at any strength.
Eight to sixteen times the baseline pinning between hits
leaves viability at hit 20 at 0.105/0.135, indistinguishable
from no repair (0.095) and below plain rest (0.165) on
fidelity (0.807 vs 0.830). Stronger crystallization locks
the flips in exactly as the mechanism predicts: the double
well cannot know which well is correct. The code-directed
dose repairs in proportion to dose x duration: a_code=0.25
for T=10 holds via20 at 0.545 (t_via50 censored), the same
dose for T=2 reaches 0.345 (t_via50 13), and a_code=1
holds the line completely — via20 1.000, fidelity flat at
0.980 from hit 5 on. The discriminating contrast: a 0.25
dose carrying code information beats a 4.0 code-blind dose
by 0.41 viability at hit 20. Repair in this toy is not a
strength problem or a time problem; it is an information
problem. (The code arm is an information-carrying control:
nothing here claims a physical system has access to the
code; it bounds what any repair mechanism would have to
know.)

- C9 PASS: via20 pin2/pin4 0.105/0.135 <= 0.25; fid20
  pin2 0.807 <= rest 0.830 - 0.01. "Pinning dose
  repairs" falsified as frozen.
- C10 PASS: via20 pin2 0.105 <= none 0.095 + 0.08;
  t_via50 8 <= 8 + 3.
- C11 PASS: via20 code025 0.545 >= 0.40; fid20 0.903
  >= 0.88.
- C12 PASS: via20 code1 1.000 >= 0.90; fid20 0.980
  >= 0.96; t_via50 censored 21.
- C13 PASS: via20 1.000 > 0.545 > 0.345 (dose and
  duration both order).
- C14 PASS: via20 code025 0.545 >= pin4 0.135 + 0.25.
  Information beats strength.

## Robustness (seed 808, kept out of package)

14/14. Key values: eta=2.0 rates n=3/4/6/8 =
0.00662/0.00208/0.00023/0.0000064; exp held-out prediction
2.51e-5 vs observed 6.4e-6, factor 3.9 (inside the frozen
factor-4 bar, barely — the exp form systematically
over-predicts r(8) on both seeds, i.e. the true falloff is
steeper than exponential at the last step or r(8) is
floor-limited); t_via50 eta=1.5 n=3 = 37, eta=2.0 n=3/n=4
= 8/49; repair via20: none 0.095, rest 0.205, pin2 0.175,
pin4 0.105, code025 0.575, code1 0.985, code025T2 0.345.

## Reading

- Hits-to-failure is a multiplying law, not an additive
  one: at band centre each added cold membrane multiplies
  the implied fidelity lifetime by ~3x (n=3->4) to ~6x
  (n=4->6), and the erosion rate falls exponentially-or-
  steeper in n, held-out predictive within a factor ~4.
  "How many cold membranes" now has a fourth answer:
  3 to survive a hit (v0.2.0), 6 to survive ten (v0.3.0),
  and lifetime thereafter buys orders of magnitude per
  membrane — n=8 at eta=2.0 erodes ~500x slower than n=3.
- Temperature multiplies erosion ~3x from eta=1.5 to 2.0
  at fixed n, so the whole lifetime curve shifts by about
  one membrane per half-unit of eta in this range.
- Repair is an information problem. Time does not heal
  (v0.3.0), strength does not heal (blind pinning dose
  8-16x, via20 ~0.11-0.14 vs 0.095 none), a code-directed
  dose heals in proportion to dose x duration and at
  a_code=1 holds viability at 1.000 indefinitely inside
  20 hits. Whatever repairs a fatigued majority must know
  the code — or be coupled to something that does (the
  agreeing membranes themselves, per v0.2.0/v0.3.0).

## Honest limits

Classical phase-oscillator toy. "Hot", "cold", "collision",
"CERN", "shielding", "fatigue", "repair", "dose", "failure"
are metaphors for noise level, a coupling window, collective
protection, accumulated phase flips, uncoupled relaxation
with modified pinning, pinning amplitude, and a readout
crossing a frozen threshold. No claims about particle
physics, real colliders, thermodynamics, DNA, brains, or
living systems. Values are specific to N=48, a=0.25,
kappa=0.1, per-cold g=1, T_coll=10, sigma_cold=0.1, blocky
code. Trials 200/point (down from 500, stated in the
prereg); cross-arm comparisons are independent-stream;
r(8) is near the fidelity measurement floor and the exp
scaling claim is order-of-magnitude, with the robustness
seed landing at factor 3.9 of a factor-4 bar. The
code-directed arm uses the code explicitly and bounds,
rather than demonstrates, a repair mechanism.

## Next (by value)

1. **Repair by coupling to the majority**: replace the
   code-directed dose with coupling to agreeing cold
   membranes between hits (no external code knowledge) —
   does the collective itself carry enough information to
   repair a fatigued member, and at what majority size?
   The physical version of C14.
2. **Dissenter dose under repetition** (carried from
   v0.3.0): 4+2 and 3+3 over 20-50 hits — does the
   parity-wounded majority fatigue faster than an agreeing
   n=6, and do dissenters ever recover?
3. **Rate floor at n=8**: longer races or more trials at
   n=6/8, eta=2.0 to resolve whether the falloff is
   steeper-than-exponential or floor-limited (C6 margin).
4. **Band-edge law** (carried from v0.2.0): centroid shift
   ~0.37 eta per doubling — matched-pull sweep to separate
   n from n*g.
