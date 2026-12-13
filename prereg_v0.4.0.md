<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Preregistration v0.4.0 — Hits-to-failure law + pinning-dose repair

Date: 2026-12-13. Frozen BEFORE the scored run. Follow-on to
v0.3.0 (16/16 PASS scored seed 505, 15/16 robustness: shielding
buys hits, does not stop fatigue; 10 hits eta=2.0 viability
n=2 0.840->0.002, n=3 0.996->0.350, n=4 1.000->0.956, n=6
flat; rest between hits does not heal; protection breaks at
parity and tracks majority size). Two questions carried from
v0.3.0's next list: (1) longer races — turn "buys hits" into a
hits-to-failure law vs n; (2) pinning-dose repair — since time
alone does nothing, does an active dose between hits restore
the cold membranes, and must the dose carry code information?

## Honest limits

Classical phase-oscillator toy. "Hot", "cold", "collision",
"CERN", "shielding", "fatigue", "repair", "dose", "failure"
are metaphors for noise level, a coupling window, collective
protection, accumulated phase flips, uncoupled relaxation with
modified pinning, pinning amplitude, and a readout crossing a
frozen threshold. No claims about particle physics, real
colliders, thermodynamics, DNA, brains, or living systems.
Order parameters are geometric overlaps, not consciousness.
The code-directed repair arm uses the code explicitly; it is
an information-carrying control, not a claim that any physical
system has access to such a dose.

## Model (unchanged; integrator rewritten, equivalence tested)

Rings of N=48 Kuramoto phase oscillators, double-well pinning
a=0.25, ring coupling kappa=0.1, dt=0.05. Cold membranes:
blocky code (half 0, half 1; 2 walls) + jitter 0.1, no noise.
Hot membrane: uniform-random + ongoing noise eta during the
window. Collision: site-to-site coupling g=1 from hot to EACH
cold, T_coll=10, settle T=2, measure. Colds never couple to
each other; they meet only through the hot. Viable = decoded
fidelity >= 0.90, pooled over cold membranes. Repeated hits:
fresh hot each hit, cold phases carry over, measure after each
settle, BEFORE any repair that follows it.

v0.4.0 code is hits.py: the same model and RNG draw order as
collision.run_collision with the force rewritten via trig
identities (one sin/cos pair per step). Unit-tested equivalence
(max phase difference < 1e-9, summaries equal to < 1e-9 on
small cases, with and without carried-over phases); the ~3x
speedup is what makes 50-hit races at n=8 affordable.
collision.py and fatigue.py are unchanged.

Repair between hits = uncoupled evolution of the cold phases
(no hot, no noise) for T_rep with two independently dosed
terms: code-blind pinning -a_pin*sin(2 theta) (a_pin=0.25
reproduces v0.3.0 rest; larger a_pin is a stronger
crystallizing dose that cannot know the code) and
code-directed recalibration -a_code*sin(theta - code*pi)
(a single well at the code phase; uses the code). In Arm B
the code arms keep a_pin=0.25 (the double well stays on), so
the comparison is dose-with-information vs dose-without at
matched duration, not well-shape engineering.

Readouts, frozen: t_via50 = first hit with pooled viability
< 0.50; t_fid95 = first hit with pooled fidelity < 0.95; both
right-censored at hits+1 = 51 if never crossed in 50 hits.
Erosion rate r(n, eta) = (fid[hit1] - fid[hit50]) / 49, mean
fidelity loss per hit. Implied hits-to-failure at the 0.95
fidelity level scales as 0.05 / r. Scaling forms for r vs n:
exp (log r linear in n), power (log r linear in log n),
linear (r linear in n, floored at 0); fit by least squares on
the stated transform over n in {3,4,6}, predict held-out n=8.

Pilot (seed 99, 100 trials/point, grid-ranging only, never
used to move a bar): Arm A t_via50 / t_fid95 / rate —
eta=1.5: n=3 33/14/0.00214, n=4 51/51/0.00059,
n=6 51/51/~0, n=8 51/51/~0 (fid50 = 0.888/0.971/1.000/1.000).
eta=2.0: n=3 6/3/0.00635, n=4 51/17/0.00188,
n=6 51/51/0.00024, n=8 51/51/0.00001
(fid50 = 0.669/0.904/0.988/1.000; via50 = 0.030/0.570/1/1).
Exp fit on eta=2.0 rates n=3,4,6 predicts r(8) = 2.7e-5
(factor 2.7 above pilot observed 1e-5); power predicts
6.4e-5 (factor 6.4); linear predicts 0. Arm B (n=3, eta=2.0,
20 hits, via20/fid20): none 0.160/0.794; rest a_pin=0.25
T=10 0.230/0.832; pin a_pin=1 T=10 0.130/0.810;
a_pin=2 T=10 0.130/0.804; a_pin=4 T=10 0.140/0.810;
a_pin=2 T=2 0.120/0.801; code a_code=0.25 T=10
0.550/0.910; a_code=1 T=10 1.000/0.981; a_code=0.25 T=2
0.320/0.864. t_via50: none 7, rest 9, pin arms 8,
code T=10 arms censored (>20), code T=2 arm 12.

## Design

200 trials per point (down from 500 in v0.1.0-v0.3.0: 50-hit
races at n=8 cost ~5x a v0.3.0 point even with the fast
integrator; stated here, bars sized for it). Scored seed 707
(FRESH); robustness re-run seed 808, kept out of the package,
values cited in the write-up only. Each arm gets its own RNG
stream, default_rng([seed, arm_index]) with arms enumerated
in the fixed order in run_v040.py, so results are invariant
to serial vs parallel execution; cross-arm comparisons are
independent-stream, margins sized for it. Power: viable is a
proportion, nominal SE <= sqrt(0.25/200) = 0.035 per point
(pooled membranes in a trial are correlated through the
shared hot membrane, so effective SE is larger; fidelity is a
mean over 48 sites x membranes x trials, SE ~0.001-0.005
away from collapse). Every bar below has margin >= ~3x
nominal SE against the pilot value except where the claim is
a strict ordering of large pilot gaps (C5, C13).

Falsification criteria, stated in advance:
- "Hits-to-failure grows exponentially in n" (erosion rate
  falls exponentially) is FALSIFIED if the exp fit on
  n=3,4,6 at eta=2.0 misses held-out r(8) by more than a
  factor 4, or the power form predicts r(8) with smaller
  log-error than exp (C6). Pilot: exp factor 2.7, power
  factor 6.4.
- "Shielding eventually stops fatigue at large n" inside
  50 hits is FALSIFIED at n=6/8 if t_fid95 <= 50 at eta=2.0
  (C3) — pilot says both are censored, fidelity 0.988/1.000
  at hit 50, so accumulation at n>=6 is below the 0.95
  fidelity level inside 50 hits even though r(6) > 0.
- "Pinning dose repairs" is FALSIFIED if code-blind doses
  a_pin=2 and a_pin=4 (T=10) leave via20 <= 0.25 and below
  rest on fidelity (C9) — pilot 0.130/0.140 vs rest 0.230.
  Stronger crystallization locks flips in; it does not
  restore the code.
- "Repair needs code information" is FALSIFIED if the
  code-directed dose a_code=0.25 T=10 fails to beat the
  strongest blind dose a_pin=4 T=10 by >= 0.25 viability at
  hit 20 (C14) — pilot gap 0.41.

### Arm A — longer races (50 hits, no repair)
n_cold in {3,4,6,8}, eta in {1.5, 2.0}, blocky same code.
Viability/fidelity per hit; t_via50, t_fid95, erosion rate.
- C1 (n=3 band-centre failure is fast): eta=2.0 t_via50
  <= 10 AND t_fid95 <= 6. Pilot 6 / 3.
- C2 (n=4 band centre: fidelity fails, viability standing
  at 50): eta=2.0 t_fid95 in [10, 30] AND via50 >= 0.45.
  Pilot 17; via50 0.570.
- C3 (n=6/8 censored at band centre): eta=2.0 t_fid95 = 51
  at n=6 AND n=8, fid50(n=6) >= 0.98, fid50(n=8) >= 0.995.
  Pilot 51/51, 0.988/1.000.
- C4 (eta=1.5 race): n=3 t_via50 in [20, 45]; n=4 t_fid95
  = 51 AND fid50 >= 0.95; n=6 and n=8 fid50 >= 0.995.
  Pilot 33; 51, 0.971; 1.000/1.000.
- C5 (erosion rate falls with n): eta=2.0 rate strictly
  decreasing over n=3,4,6,8; eta=1.5 rate(3) > rate(4) >
  rate(6) AND rate(8) <= rate(6) + 0.00002 (both ~0 at
  eta=1.5, resolution stated). Pilot eta=2.0 rates
  0.00635/0.00188/0.00024/0.00001.
- C6 (exponential scaling, held-out): exp fit on eta=2.0
  rates n=3,4,6 predicts r(8) within a factor 4 of observed
  (observed floored at one flipped site,
  1/(trials*8*48*49), if exactly 0) AND exp absolute
  log-error < power absolute log-error. Pilot factor 2.7
  vs 6.4.
- C7 (hits-to-failure multiplies): eta=2.0 rate(3)/rate(4)
  >= 2.5 AND rate(4)/rate(6) >= 5 — implied t_fid95 at
  least ~2.5x then ~5x per step. Pilot 3.38 / 7.83.
- C8 (temperature multiplies erosion): rate(eta=2.0) >=
  2 * rate(eta=1.5) at n=3 AND at n=4. Pilot ratios
  2.96 / 3.19.

### Arm B — pinning-dose repair (n=3, eta=2.0, 20 hits)
Repair between hits, T_rep=10 unless stated; measurement
before each repair. Arms: none; rest (a_pin=0.25); pin2
(a_pin=2); pin4 (a_pin=4); code025 (a_code=0.25,
a_pin=0.25); code1 (a_code=1, a_pin=0.25); code025T2
(a_code=0.25, T_rep=2). Readouts via20, fid20, t_via50
(censored at 21).
- C9 (blind dose does not rescue): via20(pin2) <= 0.25 AND
  via20(pin4) <= 0.25 AND fid20(pin2) <= fid20(rest)
  - 0.01. Pilot 0.130/0.140; fidelity 0.804 vs 0.832.
- C10 (blind dose no better than nothing): via20(pin2)
  <= via20(none) + 0.08 AND t_via50(pin2)
  <= t_via50(none) + 3. Pilot 0.130 vs 0.160; 8 vs 7.
- C11 (code dose rescues): via20(code025) >= 0.40 AND
  fid20(code025) >= 0.88. Pilot 0.550 / 0.910.
- C12 (strong code dose holds the line): via20(code1)
  >= 0.90 AND fid20(code1) >= 0.96 AND t_via50(code1)
  = 21. Pilot 1.000 / 0.981 / censored.
- C13 (code dose-response): via20(code1) > via20(code025)
  > via20(code025T2). Pilot 1.000 > 0.550 > 0.320.
- C14 (information beats strength): via20(code025)
  >= via20(pin4) + 0.25. Pilot 0.550 vs 0.140, gap 0.41.
  Same duration; a 0.25 code-directed dose against a 4.0
  code-blind dose.

Arms not added, by value: repair at n=4/6 (n=3 eta=2.0 is
where fatigue has headroom and the dose contrast is
sharpest; n-scaling of repair is its own version if C11/C12
pass), blind-dose duration sweep (pilot T=2 vs T=10 at
a_pin=2 indistinguishable, 0.120 vs 0.130), dissenter dose
under repetition (carried from v0.3.0, still open),
100-hit races at n=6 (C3/C6 first: if r(6) extrapolates,
t_fid95(n=6, eta=2.0) ~ 200 hits).

## Scoring

14 claims C1-C14. A claim passes only if every bar in it
holds on the scored seed. Robustness seed reported
alongside; bars never moved after measuring. Deterministic
re-run must reproduce results_v0.4.0.json byte-for-byte.
